# Round 4 research notes (2026-12-23, deep-dive for the briefing)

Scope chosen by the user: A1 pixel config/diagnostics, A2 cross-vendor parity, A3 opportunity sizing, A4 product benchmarking,
A5 large-sample check, A6 real ad landing pages. No new US-IP run. Deliverable added: presentation deck.

## A1. What the TikTok SDK itself sends (existing US captures, toolkit/out/*/ *.har, endpoint analytics.tiktok.com/api/v2/*)

Script bodies (events.js, main.*.js) were NOT saved in the HARs (bodylen 0), so pixel settings are read from request payloads only.

- All 8 pixel sites run pixel.js 2.2.1.
- Every site auto-sends `LandingPageView` and `EngagedSession` (properties.lpv_trigger_type = `duration_10s` or `second_jump`).
  These are SDK-generated, not configured by the site. EngagedSession fires exactly 10.0 s after LandingPageView, or on second page.
  => TikTok already has an "Engaged Session" traffic optimisation goal (official help, last updated Nov 2025:
  https://ads.tiktok.com/resources/help/article/about-engaged-session?lang=en ; metrics "Engaged session (web)" from pixel and
  "Engaged session (TikTok)" from non-pixel sources; Adweek 2025-07-30 exclusive; ppc.land 2026-12-22 notes the no-pixel variant
  works only in select regions). **This makes R13 of the previous report (ask for an optimisable engaged-visit event) wrong as written.**
