#!/bin/bash
# Set up the `gitlab` MCP server as its own OS user (T1036). Run as root:
#   ./setup.sh --agent-user NAME [--gitlab-host HOST]
# Steps, checks, undo and limits: docs/artifacts/gitlab-server-isolation-steps-v1.md
#
# Makes: the system user gitlab-mcp, /opt/gitlab-mcp (Node.js and the pinned server, root only may write)
# and /etc/sudoers.d/gitlab-mcp (one rule). Stops before the first change if one of them exists.
# It never asks for the token, takes it or prints it: /opt/gitlab-mcp/set-token does that later.
set -euo pipefail

SERVER_USER=gitlab-mcp
BASE=/opt/gitlab-mcp
RUN_DIR=/run/gitlab-mcp
SUDOERS=/etc/sudoers.d/gitlab-mcp
# Node.js: the version of the repository's CI image (.gitlab-ci.yml); hashes of nodejs.org/dist/<version>/SHASUMS256.txt
NODE_VERSION=v24.24.0
NODE_SHA256_X64=dde10a3a9dc4b3a942ecd0aef322dd9ed3ad869eebe7988cfba8101efd6ea937
NODE_SHA256_ARM64=b6f6681e3560e4d61ffbcd6686e25640624276f4b6b28015647bbeee0fb9a5a8
# A member of one of these groups can become root or read the token, so the isolation would hold nothing back.
ROOT_LIKE_GROUPS='root sudo wheel admin docker podman lxd incus incus-admin libvirt disk shadow staff'
SOURCES='setup.sh start.in set-token.in check.py tools.txt package.json package-lock.json'
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
AGENT_USER=''
GITLAB_HOST=gitlab.com

die() { echo "setup: error: $*" >&2; exit 1; }
say() { echo "setup: $*"; }

parse_args() {
  while [ "$#" -gt 0 ]; do
    case "$1" in
      --agent-user) [ "$#" -ge 2 ] || die "--agent-user needs a name"; AGENT_USER=$2; shift 2 ;;
      --gitlab-host) [ "$#" -ge 2 ] || die "--gitlab-host needs a host name"; GITLAB_HOST=$2; shift 2 ;;
      *) die "unknown argument (not shown); usage: setup.sh --agent-user NAME [--gitlab-host HOST]" ;;
    esac
  done
  # Both values are written into files that root and the server trust.
  [[ $AGENT_USER =~ ^[a-z_][a-z0-9_-]{0,31}$ ]] || die "--agent-user must be the name of the assistant's user"
  [[ $GITLAB_HOST =~ ^[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?$ ]] || die "--gitlab-host must be a host name without https:// and path"
}

check_nothing_exists() {
  local path after='exists; nothing was changed. "Undo" in the steps removes an earlier setup'
  ! getent passwd "$SERVER_USER" >/dev/null || die "the user $SERVER_USER $after"
  ! getent group "$SERVER_USER" >/dev/null || die "the group $SERVER_USER $after"
  for path in "$BASE" "$RUN_DIR" "$SUDOERS"; do
    [ ! -e "$path" ] && [ ! -L "$path" ] || die "$path $after"
  done
}

check_agent_user() {
  local uid group
  uid=$(id -u "$AGENT_USER" 2>/dev/null) || die "the user of --agent-user does not exist"
  [ "$uid" -ne 0 ] || die "the assistant's user is root; nothing can be kept from it"
  for group in $(id -Gn "$AGENT_USER"); do
    case " $ROOT_LIKE_GROUPS " in
      *" $group "*) die "the assistant's user is in the group $group, which can read everything; use a user without it" ;;
    esac
  done
  check_no_sudo_rule
}

check_no_sudo_rule() {  # sudo 1.9 (display.c) and sudo-rs (list.rs) say it with the same sentence, on standard output
  local answer
  answer=$(sudo -n -l -U "$AGENT_USER") || true  # the whole answer first; an error shows on the terminal
  answer=$(printf '%s' "$answer" | tr -s ' \n\t' ' ')
  case "$answer" in
    *'may run the following commands'*) die "the assistant's user already has a sudo rule; use a user without one" ;;
  esac
  [[ $answer =~ ^"User $AGENT_USER is not allowed to run sudo on "[^\ ]+\.\ ?$ ]] \
    || die "sudo does not say clearly that the assistant's user has no rule; nothing was changed"
}

only_root_can_change() {  # $1: a path without links; it and every folder above it
  local path=$1 owner mode
  while :; do
    read -r owner mode < <(stat -L -c '%u %a' "$path") || die "$path cannot be checked; nothing was changed"
    [ "$owner" = 0 ] || die "$path does not belong to root; nothing was changed. Run setup.sh from a folder below /root"
    (( (8#$mode & 8#22) == 0 )) || die "others can change $path; nothing was changed. Run setup.sh from a folder below /root"
    [ "$path" != / ] || break
    path=$(dirname "$path")
  done
}

check_sources() {
  local name
  for name in $SOURCES; do
    [ -f "$HERE/$name" ] && [ ! -L "$HERE/$name" ] || die "$name is missing next to setup.sh, or is a link"
    only_root_can_change "$HERE/$name"
  done
  only_root_can_change "$(dirname "$BASE")"
}

preflight() {
  [ "$(id -u)" -eq 0 ] || die "run this as root"
  local tool
  for tool in curl tar sha256sum sudo visudo useradd getent install python3; do
    command -v "$tool" >/dev/null || die "the program $tool is missing; install it first"
  done
  check_nothing_exists
  check_agent_user
  check_sources
}

node_archive() {  # prints "<file name> <sha256>" for this machine
  case "$(uname -m)" in
    x86_64) echo "node-$NODE_VERSION-linux-x64.tar.gz $NODE_SHA256_X64" ;;
    aarch64) echo "node-$NODE_VERSION-linux-arm64.tar.gz $NODE_SHA256_ARM64" ;;
    *) die "no Node.js archive is pinned for this processor type" ;;
  esac
}

