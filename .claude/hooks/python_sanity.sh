#!/usr/bin/env bash
# Run Python compile check after file edits.

set -euo pipefail

if python -m compileall app 2>&1; then
  exit 0
else
  echo '{"decision":"block","reason":"Python compilation failed in app/. Fix syntax errors before continuing."}'
  exit 0
fi
