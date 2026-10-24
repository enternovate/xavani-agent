#!/usr/bin/env bash
# Verify the tools this plan needs. Exit 1 when a required tool is missing.
set -euo pipefail
fail=0
need() {
  command -v "$1" >/dev/null 2>&1 && printf "ok   %s\n" "$1" || { printf "MISS %s\n" "$1"; fail=1; }
}
for t in git gh rg jq cargo rustc sqlite3 node npm uv hyperfine; do need "$t"; done
if [ -x .venv/bin/python ]; then
  printf "ok   .venv/bin/python %s\n" "$(.venv/bin/python -V 2>&1 | cut -d' ' -f2)"
else
  printf "MISS .venv/bin/python\n"; fail=1
fi
printf "fail=%s\n" "$fail"
exit "$fail"
