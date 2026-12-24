#!/usr/bin/env bash
# Helpers for the US-IP condition tests: mobile + click-id landing, reject / GPC, repeat captures.
# Each shell call is a fresh process, so start every command with:
#   source <repo>/scripts/capture/condition_helpers.sh
# Results go to data/raw/captures/us-conditions/<site>/; the funnel captures in us-funnel/ stay untouched.
# Step names start with r3- (the batch code the summary script keys on). Full instructions: RUNBOOK.md
export OUTROOT=us-conditions STEP_PREFIX=r3
# capture.sh must not pass launch flags again: that relaunches the browser and silently drops
# the mobile user agent, the GPC header and the init scripts set by start().
export KEEP_BROWSER_FLAGS=1
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/funnel_helpers.sh"
O="$CAPTURES/$OUTROOT"; mkdir -p "$O"
IPHONE_UA='Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1'
ACCEPT_CSS='#onetrust-accept-btn-handler, #truste-consent-button, button[id*="accept" i], button[data-testid*="accept" i]'
REJECT_CSS='#onetrust-reject-all-handler, .ot-pc-refuse-all-handler, #truste-consent-required, button[id*="reject" i], button[id*="decline" i], button[data-testid*="reject" i]'

# start <desktop|mobile> [gpc]: close the browser and launch a clean one in the given mode.
# The user agent, the init scripts and the Sec-GPC header only take effect when set at launch,
# so always use this instead of `fresh` for these tests. Prints what the browser actually reports.
start() {
  local mode="${1:-desktop}" gpc="${2:-}" a=() i=(--init-script "$T/hook.js")
  [ "${HEADLESS:-0}" = "1" ] || a+=(--headed)
  [ -n "${PROXY:-}" ] && a+=(--proxy "$PROXY")
  [ "$mode" = mobile ] && a+=(--user-agent "$IPHONE_UA")
  [ "$gpc" = gpc ] && i+=(--init-script "$T/gpc.js")
  run 25 agent-browser close >/dev/null 2>&1; sleep 2
  run 60 agent-browser ${a[@]+"${a[@]}"} open "${i[@]}" about:blank >/dev/null 2>&1
  [ "$mode" = mobile ] && run 20 agent-browser set viewport 390 844 3 >/dev/null 2>&1
  if [ "$gpc" = gpc ]; then run 20 agent-browser set headers '{"Sec-GPC":"1"}' >/dev/null 2>&1; fi
  run 20 agent-browser eval "JSON.stringify({mobileUA:/iPhone/.test(navigator.userAgent),width:innerWidth,gpc:navigator.globalPrivacyControl===true,hook:!!window.__adcap})"
  echo "expected: mode=$mode gpc=${gpc:-off}. If the line above disagrees, stop and report."
}

# _press <css list> <text regex>: click the first visible match by CSS, else by accessibility text. Prints what was hit.
_press() {
  local hit
  hit=$(run 20 agent-browser eval "(()=>{const e=[...document.querySelectorAll($(jsq "$1"))].find(e=>e.getClientRects().length);if(!e)return 'none';const t=(e.id||e.innerText||e.className||'button').toString().trim().slice(0,60);e.click();return t})()" | tr -d '"')
  if [ -n "$hit" ] && [ "$hit" != none ]; then echo "clicked (css): $hit"; return 0; fi
  local r; r=$(run 40 agent-browser snapshot -i 2>&1 | grep -iE "$2" | head -1)
  local ref; ref=$(echo "$r" | grep -oE 'ref=e[0-9]+' | cut -d= -f2)
  if [ -n "$ref" ]; then run 30 agent-browser click "@$ref" >/dev/null 2>&1; echo "clicked (text): $(echo "$r" | cut -c1-90)"; return 0; fi
  echo "NOTHING CLICKED"; return 1
}

# accept <site> <step> [wait_ms=60000]: click "accept all" on the consent banner, then capture.
accept() {
  bash "$T/capture.sh" "$1" "$2" --begin >/dev/null
  _press "$ACCEPT_CSS" 'button.*(accept all|accept|agree|allow all|got it)' && w="${3:-60000}" || w=3000
  bash "$T/capture.sh" "$1" "$2" --end "$w"; ttp "$1"
}

# reject <site> <step> [wait_ms=60000]: click "reject all" on the consent banner, then capture.
# If it prints NOTHING CLICKED the banner has no reject button: use `choices` and follow RUNBOOK.md.
reject() {
  bash "$T/capture.sh" "$1" "$2" --begin >/dev/null
  _press "$REJECT_CSS" 'button.*(reject all|reject|decline|necessary only|refuse|do not accept)' && w="${3:-60000}" || w=3000
  bash "$T/capture.sh" "$1" "$2" --end "$w"; ttp "$1"
}

# choices: list links and buttons that lead to the opt-out controls (footer "Do Not Sell or Share", "Your Privacy Choices", cookie settings).
choices() { find_ 'do not sell|privacy choices|cookie (preferences|settings)|manage (cookies|preferences)|opt.?out|confirm my choices|save (settings|preferences)' 15; }

# note <site> <text>: append one line to us-conditions/NOTES.md (what you clicked, what blocked you, anything unusual).
note() { printf -- '- %s [%s] %s\n' "$(date -u +%Y-%m-%dT%H:%MZ)" "$1" "$2" >> "$O/NOTES.md"; echo "noted"; }

# sum3 [site]: summary of every r3 step (one site, or all). Also writes us-conditions/summary.json and summary.md.
sum3() { python3 "$ROOT/scripts/analyze/summarize_us_conditions.py" ${1:+--site "$1"}; }
