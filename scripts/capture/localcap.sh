#!/usr/bin/env bash
# Local call-level capture: reads vendor stub queues (ttq, fbq, pintrk, snaptr, rdt, twq, uetq) from the page.
# Needs no network access to the vendors; a queue is complete only while that vendor's SDK has not loaded.
#   localcap.sh <site> <step> <url> [wait_ms]   open URL, wait, dump
#   localcap.sh <site> <step> --dump [wait_ms]  dump current page after you interacted
# No init script on purpose: Sephora did not load Adobe Launch in a session opened with --init-script.
set -u
SITE="$1"; STEP="$2"; URL="$3"; WAIT="${4:-9000}"
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/../../data/raw/captures/local-calls/$SITE"; mkdir -p "$OUT"
export PATH="$HOME/.factory/bin:$PATH"
export AGENT_BROWSER_SESSION="${AGENT_BROWSER_SESSION:-$(agent-browser session id --scope worktree --prefix task)}"
run() { perl -e 'alarm shift; exec @ARGV' "$@"; }
if [ "$URL" != "--dump" ]; then run 70 agent-browser --headed open "$URL" > "$OUT/$STEP.open.txt" 2>&1; fi
run 40 agent-browser wait "$WAIT" >/dev/null 2>&1
run 20 agent-browser eval "$(cat "$HERE/calldump.js")" > "$OUT/$STEP.calls.json" 2>&1
run 30 agent-browser screenshot "$OUT/$STEP.png" >/dev/null 2>&1
python3 "$HERE/fmt_calls.py" "$OUT/$STEP.calls.json" > "$OUT/$STEP.calls.txt" 2>&1
cat "$OUT/$STEP.calls.txt"
