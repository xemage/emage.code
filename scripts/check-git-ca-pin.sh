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
#   6. none of GIT_SSL_CAINFO, GIT_SSL_CAPATH, GIT_SSL_NO_VERIFY, GIT_SSL_CERT, GIT_SSL_KEY and
#      GIT_SSL_CERT_PASSWORD_PROTECTED is set, even to an empty value (T933, SEC-T932-01): git reads them after its
#      configuration, so they would replace the -c pins or switch verification off. Only the name is tested;
#   7. every http.sslVerify and http.<url>.sslVerify, in any scope, is true (T933, SEC-T932-01). A key without a value
#      counts as true, as it does for git.
#   8. neither GIT_SSL_VERSION nor GIT_SSL_CIPHER_LIST is set, even to an empty value, and no http.sslVersion,
#      http.sslCipherList, http.<url>.sslVersion or http.<url>.sslCipherList exists in any scope, whatever its value
#      (T979, SEC-T934-01): they would set the TLS version or the cipher list of the fetches, and git reads the two
#      variables after its configuration (git-config(1), "http.sslVersion" and "http.sslCipherList"; an empty
#      variable makes git ignore the key). Only the name is tested; the keys' output is discarded.
# The messages name no path, URL, key or value: a configuration key can hold a URL with credentials. Items 6, 7 and 8
# name the variable or the key family only, never a value.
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

# Item 6: the test is on the name alone (${NAME+x} is non-empty when NAME is set, also when empty); no value is read.
[ -z "${GIT_SSL_CAINFO+x}" ] || fail "GIT_SSL_CAINFO is set; it would replace the pinned CA file"
[ -z "${GIT_SSL_CAPATH+x}" ] || fail "GIT_SSL_CAPATH is set; it would replace the pinned CA directory"
[ -z "${GIT_SSL_NO_VERIFY+x}" ] || fail "GIT_SSL_NO_VERIFY is set; it would turn certificate verification off"
[ -z "${GIT_SSL_CERT+x}" ] || fail "GIT_SSL_CERT is set; a GIT_SSL_* variable may not change the TLS settings of the fetches"
[ -z "${GIT_SSL_KEY+x}" ] || fail "GIT_SSL_KEY is set; a GIT_SSL_* variable may not change the TLS settings of the fetches"
[ -z "${GIT_SSL_CERT_PASSWORD_PROTECTED+x}" ] ||
    fail "GIT_SSL_CERT_PASSWORD_PROTECTED is set; a GIT_SSL_* variable may not change the TLS settings of the fetches"
# Item 8, the variables: the name alone, as in item 6.
[ -z "${GIT_SSL_VERSION+x}" ] || fail "GIT_SSL_VERSION is set; it would change the TLS version of the fetches"
[ -z "${GIT_SSL_CIPHER_LIST+x}" ] || fail "GIT_SSL_CIPHER_LIST is set; it would change the cipher list of the fetches"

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

# Item 7: http.sslVerify and http.<url>.sslVerify, in any scope (includes and GIT_CONFIG_* are read too).
status=0
verify=$(pinned_git config --get-regexp '^http\.(.+\.)?sslverify$') || status=$?
[ "$status" -eq 0 ] || [ "$status" -eq 1 ] || fail "git config --get-regexp failed"
if [ -n "$verify" ]; then
    printf '%s\n' "$verify" | {
        while IFS= read -r line; do
            case $line in
                http.*" "*) value=${line#* } ;;
                http.*) value=true ;;  # no value: git reads a bare key as true
                *) exit 1 ;;
            esac
            [ "$value" = true ] || exit 1
        done
    } || fail "an http.sslVerify or http.<url>.sslVerify key is not true"
fi

# Item 8, the keys: any http.sslVersion or http.sslCipherList, URL-specific or not, in any scope; the output, which
# would hold the value and maybe a URL, goes to /dev/null. Exit 1 is "no such key"; anything else fails closed.
status=0
pinned_git config --get-regexp '^http\.(.+\.)?ssl(version|cipherlist)$' >/dev/null 2>&1 || status=$?
[ "$status" -eq 1 ] || fail "an http.sslVersion, http.sslCipherList or URL-specific form of them is set, or git config failed"
exit 0
