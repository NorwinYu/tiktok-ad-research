#!/bin/bash
# Visit each site's US homepage once in a headed browser and record third-party requests + TikTok pixel state.
export AGENT_BROWSER_SESSION="${AGENT_BROWSER_SESSION:-$(agent-browser session id --scope worktree --prefix task)}"
RUNS="$(cd "$(dirname "$0")" && pwd)"
cd "$RUNS/../../../data/raw/homepage-scans"
perl -e 'alarm shift; exec @ARGV' 20 agent-browser close >/dev/null 2>&1
perl -e 'alarm shift; exec @ARGV' 60 agent-browser --headed open about:blank >/dev/null 2>&1
while read -r name url; do
  [ -z "$name" ] && continue
  [ -s "$name.home.requests.json" ] && [ "$(wc -c <"$name.home.requests.json")" -gt 2000 ] && { echo "skip $name (have data)"; continue; }
  agent-browser network requests --clear >/dev/null 2>&1
  perl -e 'alarm shift; exec @ARGV' 60 agent-browser open "$url" >"$name.home.open.txt" 2>&1
  agent-browser wait 12000 >/dev/null 2>&1
  perl -e 'alarm shift; exec @ARGV' 20 agent-browser eval "$(cat state.js)" >"$name.home.state.txt" 2>&1
  perl -e 'alarm shift; exec @ARGV' 30 agent-browser network requests --json >"$name.home.requests.json" 2>&1
  echo "done $name $(wc -c <"$name.home.requests.json") $(head -c 120 "$name.home.state.txt" | tr -d '\n')"
done <<'LIST'
amazon https://www.amazon.com/
walmart https://www.walmart.com/
target https://www.target.com/
vinted https://www.vinted.com/
dollartree https://www.dollartree.com/
ulta https://www.ulta.com/
lego https://www.lego.com/en-us
apple https://www.apple.com/
heb https://www.heb.com/
samsung https://www.samsung.com/us/
shein https://us.shein.com/
temu https://www.temu.com/
nike https://www.nike.com/us/
wayfair https://www.wayfair.com/
hellofresh https://www.hellofresh.com/
libertymutual https://www.libertymutual.com/
allstate https://www.allstate.com/
capitalone https://www.capitalone.com/
statefarm https://www.statefarm.com/
adobe https://www.adobe.com/
disneyplus https://www.disneyplus.com/
supercell https://supercell.com/en/
keytruda https://www.keytruda.com/
att https://www.att.com/
verizon https://www.verizon.com/
mcdonalds https://www.mcdonalds.com/us/en-us.html
doordash https://www.doordash.com/
uber https://www.uber.com/
LIST
perl -e 'alarm shift; exec @ARGV' 20 agent-browser close >/dev/null 2>&1
echo "SCAN DONE"
