#!/bin/sh
# T931 (SEC-T756-02, SEC-T920-04, plan-212): the check that runs before a pinned
#   git -c http.sslCAInfo="$CA_FILE" -c http.sslCAPath="$EMPTY_CA_DIR" fetch ...
# in .gitlab-ci.yml (unit-tests, main-develop-drift-check, main-develop-drift-gate).
#
# Usage: sh scripts/check-git-ca-pin.sh CA_FILE EMPTY_CA_DIR URL
#   CA_FILE       the runner's CA file, "${CI_SERVER_TLS_CA_FILE:-}" (an unset variable expands to "")
#   EMPTY_CA_DIR  the empty directory the fetches pass as http.sslCAPath
#   URL           the project's https URL without credentials, "${CI_PROJECT_URL:-}.git"; never the clone URL
#
# Exit 0 only if all of these hold, else exit 1 before any fetch (fail closed; nothing falls back to the image's store):
#   1. CA_FILE is a regular, non-empty file (test -f follows a link; a directory, device, FIFO or dangling link fails);
#   2. EMPTY_CA_DIR is an empty directory;
#   3. URL starts with https:// and carries no user information;
#   4. git, given the same two -c keys as the fetch, resolves http.sslCAInfo and http.sslCAPath for URL to exactly
#      CA_FILE and EMPTY_CA_DIR (git config --get-urlmatch). A URL-specific http.<url>.sslCAInfo or sslCAPath in any
#      configuration git reads outranks a URL-less -c key, so a different value there would replace the pin;
#   5. no URL-specific http.<url>.sslCAInfo or sslCAPath, in any scope, holds another value (this covers a key whose URL
#      names a user, which the credential-free URL of check 4 does not match). The runner's own
#      http.<host>.sslCAInfo, which names the same CA file, passes.
# The messages name no path, URL, key or value: a configuration key can hold a URL with credentials.
set -u

fail() {
    echo "check-git-ca-pin: $1" >&2
    exit 1
}

[ "$#" -eq 3 ] || fail "usage: check-git-ca-pin.sh CA_FILE EMPTY_CA_DIR URL"
ca_file=$1
ca_dir=$2
url=$3

{ [ -n "$ca_file" ] && [ -f "$ca_file" ] && [ -s "$ca_file" ]; } ||
    fail "the runner CA file (CI_SERVER_TLS_CA_FILE) is unset, empty or not a regular, non-empty file (tls-ca-file, see CONTRIBUTING.md)"
{ [ -n "$ca_dir" ] && [ -d "$ca_dir" ] && [ -z "$(ls -A "$ca_dir")" ]; } || fail "the CA directory is not an empty directory"
case $url in
    https://*) ;;
    *) fail "the URL must start with https://" ;;
esac
case ${url#https://} in
    *@*) fail "the URL must not carry user information" ;;
esac

pinned_git() {
    git -c http.sslCAInfo="$ca_file" -c http.sslCAPath="$ca_dir" "$@"
}

for key in sslCAInfo sslCAPath; do
    if [ "$key" = sslCAInfo ]; then want=$ca_file; else want=$ca_dir; fi
    got=$(pinned_git config --get-urlmatch "http.$key" "$url") || fail "git config --get-urlmatch http.$key failed"
    [ "$got" = "$want" ] || fail "a URL-specific http.<url>.$key outranks the pinned value"
done

# git prints "name value"; the section and variable names in lower case, the URL as written.
status=0
listed=$(pinned_git config --get-regexp '^http\..+\.ssl(cainfo|capath)$') || status=$?
[ "$status" -eq 0 ] || [ "$status" -eq 1 ] || fail "git config --get-regexp failed"  # 1: no such key
if [ -n "$listed" ]; then
    printf '%s\n' "$listed" | {
        while IFS= read -r line; do
            name=${line%% *}
            value=${line#* }
            case $name in
                *.sslcainfo) [ "$value" = "$ca_file" ] || exit 1 ;;
                *.sslcapath) [ "$value" = "$ca_dir" ] || exit 1 ;;
                *) exit 1 ;;
            esac
        done
    } || fail "a URL-specific http.<url>.sslCAInfo or sslCAPath holds another value than the pin"
fi
exit 0
