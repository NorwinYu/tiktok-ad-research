#!/usr/bin/env bash
# Helpers for the US-IP funnel captures (batch code r2). Each shell call is a fresh process, so start every command with:
#   source <repo>/scripts/capture/funnel_helpers.sh
# Local-port proxy: put PROXY=http://127.0.0.1:<port> in front of the first `nav` of a session.
T="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"   # scripts/capture
ROOT="$(cd "$T/../.." && pwd)"
CAPTURES="$ROOT/data/raw/captures"
export PATH="$HOME/.factory/bin:$PATH"
export AGENT_BROWSER_SESSION="${AGENT_BROWSER_SESSION:-$(agent-browser session id --scope worktree --prefix task)}"
# Test click-ID parameters; append to the FIRST url of a site only.
TT='utm_source=tiktok&utm_medium=paid_social&utm_campaign=se_research_test&ttclid=E.C.P.TESTCLICKID123'
run() { perl -e 'alarm shift; exec @ARGV' "$@"; }
jsq() { python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$1"; }

# fresh: close the browser so the next `nav` is a clean first visit. Use once per site, never between steps.
fresh() { run 25 agent-browser close >/dev/null 2>&1; sleep 2; echo "browser closed; next nav starts a new session"; }

# nav <site> <step> <url> [wait_ms=60000]: open a URL, wait, capture.
nav() { bash "$T/capture.sh" "$1" "$2" "$3" "${4:-60000}"; ttp "$1"; }

# find_ <regex> [n=12]: list interactive elements whose accessibility line matches.
find_() { run 40 agent-browser snapshot -i 2>&1 | grep -iE "$1" | head -"${2:-12}"; }

# links <substring> [n=8]: list visible link hrefs containing the substring.
links() { run 20 agent-browser eval "JSON.stringify([...new Set([...document.querySelectorAll('a[href]')].filter(a=>a.getClientRects().length&&a.href.includes($(jsq "$1"))).map(a=>a.getAttribute('href').split('?')[0]))].slice(0,${2:-8}))"; }

# clk <site> <step> <regex> [wait_ms=60000]: click the first element whose accessibility line matches, then capture.
clk() {
  bash "$T/capture.sh" "$1" "$2" --begin >/dev/null
  local r; r=$(run 40 agent-browser snapshot -i 2>&1 | grep -iE "$3" | head -1 | grep -oE 'ref=e[0-9]+' | cut -d= -f2)
  if [ -n "$r" ]; then run 30 agent-browser click "@$r" 2>&1 | head -2; else echo "NO MATCH for: $3 (nothing clicked)"; fi
  bash "$T/capture.sh" "$1" "$2" --end "${4:-60000}"; ttp "$1"
}

# cclk <site> <step> <css> [wait_ms=60000]: click the first element matching a CSS selector, then capture.
cclk() {
  bash "$T/capture.sh" "$1" "$2" --begin >/dev/null
  run 30 agent-browser click "$3" 2>&1 | head -2
  bash "$T/capture.sh" "$1" "$2" --end "${4:-60000}"; ttp "$1"
}

# pos <css> <exact text or ''>: scroll the first visible match to the middle of the viewport, print "x y" of its centre.
pos() { run 20 agent-browser eval "(()=>{const T=$(jsq "$2");const e=[...document.querySelectorAll($(jsq "$1"))].find(e=>e.getClientRects().length&&(!T||(e.innerText||'').trim()===T));if(!e)return 'none';e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return Math.round(r.x+r.width/2)+' '+Math.round(r.y+r.height/2)})()" | tr -d '"'; }

# pclk <site> <step> <css> <exact text or ''> [wait_ms=60000]: real pointer click (for size labels and
# elements the accessibility click cannot reach), then capture.
pclk() {
  bash "$T/capture.sh" "$1" "$2" --begin >/dev/null
  pos "$3" "$4" >/dev/null; run 20 agent-browser wait 700 >/dev/null
  local p; p=$(pos "$3" "$4"); echo "pointer target: $p"
  if [ -n "$p" ] && [ "$p" != none ]; then
    run 20 agent-browser mouse move $p >/dev/null; run 20 agent-browser mouse down >/dev/null; run 20 agent-browser mouse up >/dev/null
  else echo "NO MATCH for css=$3 text=$4 (nothing clicked)"; fi
  bash "$T/capture.sh" "$1" "$2" --end "${5:-60000}"; ttp "$1"
}

# ptap <css> <exact text or ''>: pointer click without capturing (e.g. picking a size before add-to-cart).
ptap() {
  pos "$1" "$2" >/dev/null; run 20 agent-browser wait 700 >/dev/null
  local p; p=$(pos "$1" "$2"); echo "pointer target: $p"
  [ -n "$p" ] && [ "$p" != none ] && { run 20 agent-browser mouse move $p >/dev/null; run 20 agent-browser mouse down >/dev/null; run 20 agent-browser mouse up >/dev/null; }
}

# dl: dataLayer event order, OneTrust groups, TikTok pixel ids on the current page.
dl() { run 20 agent-browser eval "JSON.stringify({url:location.pathname,groups:window.OptanonActiveGroups||null,pixels:window.ttq&&ttq._i?Object.keys(ttq._i):null,dl:(window.dataLayer||[]).map(e=>e&&e.event).filter(Boolean)})"; }

# tt <site> <step>: TikTok part of the parsed capture (events, flags, raw payloads).
tt() { sed -n '/^TikTok events:/,$p' "$CAPTURES/${OUTROOT:-us-funnel}/$1/$2.events.txt" | cut -c1-"${3:-1200}"; }

# ev <site> <step>: all vendors' events in that step (source for the `others` field).
ev() { sed -n '/^time  /,/^(repeat requests/p' "$CAPTURES/${OUTROOT:-us-funnel}/$1/$2.events.txt" | cut -c1-220; }

# ttp <site>: session-continuity check. _ttp must be identical on every r2-* step of a site.
ttp() {
  python3 - "$CAPTURES/${OUTROOT:-us-funnel}/$1" "${STEP_PREFIX:-r2}" <<'PY'
import glob, json, os, sys
rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], sys.argv[2] + '-*.state.json')), key=os.path.getmtime):
    try:
        d = json.load(open(f))
        while isinstance(d, str): d = json.loads(d)
    except Exception:
        rows.append((os.path.basename(f)[:-11], 'UNREADABLE', '', '')); continue
    c = d.get('adCookies', {})
    rows.append((os.path.basename(f)[:-11], c.get('_ttp', '-'), 'yes' if 'ttclid' in c else 'no', d.get('url', '')[:60]))
vals = {r[1] for r in rows if r[1] not in ('-', 'UNREADABLE')}
print('-- session check (_ttp per step) --')
for r in rows: print(f'  {r[0]:<28} _ttp={r[1][:30]:<30} ttclid_cookie={r[2]:<3} {r[3]}')
print('  RESULT:', 'OK, one session' if len(vals) == 1 else ('no _ttp yet (SDK not loaded?)' if not vals else 'SESSION BROKEN: _ttp changed, redo this site'))
PY
}
