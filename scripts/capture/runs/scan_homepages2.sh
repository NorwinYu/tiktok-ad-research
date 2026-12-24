#!/bin/bash
# Second pass: restart the browser for every site so one hung page cannot stall the rest.
export AGENT_BROWSER_SESSION="${AGENT_BROWSER_SESSION:-$(agent-browser session id --scope worktree --prefix task)}"
RUNS="$(cd "$(dirname "$0")" && pwd)"
cd "$RUNS/../../../data/raw/homepage-scans"
while read -r name url; do
  [ -z "$name" ] && continue
  perl -e 'alarm shift; exec @ARGV' 20 agent-browser close >/dev/null 2>&1
  perl -e 'alarm shift; exec @ARGV' 70 agent-browser --headed open "$url" >"$name.home.open.txt" 2>&1
  agent-browser wait 12000 >/dev/null 2>&1
  perl -e 'alarm shift; exec @ARGV' 20 agent-browser eval "$(cat state.js)" >"$name.home.state.txt" 2>&1
  perl -e 'alarm shift; exec @ARGV' 30 agent-browser network requests --json >"$name.home.requests.json" 2>&1
  echo "done $name $(wc -c <"$name.home.requests.json") $(head -c 110 "$name.home.state.txt" | tr -d '\n')"
done <<'LIST'
disneyplus https://www.disneyplus.com/
supercell https://supercell.com/en/
keytruda https://www.keytruda.com/
att https://www.att.com/
verizon https://www.verizon.com/
mcdonalds https://www.mcdonalds.com/us/en-us.html
doordash https://www.doordash.com/
uber https://www.uber.com/
adobe https://www.adobe.com/
statefarm https://www.statefarm.com/
LIST
perl -e 'alarm shift; exec @ARGV' 20 agent-browser close >/dev/null 2>&1
echo "SCAN2 DONE"
