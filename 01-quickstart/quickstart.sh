#!/usr/bin/env bash
# The same three steps with curl and jq. Needs BINERIC_API_KEY in the environment.
set -euo pipefail
API=https://api.bineric.com/v1
AUTH="Authorization: Bearer $BINERIC_API_KEY"

# 1. Mask
MASKED=$(curl -s $API/privacy/mask -H "$AUTH" -H "Content-Type: application/json" \
  -d '{"input": "Hallo, ich bin Lukas Schmidt, IBAN DE89 3704 0044 0532 0130 00. Bitte bestätigen Sie meine Rückerstattung."}')
echo "LLM sees:  $(echo "$MASKED" | jq -r .text)"

# 2. Send .text to any LLM. Here we pretend it answered:
ANSWER='Sehr geehrter [PERSON_1], die Rückerstattung auf [ACCOUNT_1] ist bestätigt.'

# 3. Restore (free)
jq -n --arg a "$ANSWER" --argjson m "$(echo "$MASKED" | jq .mapping)" '{input: $a, mapping: $m}' \
  | curl -s $API/privacy/restore -H "$AUTH" -H "Content-Type: application/json" -d @- | jq -r '"User gets: " + .text'
