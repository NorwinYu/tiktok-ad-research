#!/bin/bash
# T6: 60s pre-consent -> consent click -> 60s -> deeper page 60s, one session per site.
export PATH="$HOME/.factory/bin:$PATH"
export AGENT_BROWSER_SESSION="r2scan"
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/funnel_helpers.sh"
SITES=(ulta.com uber.com target.com att.com verizon.com libertymutual.com capitalone.com apple.com dollartree.com)
for s in "${SITES[@]}"; do
  echo "##### $s $(date +%H:%M:%S)"
  fresh
  nav $s r2-s0-landing "https://www.$s/?$TT" 60000 > /tmp/r2scan_$s.log 2>&1
  echo "  pre-consent: $(grep -c 'TikTok events' /tmp/r2scan_$s.log) ttgrep; $(grep 'TikTok events' $CAPTURES/us-funnel/$s/r2-s0-landing.events.txt | head -1)"
  btn=$(run 40 agent-browser snapshot -i 2>&1 | grep -iE 'button.*(Accept All|Accept all|Accept|Allow All|Allow all|Agree|I Agree|Got it|Got It|Continue)' | head -1)
  echo "  consent button: $(echo "$btn" | cut -c1-120)"
  r=$(echo "$btn" | grep -oE 'ref=e[0-9]+' | head -1 | cut -d= -f2)
  if [ -n "$r" ]; then
    bash "$T/capture.sh" $s r2-s1-landing-consent --begin >/dev/null
    run 30 agent-browser click @$r >/dev/null 2>&1
    bash "$T/capture.sh" $s r2-s1-landing-consent --end 60000 > /tmp/r2scan_${s}_c.log 2>&1
    echo "  post-consent: $(grep 'TikTok events' $CAPTURES/us-funnel/$s/r2-s1-landing-consent.events.txt | head -1)"
  else
    echo "  no consent control found"
  fi
  # deeper link
  run 30 agent-browser eval "JSON.stringify([...new Set([...document.querySelectorAll('a[href]')].map(a=>a.href).filter(h=>h.startsWith(location.origin)&&!h.includes('#')&&!h.includes('javascript')))].slice(0,120))" > /tmp/r2links_$s.json 2>/dev/null
  deep=$(python3 - "$s" <<'PY'
import json,sys
try:
    raw=open(f'/tmp/r2links_{sys.argv[1]}.json').read().strip()
    urls=json.loads(raw.strip('"')) if raw.startswith('"') else json.loads(raw)
except Exception:
    print(''); raise SystemExit
bad=('login','signin','sign-in','help','privacy','terms','careers','account','cart','wishlist','support','contact','accessibility','feedback','about')
def score(u):
    p=u.split('?')[0]
    s=0
    for k in ('/collections/','/products/','/shop/','/category/','/product/','/c/','/p/','/collections','/department/','/browse/','/us/','/insurance/','/credit-cards/','/banking/','/personal/','/en-us/','/home/','/tv/','/phones/'):
        if k in p: s+=2
    if p.count('/')>=4: s+=1
    if any(b in p.lower() for b in bad): s-=5
    if p.rstrip('/').count('/')<=2: s-=3
    return s
cands=[u for u in urls if 'utm_' not in u and 'ttclid' not in u]
cands.sort(key=score, reverse=True)
print(cands[0] if cands else '')
PY
)
  echo "  deeper: $deep"
  if [ -n "$deep" ]; then
    nav $s r2-s2-deeper "$deep" 60000 > /tmp/r2scan_${s}_d.log 2>&1
    echo "  deeper events: $(grep 'TikTok events' $CAPTURES/us-funnel/$s/r2-s2-deeper.events.txt | head -1)"
  fi
done
echo "##### T6 DONE $(date +%H:%M:%S)"
