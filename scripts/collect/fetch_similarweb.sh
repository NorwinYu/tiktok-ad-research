#!/bin/bash
export PATH="$HOME/.factory/bin:$PATH"
export AGENT_BROWSER_SESSION="swtest"
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/../capture" && pwd)/funnel_helpers.sh"
fresh
mkdir -p "$ROOT/data/raw/traffic/similarweb"
for d in sephora.com crocs.com gymshark.com fashionnova.com samsung.com nike.com ulta.com walmart.com target.com hellofresh.com statefarm.com; do
  run 70 agent-browser --headed open "https://www.similarweb.com/website/$d/" >/dev/null 2>&1
  run 30 agent-browser wait 12000 >/dev/null 2>&1
  run 30 agent-browser get text body > "$ROOT/data/raw/traffic/similarweb/$d.txt" 2>&1
  run 30 agent-browser screenshot "$ROOT/data/raw/traffic/similarweb/$d.png" >/dev/null 2>&1
  echo "$d: $(wc -c < "$ROOT/data/raw/traffic/similarweb/$d.txt") bytes | $(grep -ciE 'organic search|paid search|referrals' "$ROOT/data/raw/traffic/similarweb/$d.txt") channel mentions"
done
echo "SIMILARWEB DONE"