- Automatic collection via /api/v2/pixel/act:
  - `Metadata` on page view (open graph, json_ld, microdata, meta title/description): Sephora, Crocs, Gymshark, Samsung, State Farm, Ulta.
    Not seen on Fashion Nova (3 files) and Nike (2 files).
  - `Click` / `Direct` (page_trigger `Click`, `tts-lr-page-first-click`) with element tag, class, id, destination, inner_text, xpath,
    x/y position: Sephora (e.g. inner_text "Skincare", "TERMS OF USE", a product tile's full text), Gymshark (add-to-cart button span).
  - State Farm: `Direct` with page_trigger `tts-lf-form_visible` and monitor `form_funnel:form_visible` (form detection on an insurer's homepage).
  - /api/v2/pixel/inter action `Pf` with click/scroll counters (ct, st): Sephora, Gymshark.
- Crocs: /api/v2/monitor custom_name `cdp_visiter_plugin`, custom_enum `ga_data_detected`, message
  `{"path":"dataLayer[13].transaction_id","event":"conversion","value":"5437..."}` on 7 of 7 page loads. The SDK reads the site's GTM dataLayer.
- `partner` field in payloads: Tealium (Crocs, Ulta), Blotout (Fashion Nova). TikTok knows which integration sent each event.
- SDK-side identifier diagnostics exist in every payload (`signal_diagnostic_labels`, 10 keys: raw/hashed email/phone, auto, eb variants).
  - 7 sites: all `missing` on every event.
  - Gymshark: `raw_email` = `{"label":"valid","abnormal_types":["domain_typo"],"suggested_values":["019d…"]}` on 14 payloads
    (Pageview 2/8, ViewContent 3/3, AddToCart 1/1, EnrichAM 4/4); `_inspection.identity_params.email_is_hashed = ["plain_email","plain_mdn_email"]`.
    So the SDK received the placeholder email in plain text, hashed it itself, flagged a domain typo and still labelled it valid.
    `external_id` goes on the wire unhashed (`GA1.1.2056998887.…`). `EnrichAM` event sent 4 times.
  - Fashion Nova: identity_params all `empty_value`; external_id present on all 6 events.
- No consent / LDU / GPC field in any TikTok payload context on any site (context keys: ad, csct, csid, css, device, library, page,
  page_csid, pageview_id, pixel, session_id, user, userAgent, variation_id). Consistent with finding 7.
- /api/v2/monitor `time_to_navigation_start`: Crocs 54.1 s and 13.2 s, State Farm 37.7 s (late SDK load on the datacenter IP, already a stated limit).
- `analytics-ipv6.tiktokw.us/ipv6/enrich_ipv6` event `EnrichIpv6` (17 requests): second call to collect the IPv6 address.
- Public context: Disconnect + BBC Future (Feb 2026) documented the December 2025 pixel update: `CDP_VISITER_PLUGIN` (reads every
  dataLayer.push), `TEXT_TREE_WALKER_PLUGIN`, `aam_data_layer`; script ~30% larger; health sites with Auto Advanced Matching.
  TikTok's own help page recommends Manual Advanced Matching for regulated or sensitive industries.
  https://disconnect.me/research/tiktok-pixel-tracking-health-data
  https://www.bbc.com/future/article/20260210-tiktok-is-tracking-you-even-if-you-dont-use-the-app-heres-how-to-stop-it
  Our captures independently show the same plugin names live on Crocs (cdp_visiter_plugin) in Dec 2026.

## A2. Same-site parity: what Meta, Google, Pinterest, Bing receive on the same captures (US IP HARs)

Privacy signals on the wire (TikTok payloads carry none on any site):
- Meta `dpo=LDU&dpoco=0&dpost=0`: Sephora 9/9 events, Samsung 10/10, AT&T 3/3, State Farm 2/4 (one of two pixel calls per page).
  Crocs 0/14 (the LDU logic exists in utag.16.js but is conditional and did not fire in these sessions). Gymshark: `dpo=` empty on 2 Shopify web-pixel events.
  **Correction to round 3:** "Sephora and Crocs set LDU for Meta" should read: on the wire LDU reaches Meta at Sephora, Samsung, State Farm, AT&T;
  Crocs has it in container config only.
- Google consent mode: `gcs=G111` with gcd showing default-denied then granted (`r`) at Gymshark and Nike; `G111` granted (t/v) at Fashion Nova;
  `G1--` at Sephora, Verizon, Capital One. Every Google request carries gcd/npa/dma on all 15 sites.
- Microsoft UET consent (`asc=G`, `consent` events): Crocs, Gymshark, Nike, Verizon, Uber.
- Pinterest `pd.opt_out_type`: Ulta (all), Verizon.
Event id (dedup key):
- Meta `eid`: Sephora 9/9, Crocs 13/14, Fashion Nova 6/6, Nike 3/3, Samsung 8/10, Ulta 3/3, State Farm 2/4, AT&T 3/3, Liberty Mutual 4/4; Gymshark 11/40.
- TikTok event_id: Crocs all site events, Fashion Nova all site events, Sephora 5/8, Nike ViewContent only; Gymshark 0, Samsung 0, State Farm 0, Ulta 0.
  => Samsung, State Farm, Ulta send a dedup id to Meta but none to TikTok.
- Pinterest event_id on every named event at Sephora, Crocs, Gymshark, Nike, Ulta, AT&T, Verizon. Snap `cdid` at Nike, State Farm, AT&T.
Identifiers:
- Meta `ud[external_id]` (64-char hash): Crocs 13, Fashion Nova 6, AT&T 3, Verizon 8. TikTok external_id: Fashion Nova only (Gymshark sends raw _ga).
- Pinterest `pd.external_id`: Sephora 7, Gymshark 19, Verizon; `pd.em` real 64-char value at Verizon; Crocs `ed.em` present but empty (20).
- Google Enhanced Conversions switched on (`ec_mode=a`, `em=tv.1` / `emd=tvd.1`, i.e. enabled but no user data on anonymous pages):
  State Farm, AT&T, Liberty Mutual, Target. Sephora has `ecsid` only.
Automatic collection is not unique to TikTok: Meta `SubscribedButtonClick` with `cd[buttonText]`, `cd[formFeatures]` at Sephora (5), Gymshark (7),
Fashion Nova (2); Meta `pmd[...]`/`mft[microdata]` page metadata at Crocs, Gymshark, Fashion Nova, Samsung, Verizon. What is specific to TikTok is the dataLayer reader.
First-party server-side GTM endpoints (requests carry `sst.*`): Fashion Nova `www.fashionnova.com/metricsa/g`, Nike `collect.nike.com`,
State Farm `sst.statefarm.com`, Samsung `us.event-tracking.samsung.com`. Infrastructure able to forward to any Events/Conversions API.
Uber homepage: only Bing, Google and a Meta script load; no Meta event fired.

## A4. Product benchmarking (public docs; what TikTok already has vs real gaps)

Already available in TikTok (recommendations must not claim these are missing):
- Event Match Quality score in Events Manager (weighted average of match key coverage; introduced late 2024 per Triple Whale).
- Diagnostics tab (issue, severity, impacted ads, sample events); connection-method view (browser only / server only / both); dedup info.
- Events API Gateway (help page Aug 2025; multi-tenant host; dedup by event_id or _ttp; Stape hosts it; custom domains).
- Pixel cookie consent mode (business-api.tiktok.com/portal/docs/pixel-cookie-consent-mode/v1.3; default opt-out and opt-in), Limited Data Use, Manual vs Automatic Advanced Matching.
- Engaged Session optimisation goal for traffic campaigns (help page Nov 2025; Adweek 2025-07-30; ppc.land 2026-12-22: the no-pixel variant only in select regions).

Real gaps to argue:
1. EMQ measures coverage, not validity. Meta Dataset Quality API (updated 2026-10-21) added in Sept 2026 issue types "email placeholder", "phone placeholder", empty IP, relay IP, FBC coverage; plus event delay, dedup, freshness, "additional conversions reported", breakdown by spend/ad set, programmatic for partners/agencies at scale. No TikTok programmatic equivalent confirmed (unverified; only Measurement API found in tiktok-business-api-sdk).
2. Meta one-click "Conversions API with Meta" (April 2026, no hosting; critics: browser sends the event twice) and Signals Gateway; TikTok Gateway needs a host.
3. Google tag gateway for advertisers (first-party serving; GA June 2026 on Google Cloud, Cloudflare, Akamai, Fastly; Google's "11% uplift in signals" is tag signals, not conversions; not deployable on standard Shopify storefront/checkout); Google Tag Diagnostics statuses; Enhanced Conversions diagnostics.
4. Privacy-signal adoption gap is about defaults and partner templates, not capability: 0/8 pixel sites use TikTok consent mode or LDU while 4 send LDU to Meta on the wire.

## A5. Large-sample public data (verified by fetching the pages on 2026-12-23)

- Suff Digital analysis of HTTP Archive (24 monthly snapshots, mobile homepages): TikTok Pixel on 255,413 homepages in Sept 2026 = 1.65% of 15,470,478; +15.5% YoY (221,176); flat 198,912 to 208,966 from Nov 2024 to Jul 2025, growth from Aug 2025. Meta Pixel 2.39 million homepages = 9.4x TikTok. X ads pixel 253,066 (-20.7% YoY); Reddit Pixel 38,737 (+44.8%). https://www.suffdigital.com/resources/data-studies/tiktok-pixel-adoption-growth
- W3Techs comparison (fetched 2026-12-23): Meta Pixel 8.2% of all websites vs TikTok Pixel 0.7%. Among sites with a known traffic analysis tool: Meta 14.5% overall, 19.1% in top 1M; TikTok 1.2% overall, 3.0% in top 1M (further rank columns 2.2%, 1.2%, 0.2% for TikTok vs 14.6%, 11.7%, 9.2% for Meta; column labels not captured, do not cite those). https://w3techs.com/technologies/comparison/ta-facebookpixel,ta-tiktokpixel
- Web Almanac 2025 Privacy chapter: 75% of pages have at least one tracker; Google Analytics 53%, Facebook Pixel 16%; DoubleClick 32%, Facebook 22% (WhoTracksMe). Third Parties chapter: facebook.com on 21% of pages; names server-side tracking and CNAME cloaking as reasons client-side measurements are a lower bound; consent signals: TCF 18% of sites, USP 9 to 17%, GPP 3 to 6%. https://almanac.httparchive.org/en/2025/privacy , /third-parties
- DuckDuckGo via BBC Future (Feb 2026): TikTok trackers on 5% of top websites vs Google about 72%, Meta about 21%.
- Reading: on the whole web TikTok's pixel footprint is about one ninth to one twelfth of Meta's. Our sample of 24 completely scanned sites (9 with the TikTok pixel = 38%) sits far above the web average for TikTok (1.65%), as expected for top advertisers, but the direction is the same: Meta and Google tags are present on almost every site, TikTok on a minority.

## A6. Beyond the homepage, via urlscan.io public search (last 365 days, all subdomains and paths of each apex domain)

Method: data/collect_urlscan_landing.py; results data/urlscan_landing.json. Search-level only: "scan contacted analytics.tiktok.com" yes/no. The per-scan result API needs a login, so events and pixel IDs on those pages are not available. urlscan is a convenience sample (pages people submitted, many from non-US scanners, no consent interaction).

Brands with zero TikTok contact on any scanned page: Walmart 0/205, Target 0/161, Verizon 0/155, Capital One 0/146, Allstate 0/119, Vinted 0/58, Liberty Mutual 0/47, Lego 0/40, Supercell 0/36, H-E-B 0/9, Dollar Tree 0/4. Sample mix (first 100): Target www 88 (/ 27, /p product pages 24, /c 10, /help 9, /login 6); Walmart www 82 (/ 44, /blocked 15, /shop 9, /account 7, /ip 6, /browse 5); Verizon (/ 44, /ngauth 12, /business 8); Capital One (/ 66, /credit-cards 5); Allstate mostly agents.allstate.com agent pages (69). So for Target and Walmart the absence extends to product and category pages in this sample.

Brands where TikTok appears away from the homepage:
- DoorDash 136/229: 97 of the first 100 are merchants.doordash.com/en-us/switch-to-doordash (merchant acquisition landing page with campaign parameters), 2 www city pages, 1 dasher blog. Consumer homepage is not where the pixel is.
- Uber 6/505: auth.uber.com/v2 sign-in flow for Uber Eats x3, m.uber.com/go/pickup x1, www.uber.com/us/en/deliver/shop-and-pay x1, www.uber.com/br/pt-br/business x1. Our US homepage capture had no TikTok.
- Amazon 9/6602: product detail pages (/dp/, with creator affiliate tags) x7, /checkpoint/continue x2. One further scan is a TikTok ad click-through (ttclid in URL) to a product page with tag=ustiktoksp-20&source=ps-sl-shoppingads-lpcontext: Amazon attributes TikTok ads with its own associate tag and URL parameters.
- Samsung 90/715: /us/business x33 (incl. samsungads), /us/ x11, /ca/ x8, /us/smartthings x6, /us/apps x5, shop.samsung.com x10.
- Adobe 672/3538 (19%): www.adobe.com 48, helpx.adobe.com 22, portfolio.adobe.com 18, developer.adobe.com 5, business.adobe.com 2 (of the first 100).
- Disney+ 11/78 (homepage 9, /identity/login 2); Ulta 6/10 (homepage); McDonald's 2/44 (only the AU site).
- No data: att.com, apple.com, statefarm.com, keytruda.com return 0 scans for every query form; urlscan does not expose scans of these domains in public search. This is "no data", not "no TikTok".

Real TikTok ad click-throughs (page URL contains ttclid): 106 scans in 365 days; 24 (23%) contacted analytics.tiktok.com, 82 (77%) did not. The sample is dominated by long-tail and suspicious domains (.shop, .top, vercel.app, workers.dev; urlscan is a security tool and people submit suspicious links), so it says nothing about top advertisers. It does show that a large share of TikTok ad landing pages submitted to a security scanner run no TikTok pixel at all, which is relevant to traffic quality and advertiser vetting, not to signal products.
