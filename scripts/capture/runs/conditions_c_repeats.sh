#!/bin/bash
# Condition test C (repeat sessions): 4 sites x 3 repeat rounds (desktop, no TT params).
export KEEP_BROWSER_FLAGS=1
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/condition_helpers.sh"
echo "C start $(date +%H:%M:%S)"
home_url() { case "$1" in nike) echo "https://www.nike.com/";; statefarm) echo "https://www.statefarm.com/";; ulta) echo "https://www.ulta.com/";; samsung) echo "https://www.samsung.com/us/";; esac; }
deep_url() {
  case "$1" in
    nike) echo "https://www.nike.com/t/air-jordan-4-retro-pink-thunder-womens-shoes-fb96Wvxt/HV0823-001";;
    statefarm) echo "https://www.statefarm.com/insurance/auto";;
    ulta) echo "https://www.ulta.com/shop/fragrance/all";;
    samsung) echo "https://www.samsung.com/us/monitors/gaming/27-inch-odyssey-oled-g8-g80sh-4k-gaming-monitor-sku-ls27hg802snxza/";;
  esac
}
for s in nike statefarm ulta samsung; do
  for n in 1 2 3; do
    echo "##### $s rep$n $(date +%H:%M:%S)"
    start desktop 2>&1 | head -1
    nav "$s" "r3-rep${n}-1-home" "$(home_url $s)" 2>&1 | tail -1
    if [ "$s" = samsung ]; then accept samsung "r3-rep${n}-1b-accept" 2>&1 | grep -E 'clicked|NOTHING' | head -1; fi
    nav "$s" "r3-rep${n}-2-deep" "$(deep_url $s)" 2>&1 | tail -1
    sum3 "$s" 2>&1 | grep -A 7 "r3-rep${n}-" | cut -c1-230
  done
done
echo "TEST C DONE $(date +%H:%M:%S)"
