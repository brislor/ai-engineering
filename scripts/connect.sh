#!/bin/sh
# Called by the agent once, from the business repository root.
set -eu

fail() {
    echo "$1" >&2
    exit 1
}

workflow=$(CDPATH='' cd -P "$(dirname "$0")/.." && pwd)
project=$(git rev-parse --show-toplevel) || fail '请先确认业务仓库根目录。'
[ "$project" = "$(pwd -P)" ] && [ "$project" != "$workflow" ] ||
    fail '请从业务仓库根目录接入。'

target=AGENTS.md
if [ -s AGENTS.override.md ] || [ -L AGENTS.override.md ]; then
    target=AGENTS.override.md
fi
[ ! -L "$target" ] || fail "$target 是符号链接，请先核实真实文件。"
[ ! -e "$target" ] || [ -f "$target" ] || fail "$target 需要是普通文件。"

# Keep the link relative so sibling repositories can move together.
parent=$project
prefix=
while [ "${workflow#"$parent"/}" = "$workflow" ]; do
    parent=${parent%/*}
    prefix="../$prefix"
done
relative=$prefix${workflow#"$parent"/}

tmp=$(mktemp -d ./.ai-connect.XXXXXXXX)
trap 'rm -f "$tmp/original" "$tmp/next" "$tmp/block"; rmdir "$tmp"' EXIT
if [ -f "$target" ]; then
    original=present
    cp -p "$target" "$tmp/original"
else
    original=absent
    : > "$tmp/original"
fi

# Both editions own the same block. Reject partial or repeated markers.
range=$(awk '
    /^[[:space:]]*<!-- ai-engineering:begin -->[[:space:]]*$/ { first = NR; starts++ }
    /^[[:space:]]*<!-- ai-engineering:end -->[[:space:]]*$/   { last = NR; ends++ }
    END {
        if (!starts && !ends) print "0 0"
        else if (starts == 1 && ends == 1 && first < last) print first, last
        else exit 1
    }
' "$tmp/original") || fail "$target 的工作流标记不完整或重复，请核对。"
first=${range% *}
last=${range#* }

while IFS= read -r line; do
    case "$line" in
        *'{{WORKFLOW}}'*) printf '%s%s%s\n' "${line%%'{{WORKFLOW}}'*}" "$relative" "${line#*'{{WORKFLOW}}'}" ;;
        *) printf '%s\n' "$line" ;;
    esac
done < "$workflow/templates/project-rules.md" > "$tmp/block"

[ -s "$tmp/block" ] || fail '缺少项目规则，请检查流程库。'
cp -p "$tmp/original" "$tmp/next"
if [ "$first" -eq 0 ]; then
    cat "$tmp/block"
    if [ -s "$tmp/original" ]; then
        printf '\n'
        cat "$tmp/original"
    fi
else
    if [ "$first" -gt 1 ]; then
        head -n "$((first - 1))" "$tmp/original"
    fi
    cat "$tmp/block"
    tail -n "+$((last + 1))" "$tmp/original"
fi > "$tmp/next"

if [ "$original" = present ]; then
    cmp -s "$target" "$tmp/original" || fail "$target 已变化，请重新核对。"
    cmp -s "$target" "$tmp/next" || mv "$tmp/next" "$target"
else
    ln "$tmp/next" "$target"
fi
printf '项目入口 %s → %s\n' "$target" "$relative"
