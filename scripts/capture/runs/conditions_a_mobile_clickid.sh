#!/bin/bash
# Condition test A (mobile + ttclid): remaining 7 sites. Sephora already done.
export KEEP_BROWSER_FLAGS=1
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/condition_helpers.sh"

run_site() {
  local s="$1"; shift
  echo "##### $s $(date +%H:%M:%S)"
  start mobile 2>&1 | tail -1
  eval "$@"
  sum3 "$s" 2>&1 | tail -14
}

run_site crocs '
  nav crocs r3-m-1-land "https://www.crocs.com/?$TT" 2>&1 | tail -1
  nav crocs r3-m-2-deep "https://www.crocs.com/p/classic-clog/10001.html" 2>&1 | tail -1
'
run_site fashionnova '
  nav fashionnova r3-m-1-land "https://www.fashionnova.com/?$TT" 2>&1 | tail -1
  nav fashionnova r3-m-2-deep "https://www.fashionnova.com/products/erin-contrast-ruched-maxi-dress" 2>&1 | tail -1
'
run_site statefarm '
  nav statefarm r3-m-1-land "https://www.statefarm.com/?$TT" 2>&1 | tail -1
  nav statefarm r3-m-2-deep "https://www.statefarm.com/insurance/auto" 2>&1 | tail -1
'
run_site ulta '
  nav ulta r3-m-1-land "https://www.ulta.com/?$TT" 2>&1 | tail -1
  nav ulta r3-m-2-deep "https://www.ulta.com/shop/fragrance/all" 2>&1 | tail -1
'
run_site gymshark '
  nav gymshark r3-m-1-land "https://www.gymshark.com/?$TT" 2>&1 | tail -1
  accept gymshark r3-m-1b-accept 2>&1 | tail -2
  nav gymshark r3-m-2-deep "https://www.gymshark.com/products/gymshark-training-straight-leg-legging-leggings-black-aw25" 2>&1 | tail -1
'
run_site samsung '
  nav samsung r3-m-1-land "https://www.samsung.com/us/?$TT" 2>&1 | tail -1
  accept samsung r3-m-1b-accept 2>&1 | tail -2
  nav samsung r3-m-2-deep "https://www.samsung.com/us/monitors/gaming/27-inch-odyssey-oled-g8-g80sh-4k-gaming-monitor-sku-ls27hg802snxza/" 2>&1 | tail -1
'
run_site nike '
  nav nike r3-m-1-land "https://www.nike.com/?$TT" 2>&1 | tail -1
  nav nike r3-m-2-deep "https://www.nike.com/t/air-jordan-4-retro-pink-thunder-womens-shoes-fb96Wvxt/HV0823-001" 2>&1 | tail -1
'
echo "TEST A DONE $(date +%H:%M:%S)"
