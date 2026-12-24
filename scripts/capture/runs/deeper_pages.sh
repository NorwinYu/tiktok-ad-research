#!/bin/bash
export PATH="$HOME/.factory/bin:$PATH"
export AGENT_BROWSER_SESSION="deep2"
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/funnel_helpers.sh"
declare -a sites=(uber.com target.com att.com verizon.com libertymutual.com capitalone.com apple.com)
declare -a urls=("https://www.uber.com/us/en/ride/" "https://www.target.com/c/top-deals/-/N-4xw74" "https://www.att.com/plans/wireless/" "https://www.verizon.com/smartphones/" "https://www.libertymutual.com/vehicle/auto-insurance" "https://www.capitalone.com/credit-cards/" "https://www.apple.com/macbook-air/")
for i in "${!sites[@]}"; do
  s="${sites[$i]}"; u="${urls[$i]}"
  echo "##### $s $(date +%H:%M:%S)"
  fresh
  nav "$s" r2-s2-deeper "$u" 60000 > /tmp/deep_$s.log 2>&1
  echo "  $(grep 'TikTok events' $CAPTURES/us-funnel/$s/r2-s2-deeper.events.txt | head -1)"
  echo "  url: $(grep -o 'landing=[^ ]*' $CAPTURES/us-funnel/$s/r2-s2-deeper.events.txt | head -1 | cut -c1-120)"
done
echo "DEEPER DONE $(date +%H:%M:%S)"
