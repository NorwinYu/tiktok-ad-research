#!/usr/bin/env bash
# Checks that this machine has a US exit and can reach TikTok's pixel endpoints.
# Usage: preflight.sh            (uses system / env proxy)
#        PROXY=http://127.0.0.1:7890 preflight.sh
set -u
PX=""; [ -n "${PROXY:-}" ] && PX="-x $PROXY"
ok=1
echo "1) Exit IP"
GEO="$(curl -sS -m 15 $PX https://ipinfo.io/json 2>&1)"; echo "$GEO" | tr -d '\n' | cut -c1-260; echo
echo "$GEO" | grep -q '"country": *"US"' && echo "   PASS: US exit" || { echo "   FAIL: exit is not in the US"; ok=0; }
echo "2) TikTok pixel SDK"
rm -f /tmp/tt-events.js
CODE="$(curl -sS -m 20 $PX -o /tmp/tt-events.js -w '%{http_code}' 'https://analytics.tiktok.com/i18n/pixel/events.js?sdkid=C4E2IGE9UAPKMTRVH0H0&lib=ttq' 2>/dev/null)"
SIZE=0; [ -f /tmp/tt-events.js ] && SIZE="$(wc -c < /tmp/tt-events.js | tr -d ' ')"
[ "$CODE" = "200" ] && [ "${SIZE:-0}" -gt 1000 ] && echo "   PASS: events.js HTTP 200, $SIZE bytes" || { echo "   FAIL: events.js HTTP $CODE, ${SIZE:-0} bytes"; ok=0; }
echo "3) Sites that block non-US or datacenter IPs"
for u in https://www.ulta.com/ https://www.nike.com/ https://www.wayfair.com/ https://www.sephora.com/; do
  C="$(curl -sS -m 20 $PX -o /dev/null -w '%{http_code}' -A 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36' "$u" 2>/dev/null)"
  echo "   $u -> HTTP $C (curl only; 403 here can still work in a headed browser)"
done
echo "4) Tools"
command -v agent-browser >/dev/null && echo "   PASS: agent-browser $(agent-browser --version 2>/dev/null | head -n 1)" || { echo "   FAIL: agent-browser not found"; ok=0; }
command -v python3 >/dev/null && echo "   PASS: $(python3 --version)" || { echo "   FAIL: python3 not found"; ok=0; }
[ "$ok" = "1" ] && echo "PREFLIGHT OK" || { echo "PREFLIGHT FAILED"; exit 1; }
