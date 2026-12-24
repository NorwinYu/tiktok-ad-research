#!/bin/bash
# Condition test B2: GPC on (desktop). 6 sites x 2 steps. No consent clicks.
export KEEP_BROWSER_FLAGS=1
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/condition_helpers.sh"
run_gpc() {
  local s="$1" d1="$2" d2="$3"
  echo "##### $s $(date +%H:%M:%S)"
  start desktop gpc 2>&1 | head -1
  nav "$s" r3-gpc-1-land "$d1" 2>&1 | tail -1
  nav "$s" r3-gpc-2-deep "$d2" 2>&1 | tail -1
  sum3 "$s" 2>&1 | grep -A 8 'r3-gpc' | cut -c1-260
}
run_gpc sephora "https://www.sephora.com/" "https://www.sephora.com/shop/makeup-cosmetics"
run_gpc gymshark "https://www.gymshark.com/" "https://www.gymshark.com/products/gymshark-training-straight-leg-legging-leggings-black-aw25"
run_gpc samsung "https://www.samsung.com/us/" "https://www.samsung.com/us/monitors/gaming/27-inch-odyssey-oled-g8-g80sh-4k-gaming-monitor-sku-ls27hg802snxza/"
run_gpc crocs "https://www.crocs.com/" "https://www.crocs.com/p/classic-clog/10001.html"
run_gpc statefarm "https://www.statefarm.com/" "https://www.statefarm.com/insurance/auto"
run_gpc ulta "https://www.ulta.com/" "https://www.ulta.com/shop/fragrance/all"
echo "B2 DONE $(date +%H:%M:%S)"
