#!/usr/bin/env bash
# Fill the Flights key file from Vaultwarden ("Anthropic API key (Own Apps)", login.password).
# Run on linuxbox after the key changes. No restart needed: Flights re-reads the file on each use.
# The container sees it as /app/config/secrets/anthropic_api_key (ANTHROPIC_API_KEY_FILE).
set -euo pipefail
ITEM="e2a62dbd-4093-46a9-9a79-fe08f42386fa"  # gitleaks:allow Vaultwarden item id (a reference, not the secret)
DIR="${1:-/host/mnt/user/appdata/flights/config/secrets}"
BW_SESSION="${BW_SESSION:-$(cat /root/.bw_session)}"; export BW_SESSION
bw sync >/dev/null 2>&1 || true
key="$(bw get password "$ITEM")"
case "$key" in sk-ant-*) ;; *) echo "ERROR: Vaultwarden item $ITEM does not hold an Anthropic key" >&2; exit 1 ;; esac
umask 077
mkdir -p "$DIR"
printf '%s\n' "$key" > "$DIR/.anthropic_api_key.new"
mv "$DIR/.anthropic_api_key.new" "$DIR/anthropic_api_key"
echo "OK: $DIR/anthropic_api_key updated (${#key} characters)"
