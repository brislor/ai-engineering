#!/bin/sh
# Exercise the real project entry on a new repository and one with existing rules.
set -eu
workflow=$(CDPATH='' cd -P "$(dirname "$0")/.." && pwd)
sandbox=$(mktemp -d "${TMPDIR:-/tmp}/connect.XXXXXXXX")
trap 'rm -rf "$sandbox"' EXIT

project="$sandbox/a project"
git init -q "$project"
cd "$project"
connect() {
    sh "$workflow/scripts/connect.sh"
}

connect
entry=$(awk -F'`' '/\.md`/ { print $2; exit }' AGENTS.md)
test -f "$entry"
case "$entry" in /*) exit 1 ;; esac
cp AGENTS.md "$sandbox/first"
connect
cmp AGENTS.md "$sandbox/first"
test -z "$(git diff --cached --name-only)"

# Keep the user's rules byte-for-byte, including a missing trailing newline.
printf '# Project rules\r\nKeep my changes.' > "$sandbox/original"
cp "$sandbox/original" AGENTS.md
git add -- AGENTS.md
connect
tail -c "$(wc -c < "$sandbox/original" | tr -d ' ')" AGENTS.md | cmp - "$sandbox/original"
git show :AGENTS.md | cmp - "$sandbox/original"
cp AGENTS.md "$sandbox/merged"
connect
cmp AGENTS.md "$sandbox/merged"

# A second block or partial block should never consume custom instructions.
cat "$sandbox/first" "$sandbox/merged" > AGENTS.md
cp AGENTS.md "$sandbox/duplicate"
if connect 2>/dev/null; then exit 1; fi
cmp AGENTS.md "$sandbox/duplicate"

printf 'old rule\n<!-- ai-engineering:begin -->\n' > AGENTS.md
cp AGENTS.md "$sandbox/broken"
if connect 2>/dev/null; then exit 1; fi
cmp AGENTS.md "$sandbox/broken"

ln -s "$sandbox/original" AGENTS.override.md
if connect 2>/dev/null; then exit 1; fi
test -L AGENTS.override.md
mv AGENTS.override.md "$sandbox/link"
printf 'override rule\n' > AGENTS.override.md
connect
cmp AGENTS.md "$sandbox/broken"
tail -n 1 AGENTS.override.md | grep -qx 'override rule'
cp AGENTS.override.md "$sandbox/override"
connect
cmp AGENTS.override.md "$sandbox/override"
echo 'Project rules OK'
