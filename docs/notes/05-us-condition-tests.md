# Round 6 notes: US-IP retest (r3) folded into the deliverables

Date written: 2026-12-24. Previous notes: `NOTES-round5.md`.

## What was tested

- Data: `toolkit/out-r3/` (8 site folders: sephora, crocs, gymshark, fashionnova, samsung, nike, statefarm, ulta) plus the other agent's `REPORT.md`, `NOTES.md`, `summary.*`.
- Run 2026-12-23 14:49 to 16:13 UTC from 144.168.61.6 (Los Angeles datacentre). 76 captures (not 77, which I once told the user by mistake).
- Every number below was recomputed from the raw HAR files, not copied from the other agent's report. Claims E19 to E26 in `data/verify_claims.py` reproduce them; `data/evidence_index.json` has 26 rows.

## Defect in my test kit

`capture.sh` passed `--headed` on every call. That relaunched the browser and silently reset the mobile and GPC mode. The other agent found it, patched it with `KEEP_BROWSER_FLAGS`, and redid the invalid capture. I checked all 18 mobile steps (iPhone UA, width 390) and all 12 GPC steps (gpc true plus Sec-GPC header) in `.state.json`.

Permanent fix: `toolkit/r3.sh` now exports `KEEP_BROWSER_FLAGS=1` by default; `toolkit/README-r3.md` describes the defect and how to check `.state.json`. A dry run on example.com through the real capture path confirmed iPhone UA, width 390, gpc true and the Sec-GPC header on 2 of 2 requests.

## Results

Test A, mobile UA plus a test ttclid (8 sites): landing events carrying the test click id 27 of 27, next page 25 of 25 (52 of 52). `_ttp` and `ttclid` cookies on 8 of 8 sites, same `_ttp` across steps on 8 of 8. Gymshark and Samsung send nothing before consent and 4 of 4 after Accept. Fashion Nova sent no event on landing within about 50 s (cookies written, Meta also 0) and 4 of 4 on the next page.

Test B2, GPC (6 sites, 12 loads, Sephora deep page returned 403): 0 TikTok requests in every load. Control TikTok events: Sephora 4, Crocs 5, State Farm 5, Ulta 4, Gymshark 0, Samsung 0. So the GPC effect is demonstrated on four sites; Gymshark and Samsung do not load TikTok before consent anyway.
- Sephora, Crocs, State Farm: no ad-vendor request at all under GPC (State Farm no tag manager either).
- Ulta: one Google Ads remarketing tag remained (4 to 6 requests against 81 in the control, `npa=0`). All other vendors gone. "GPC removed all ad tags" is therefore wrong for Ulta.
- Only Meta event under GPC: Gymshark product page `ViewContent`, without LDU, banner unanswered. This is Meta firing before consent, not a GPC effect.
- Summary sentences must say "TikTok 0 events, Meta 1" or "once the signal is honoured"; "neither receives anything with GPC on" is too strong.

Test B1, reject (3 of 6 sites): Gymshark and Samsung, 0 TikTok requests and 0 Meta events on that page and the next. Ulta: Your Privacy Choices, Reject Non-Functional, Confirm My Choices; two OneTrust receipts with two `OPT_OUT` each; 87 s later the next page still loaded TikTok (Pageview, Metadata), Meta PageView without LDU, Snap, Pinterest, TTD, Criteo, Google. Single run. Not done: Sephora and State Farm (form required), Crocs (banner reject not clicked).

Opt-out button text reached TikTok through automatic Click events: Ulta "Reject Non-Functional" and "Confirm My Choices"; Sephora "Your Privacy Choices"; State Farm "Do Not Sell or Share My PersonalInformation". On Sephora Meta also sent `SubscribedButtonClick`; on Ulta only TikTok sent a click event.

Test C, three fresh sessions each (Nike, State Farm, Ulta, Samsung): identical 3 of 3. Second page TikTok vs Meta: Nike Pageview+ViewContent vs PageView+ViewContent; State Farm (auto page, no quote) Pageview vs PageView; Ulta (category page) Pageview vs PageView; Samsung Pageview vs Lead+PageView+ViewContent (4 of 4 including mobile).

Timing (38 loads): first TikTok event median 41.8 s, Meta 39.9 s. TikTok 3 s or more later in 13 loads (max 15.3 s on a Crocs product page), Meta in 0.

Privacy fields: 0 in 152 TikTok events. Meta LDU: Sephora 6 of 6, Samsung 40 of 40, State Farm 10 of 20, others 0; country and state 0, so it is set for every visitor. Identifiers: only Fashion Nova `external_id` (4 of 4).

## Statements corrected in this round

1. LDU role. Earlier text implied adding LDU for TikTok would keep opted-out users' events with limits. Under GPC the tags do not load, and Meta's LDU is a blanket setting. LDU is compliance parity, not signal recovery. R10 rewritten.
2. SDK load time. Earlier text read the late first event as a TikTok problem. Meta is equally late on this network; TikTok is 3 s or more behind in 13 of 38 loads.
3. "Pageview only" on top spenders. Earlier text had no same-page Meta comparison. State Farm and Ulta are level with Meta on the pages tested; Samsung's product page is the TikTok-specific gap.

The six round-5 corrections moved to the "previous corrections" list.

## What changed in the deliverables

- `report/content6.py` (new) and `report/build.py`: retest section, three corrections, finding 7 rewritten, R10/R9/R14/R2/R5/R8, legal posture, limits, method, site cases, KPI 6, test status table.
- PDF: 101 pages. New section 11 "美国 IP 复测结果" from p.39; test status table p.91.
- Dashboard: 11 tabs, new "复测结果 / Retest" tab; overview has two callouts.
- Deck: still 12 slides. Slide 3 rebuilt ("美国 IP 复测改变了三个说法"); slides 2, 6, 7, 8, 11, 12 updated. Samsung and Ulta rows on slide 11 dropped "no dedup id" to fit; the report keeps it.

## Open items

- Each GPC and reject condition ran once, on two pages. Ulta's on-page opt-out result needs a repeat and a check with the account team. Not legal advice.
- On-page opt-out not done on Sephora, State Farm, Crocs.
- "Mobile" is desktop Chrome with an iPhone UA and a 390 px viewport, not real Safari or an in-app browser.
- California datacentre IP; browser-side only.
- Samsung January rerun (after 2027-01-02, steps `r3-jan-*`) not done.
- Deck checked by thumbnails only, not opened in PowerPoint.
- Strongest validation remains Events Manager data for about 12 accounts, which only the user can obtain.