install_node() {  # $1: a folder for the download
  local archive hash
  read -r archive hash < <(node_archive)
  [ -n "${hash:-}" ] || die "no Node.js archive for this machine"
  say "download $archive"
  curl --proto '=https' --tlsv1.2 -fsSL -o "$1/$archive" "https://nodejs.org/dist/$NODE_VERSION/$archive"
  [ "$(sha256sum "$1/$archive" | cut -d ' ' -f 1)" = "$hash" ] || die "$archive does not have the pinned hash"
  mkdir -p "$BASE/node"
  tar -xzf "$1/$archive" --strip-components=1 --no-same-owner -C "$BASE/node"
}

write_proxy() {  # $1: a new file for the proxy that curl uses too; its address can hold a password
  local name
  (umask 077 && : > "$1")
  for name in https_proxy HTTPS_PROXY http_proxy HTTP_PROXY no_proxy NO_PROXY; do
    [ -z "${!name:-}" ] || printf 'export %s=%q\n' "$name" "${!name}" >> "$1"  # printf is part of the shell
  done
}

install_server() {  # $1: a folder for npm's home and cache
  say "install the pinned server (npm ci: versions and hashes of package-lock.json, no install scripts)"
  mkdir -p "$BASE/server" "$BASE/empty"
  install -m 0644 "$HERE/package.json" "$HERE/package-lock.json" "$BASE/server/"
  write_proxy "$1/proxy"
  # npm gets a clean environment, and the proxy from the file: every user can read the arguments of a process
  (cd "$BASE/server" && env -i PATH="$BASE/node/bin:/usr/bin:/bin" HOME="$1" \
    /bin/bash -c '. "$HOME/proxy"; exec "$@"' npm "$BASE/node/bin/npm" ci \
    --ignore-scripts --omit=dev --no-audit --no-fund --no-update-notifier --loglevel=error \
    --cache "$1/npm-cache" --registry https://registry.npmjs.org/)
}

render() {  # $1: template, $2: result; every value was checked or is fixed in this file
  local tools
  tools=$(paste -sd, "$HERE/tools.txt")
  [[ $tools =~ ^[a-z_,]+$ ]] || die "tools.txt holds something that is not a tool name"
  sed -e "s|@BASE@|$BASE|g" -e "s|@RUN_DIR@|$RUN_DIR|g" -e "s|@SERVER_USER@|$SERVER_USER|g" \
    -e "s|@GITLAB_HOST@|$GITLAB_HOST|g" -e "s|@TOOLS@|$tools|g" "$HERE/$1" > "$2"
  ! grep -Eq '@[A-Z_]+@' "$2" || die "a placeholder is left in $2"
}

install_check() {  # the check runs from here: a copy that the assistant's user can change would prove nothing
  mkdir -p "$BASE/check"
  install -m 0644 "$HERE/check.py" "$HERE/tools.txt" "$BASE/check/"
}

lock_down() {
  chown -R root:root "$BASE"
  chmod -R u+rwX,go+rX,go-w "$BASE"
  chmod 0755 "$BASE/start"
  chmod 0700 "$BASE/set-token"
}

sudo_rule() {  # the empty "" allows the command without arguments only
  echo "# T1036: the assistant's user may run this one file as $SERVER_USER, without arguments."
  echo "$AGENT_USER ALL=($SERVER_USER) NOPASSWD: $BASE/start \"\""
}

install_rule() {  # $1: a folder for the draft
  sudo_rule > "$1/rule"
  chmod 0440 "$1/rule"
  visudo -cf "$1/rule" >/dev/null || die "visudo does not accept the rule"
  install -o root -g root -m 0440 "$1/rule" "$SUDOERS"
  visudo -c >/dev/null || { rm -f -- "$SUDOERS"; die "visudo does not accept the sudo configuration with the rule; the rule was removed"; }
}

finish() {
  local status=$?
  rm -rf -- "$work"
  [ "$status" -eq 0 ] || echo "setup: stopped before the end; undo what is there (\"Undo\" in the steps), then run it again" >&2
}

main() {
  PATH=/usr/sbin:/usr/bin:/sbin:/bin
  LC_ALL=C
  export PATH LC_ALL
  umask 022
  parse_args "$@"
  preflight
  work=$(mktemp -d)
  trap finish EXIT
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM
  mkdir "$BASE"
  install_node "$work"
  install_server "$work"
  render start.in "$BASE/start"
  render set-token.in "$BASE/set-token"
  install_check
  lock_down
  useradd --system --user-group --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin "$SERVER_USER"
  install_rule "$work"
  say "done. Next: $BASE/set-token (as root), then the check (step 5)"
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  main "$@"
fi
