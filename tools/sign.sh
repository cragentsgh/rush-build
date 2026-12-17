#!/usr/bin/env bash
# usage: tools/sign.sh in.ipa out.ipa  -> App Store signed ipa (keeps build number)
d="$(cd "$(dirname "$0")" && pwd)"
names="$(secret list | awk '{print $1}')"
kn=$(grep -E '^ASC_AUTH_KEY_[A-Z0-9]+_P8$' <<<"$names" | head -1); kid=${kn#ASC_AUTH_KEY_}; kid=${kid%_P8}
exec secret run -e ASC_ISSUER_ID=ASC_ISSUER_ID.value -e "ASC_PRIVATE_KEY=$kn.key" -e IOS_DIST_P12_B64 -e IOS_DIST_P12_PASSWORD -- env ASC_KEY_ID=$kid CR_SESSION_ID="${CR_SESSION_ID:-}" node "$d/ipa-sign-appstore" resign "$1" --out "$2" --keep-build
