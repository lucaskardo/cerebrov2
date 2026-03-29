#!/usr/bin/env bash
# Guard architecture-sensitive files against forbidden MVP1 terms.

set -euo pipefail

INPUT=$(cat)

FILE=$(echo "$INPUT" | python3 -c "
import sys, json
data = json.load(sys.stdin)
# Try common locations for the file path in hook JSON
path = (data.get('tool_input') or {}).get('file_path') \
    or (data.get('tool_input') or {}).get('path') \
    or ''
print(path)
" 2>/dev/null || true)

GUARDED_FILES=(
  "README.md"
  "app/adapters/content_tool.py"
)

FORBIDDEN=(publish publishing published autopost posting)

should_check=false
for guarded in "${GUARDED_FILES[@]}"; do
  if [[ "$FILE" == *"$guarded" ]]; then
    should_check=true
    break
  fi
done

if [[ "$should_check" != "true" ]]; then
  exit 0
fi

if [[ ! -f "$FILE" ]]; then
  exit 0
fi

for term in "${FORBIDDEN[@]}"; do
  if grep -qi "$term" "$FILE"; then
    echo '{"decision":"block","reason":"Forbidden term found: '"$term"' — publishing automation is out of MVP1 scope."}'
    exit 0
  fi
done

exit 0
