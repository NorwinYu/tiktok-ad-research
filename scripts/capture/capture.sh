#!/usr/bin/env bash
# Capture one funnel step with request bodies.
#
# Navigation step:   capture.sh <site> <step> <url> [wait_ms]
# Interaction step:  capture.sh <site> <step> --begin          (start recording)
#                    ... click / type with agent-browser ...
#                    capture.sh <site> <step> --end [wait_ms]   (wait, snapshot, stop, parse)
#
# Env:
#   HOOK=1      register hook.js as an init script on open (second capture channel for beacon bodies)
#   PROXY=http://host:port   launch the browser through this proxy (only if the proxy is not system-wide).
#               Launch flags only apply when the browser starts, so close the session before changing it.
#   HEADLESS=1  run headless (default is headed, which gets past more bot checks)
#
#   OUTROOT=<batch>  batch folder under data/raw/captures/ (default us-funnel; condition_helpers.sh sets us-conditions)
#   KEEP_BROWSER_FLAGS=1  do not pass launch flags again (see below)
#
# Output in data/raw/captures/<batch>/<site>/: <step>.har, .state.json, .png, .events.txt, .events.json
set -u
SITE="$1"; STEP="$2"; URL="$3"; WAIT="${4:-9000}"
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/../../data/raw/captures/${OUTROOT:-us-funnel}/$SITE"; mkdir -p "$OUT"
export AGENT_BROWSER_SESSION="${AGENT_BROWSER_SESSION:-$(agent-browser session id --scope worktree --prefix task)}"
MODE="--headed"; [ "${HEADLESS:-0}" = "1" ] && MODE=""
[ -n "${PROXY:-}" ] && MODE="$MODE --proxy $PROXY"
# condition_helpers.sh `start` has already launched the browser with its flags (UA/viewport/GPC header/init scripts).
# Passing --headed again makes agent-browser relaunch with defaults and silently drops those flags.
if [ -n "${KEEP_BROWSER_FLAGS:-}" ]; then MODE=""; fi
INIT=""; [ "${HOOK:-0}" = "1" ] && INIT="--init-script $HERE/hook.js"
run() { perl -e 'alarm shift; exec @ARGV' "$@"; }

if [ "$URL" != "--end" ]; then
  run 20 agent-browser $MODE network har start --content none >/dev/null 2>&1
fi
if [ "$URL" = "--begin" ]; then echo "recording $SITE/$STEP; act now, then run: capture.sh $SITE $STEP --end"; exit 0; fi
if [ "$URL" != "--end" ]; then run 60 agent-browser $MODE open $INIT "$URL" > "$OUT/$STEP.open.txt" 2>&1; fi
run $((WAIT / 1000 + 20)) agent-browser wait "$WAIT" >/dev/null 2>&1
run 20 agent-browser eval "$(cat "$HERE/snapshot.js")" > "$OUT/$STEP.state.json" 2>&1
run 30 agent-browser screenshot "$OUT/$STEP.png" >/dev/null 2>&1
run 40 agent-browser network har stop "$OUT/$STEP.har" >/dev/null 2>&1
case "$URL" in *ttclid=*) touch "$OUT/.ttclid";; esac
EXP=""; [ -f "$OUT/.ttclid" ] && EXP="--ttclid-expected"
python3 "$HERE/../analyze/parse_har.py" "$OUT/$STEP.har" --json "$OUT/$STEP.events.json" --raw-tiktok $EXP > "$OUT/$STEP.events.txt" 2>&1
echo "== $SITE/$STEP: $(wc -c < "$OUT/$STEP.har" 2>/dev/null | tr -d ' ') bytes HAR"; head -n 3 "$OUT/$STEP.events.txt" | cut -c1-200
