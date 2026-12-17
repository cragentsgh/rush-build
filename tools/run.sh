#!/usr/bin/env bash
# usage: tools/run.sh script.py args  (ASC creds via secret run)
d="$(cd "$(dirname "$0")" && pwd)"
kn=$(secret list | awk '{print $1}' | grep -E '^ASC_AUTH_KEY_[A-Z0-9]+_P8$' | head -1); kid=${kn#ASC_AUTH_KEY_}; kid=${kid%_P8}
exec secret run -e ASC_ISSUER_ID=ASC_ISSUER_ID.value -e "ASC_PRIVATE_KEY=$kn.key" -- env ASC_KEY_ID=$kid PYTHONPATH=$d python3 "$@"
