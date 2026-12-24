# Tag deep-dive notes (interim, 2026-12-22)

Sources: tag-manager containers downloaded from public CDNs into `data/tags/<site>/`, plus the
headed-browser stub-queue captures in `data/browser/`. Everything below is read from container code
unless marked "observed live". The TikTok SDK itself never loaded (China IP), so no real payloads.

## Crocs (Tealium iQ, profile crocs/main-composable, 75 tags)
- TikTok = Tealium's official TikTok template (tag 516, tid 20119, `ttq._partner="Tealium"`).
- Pixels: US+CA share `C0UJFC6F998V43B9CQH0`; DE/JP/GB/FR load two pixels each; separate pixel
  `CSG05GBC77U8G0CRAT90` for `customFormSubmit` (customization-success page).
- Event map (tealium_event -> TikTok): confirm->CompletePayment; product/productset/quickLook/
  product-soldout->ViewContent; cartAdd->AddToCart; wishlistAdd->AddToWishlist; checkout->InitiateCheckout;
  paymentMethod (and checkoutStep:payment)->AddPaymentInfo; search/nullsearch->Search;
  customFormSubmit->SubmitForm; **qualityTraffic->Download**.
- Identity: `userEmailHashed`->sha256_email; phone only on confirm: `SHA256(userPhone.replace(/\D/g,''))`
  (no country code added) ->sha256_phone_number; no external_id. `auto_identity_tracking` true, so
  `ttq.identify(user_data)` is called on load and before every event, with `{}` for anonymous users
  (observed live: 2-3 empty identify calls).
- event_id: md5(timestamp-random-event-tagid) on every event, also stored in `utag.globals` as
  `tiktok_event_id_<Event>` (the hook Tealium Collect/EventStream uses for Events API dedup).
  Whether EventStream->Events API is actually on: not verifiable.
- Single-item events send top-level content_id (not `contents`); multi-item send `contents`.
- Other vendors' event maps in the same profile: Meta 9 (ViewContent, Search, InitiateCheckout, Purchase,
  AddToCart, Lead, FormSubmission); Criteo 9; RTB House 11; Snap 5; Reddit 5; X 8; Pinterest 1 mapped;
  Google Ads several; MS Ads retail. TikTok has the widest standard-event coverage (13 mappings).
- Issues: (1) `Download` used for an engaged-visit signal; (2) phone hashed without +country code;
  (3) empty identify calls; (4) legacy name CompletePayment; (5) no external_id; (6) no newsletter/
  registration event for TikTok while Meta has Lead and Snap has SUBSCRIBE.

## Gymshark (GTM-WQXVFFG, container version 1064, 545 tags)
- TikTok = 6 custom HTML tags: base (`ttq.load(<pixel by host>)` + `ttq.page()`), ViewContent, AddToCart,
  AddToWishlist, InitiateCheckout, Purchase.
- Pixel by host: US/www `C8PM4U59481U83L7JFP0`, UK `C2IIL1IQV140ORDJ7O0G`, DE `C2IILHVMU8QAJ3JEPIBG`,
  ROW `C64LIH9RBA57FARJKB9G`, EU `C64LQ34GJNOBIGP7BRK0`, NL `C64LKHSGJNOBIGP7BQCG`, FR `C64LJ4SGJNOBIGP7BQ70`,
  AU `C64LTBPRBA57FARJKD80`, Nordics `C64G4JSGJNOBIGP7ATP0`, CA `C9BAFCJC77U9N0P9DF70`, default `C2IIM27MU8QAJ3JEPICG`.
- Triggers: base on `OptanonLoaded` and on every `gtm.historyChange` (re-runs the whole loader + `ttq.load`
  on each SPA navigation); ViewContent on `ee-productView`; AddToCart on `ee-addToCart`; InitiateCheckout on
  `ee-checkout` step 2; AddToWishlist on click of PDP wishlist button; Purchase on `ee-transaction` under /checkouts/.
- Identity on every event: `ttq.identify({external_id: <_ga cookie>, email: window.intercomSettings.email,
  phone_number: <dataLayer customerId>})`. **phone_number is filled with customerId**, not a phone number.
  Purchase uses GTM's user-provided-data email variable instead of the Intercom email.
- **No event_id on any TikTok event.** No Search, AddPaymentInfo, CompleteRegistration.
- ID levels differ: ViewContent content_id = product id with content_type `product_group`; AddToCart
  content_id = variant.id with `product`; Purchase contents use product id with `product`.
- Same container, other vendors: Reddit passes `conversionId` (dedup) + mParticle email + MPID as externalId;
  Snap passes hashed email on purchase (but `_ga` cookie as user_email on PDP/pageview, also wrong);
  Meta browser tags only PageView/ViewContent/AddToCart/custom "Loyalty Sign Up" (no browser Purchase, so
  Meta purchase is presumably server-side); Pinterest 7 tags; MS Ads 6; Applovin 7; TTD 5; Amazon 4;
  Floodlight 3; Google Ads 13; GA4 215. mParticle CDP is present on the site.
- Observed live: only `ttq.page()` on home and on a gift-card PDP.

## Fashion Nova (GTM-5R54C8M version 967 + Blotout EdgeTag)
- GTM has no TikTok/Meta/Snap tags (GA4 60, Optimizely events, RTB House, Attentive, Northbeam, Applovin,
  MS Ads, Google Ads, Meta CAPI param helper script).
- TikTok pixel `CNAIAVBC77U398K7PQ10` is driven by a first-party server-side tagging endpoint
  `ldpsh.fashionnova.com` (`/init`, `/tag`, `/data`, `/consent`; cookies `tag_user_id`, `tag_session`,
  `blotout_get_data_cached`) = Blotout EdgeTag pattern (inferred from endpoints and cookie names).
- Observed live: `identify({external_id: "<uuid>-<ts>"})` (EdgeTag user id) + empty identify calls;
  Pageview and PDP ViewContent {value, currency, content_type, price, quantity, content_id (product id),
  content_name, content_category} with event_id `base64(event)-uuid` placed inside the properties object
  rather than the 3rd argument. Server-side leg not observable.

## Samsung US (Adobe Launch 72afb75f5516/b3dcdda64f0f, 146 rules + Tealium EventStream)
- Launch rule `LC-B2C-AD(TikTok)-CM-WL`: on window load / `gdpr_consent` direct call, if not in the shop app,
  TrustArc prefs allow (or opt-out model), **date range ends 2026-12-31T23:59Z** -> loads base pixel
  `CG3RMEJC77UENQEJPDQ0` and `ttq.page()`. No other browser TikTok events, no identify, no event_id.
- Commerce events go server-side: page code sets `utag_data.es_trigger` = es_page_view / es_home /
  es_view_item_list / es_view_item / es_search with `es_tiktok_content_type`, `tiktok_product_price`, and
  sends via Tealium Collect (EventStream). Click IDs (ttclid, ScCid, twclid, rdt_cid, msclkid, Rakuten)
  are copied from the query string into JS-set first-party cookies for 365 days on .samsung.com.
- Rule-name counts: Meta 6, Google Ads 5, Floodlight 4, Criteo 3, TTD 2, Bing 2, TikTok 1.
- Risks: browser Pageview has no event_id while EventStream also has es_page_view (dup risk if both map to
  Pageview); JS-set ttclid cookie is capped at 7 days in Safari; rule expiry date.

## Local headed-browser homepage matrix
See `data/local_scan_matrix.json`. Correction: Walmart's "google_ads" hit there is a
`tpc.googlesyndication.com/simgad` ad creative (an ad being displayed), not a Google Ads tag.
New in pass 2: att and verizon full stacks without TikTok; mcdonalds Google Ads + CM360 + GTM + Launch;
keytruda GTM only; adobe and supercell no ad vendors on homepage (likely consent-gated); disneyplus
region-blocked; doordash/uber/statefarm interstitials.

## TikTok documentation checks (2026-12-22)
- ads.tiktok.com help "How to adopt TikTok's updated standard events": SubmitForm renamed to Lead,
  CompletePayment renamed to Purchase; legacy names keep working; ClickButton and PlaceAnOrder sunset in 2027.
- business-api.tiktok.com event-deduplication v1.3: event_id goes in the 3rd argument of ttq.track;
  same pixel + event + event_id within 48h is deduplicated; Pixel+Events API copies within 5 min are merged.
- Tealium TikTok tag docs: unhashed phone must be E.164 (+country code) to be collected.

## Traffic composition (Similarweb search snippets only; full pages could not be fetched)
- sephora.com: Direct 56.12% of desktop visits; organic search 2nd; paid search 3rd.
- fashionnova.com: Direct 65.03% desktop; organic search 21.2%.
- crocs.com: organic search 25.2% desktop (top); direct 2nd; paid search 3rd; desktop social from Facebook, Pinterest, LinkedIn.
- gymshark.com: organic search 35.18% desktop (top); direct 2nd; display 3rd; desktop social from YouTube, Facebook, Instagram.
- samsung.com (global): organic search 36.91%; direct 2nd; display 3rd.
- walmart.com: direct 36.44%; organic 2nd; paid search 3rd.
- Limitation: desktop-weighted panels; TikTok traffic is mostly mobile in-app, so these numbers cannot size TikTok's share.

## Local call-level funnel captures (2026-12-22, Shanghai IP, headed agent-browser)

Method: `toolkit/localcap.sh` + `calldump.js` read the vendor stub queues (`ttq`, `ttq._i[pixel]`, `fbq.queue`,
`pintrk.queue`, `snaptr.queue`, `rdt.callQueue`, `uetq`). TikTok and Meta SDKs cannot load from this IP, so the
queues keep every call the site made, in order, with arguments. Evidence level: `observed-call` (what the site's
tag code passed to the vendor API). It does not show what the SDK adds on the wire (auto events, hashing,
`context.ad.callback`), and the IP is non-US, so consent defaults may differ from the US.
Raw files: `toolkit/out-local/<site>/<step>.calls.{json,txt}` + `.png`.
Do not open Sephora with `--init-script`: in one run with an init script Adobe Launch never loaded (69 s);
in the runs without it Launch loaded within 18 s. Snap and Reddit SDKs do load here, so their queues are empty.

### Sephora (one continuous session s0 to s6; pixel C4E2IGE9UAPKMTRVH0H0)
- s0 home: TikTok `track Pageview {value:"0.00", content_type:"product"}` with event_id `pageview<id>`; no identify.
  Meta PageView (LDU option set), Pinterest PageVisit.
- s3 search: TikTok Pageview only. Meta `Search` (Search_string + Content_ids), Pinterest `Search`. SEP-6 confirmed for search.
- s2 category (reached by clicking "Skincare"; a direct URL load of /shop/... returns Akamai Access Denied):
  TikTok `SubmitForm {currency:"USD", quantity:0, value:"0.00", content_category:"Skincare", content_type:"product_group", brand:""}`
  with event_id `viewcategory<id>`. Meta custom `ViewCategory` (20 content_ids), Pinterest `ViewCategory`. SEP-3 confirmed.
- s4 PDP: TikTok `Pageview {value:74}`, `identify {external_id:"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"}`
  (sha256 of the empty string), `ViewContent {quantity, price:74, value:74, currency, content_id:"2785434", content_name,
  content_type:"product", brand, content_category}`. SEP-1 confirmed on PDP (not called on home, search or category), SEP-2 and SEP-4 confirmed.
- s5 add to basket: second identify with the same empty-string hash; TikTok `AddToCart` with event_id, **no currency**
  (Pinterest AddToCart has currency USD; Meta has value + contents). SEP-5 confirmed.
- s6 basket: TikTok Pageview only; Meta custom `ViewCart`. SEP-6 confirmed for basket.
- s7 checkout: clicking Checkout returns a site error ("Something went wrong. Please try again later or from another device."). Blocked, not bypassed.
- event_id: every advertiser call carries one (prefix + shared id); Meta/Pinterest use the same id with a hyphenated prefix.
- `ttclid` cookie present on every step of the session. No email/phone passed anywhere while anonymous.

### Crocs (pixel C0UJFC6F998V43B9CQH0, partner Tealium)
- s0 home: `identify({})` twice; `Pageview {}` with md5 event_id. Site sets no `ttclid` cookie itself (only the SDK would).
- s4 PDP: `identify({})` x3; `ViewContent {content_id:"10001001", content_type:"product", content_name, content_category:"clogs", price:49.99, value:49.99, currency:"USD"}`; `Pageview`.
  Same page: Meta `init(pixel, {external_id:"<uuid>"})` and Reddit `init(id, {externalId:"<same uuid>"})`. TikTok gets no external_id. CRO-1 confirmed with a same-site contrast.
- s5 add to cart: site refuses ("We couldn't add this item to your cart. Please try again in a moment."), same message the US
  datacenter run got. It fails on both IPs, so the cause is automation detection, not the datacenter IP. Needs a human in a normal browser.

### Gymshark (pixel C8PM4U59481U83L7JFP0, GTM-WQXVFFG)
- GTM blocking rule: tags 486 (TikTok base), 487, 489, 490, 492 and many others are blocked unless dataLayer `OptanonActiveGroups` contains `C0004`.
- From this IP C0004 is active by default: the base pixel (`ttq.load` + `ttq.page`) ran on the homepage before any click on the
  "Continue To Website" notice banner. The proxy run's "TikTok only after consent" is therefore not reproduced here; US default still to be checked.
- **Direct landing on a PDP loses TikTok ViewContent** (3 of 3 full page loads, including one with stored consent): dataLayer order is
  `ee-productView` then `OneTrustLoaded/OptanonLoaded`. At `ee-productView` the consent groups are not in the dataLayer yet, so tag 489 is blocked
  and never replayed. Queue after load: only `["page"]`. Meta still gets ViewContent with an eventID through a second, non-GTM pixel (1263319854288554).
- In-site navigation to another product (history change): TikTok `identify {external_id:"GA1.1.<...>" (raw _ga cookie), email:"no@email.com"}`
  then `ViewContent {content_id:6806725820618, content_type:"product_group", content_name, quantity:1, price:"60.00", value:"60.00", currency:"USD"}`
  with no event_id argument. GYM-1, GYM-3 (source), GYM-5 (ViewContent half) confirmed. No phone_number key while anonymous (GYM-2: field absent).
- New: anonymous visitors are identified with the placeholder email `no@email.com` (sha256 `56515b4823df94824d94de8d27c2696d00cc7931848c331687f6e4a56da8f54c`).
- Base tag is once-per-load: no second `ttq.page` on history change (GYM-4 not supported at call level).
- Add to bag not tested: both products tried had every size marked "will restock".

### Not done locally
Fashion Nova add-to-bag, Samsung funnel, any checkout step.

## Proxy run v2 (2026-12-22, US datacenter IP 144.168.61.6, AS25820): validated subset only

Source: `proxy-run/RESULTS.md` v2 + `toolkit/out/{sephora,crocs,fashionnova,proxy-b1,semrush}`. Only items checked against raw files are listed.
Corrections sent back to the proxy agent: `~/Desktop/TikTok广告埋点研究_补测与勘误清单.md` (E1-E8, tasks T1-T8, commands in section 7, helpers in `toolkit/r2.sh`).

Usable (evidence level `observed`, network):
- Payload: `POST analytics.tiktok.com/api/v2/pixel`, JSON with `event`, `event_id`, `message_id`, `context.ad.callback` (ttclid),
  `context.user`, `context.pixel.code`, `context.page`, `properties`. Auxiliary `/api/v2/pixel/act`; `analytics-ipv6.tiktokw.us/ipv6/enrich_ipv6`.
- SDK auto events with empty event_id: `LandingPageView`, `Metadata`, `EngagedSession` (`lpv_trigger_type` duration_10s / second_jump).
  `Download` on Crocs is NOT an auto event: it carries an md5 event_id (Tealium `qualityTraffic` mapping) and fired 34-46 s after PDP load in 3 runs.
- Sephora home (45 s): Pageview `{value:"0.00", content_type:"product"}`, `context.user` has only `anonymous_id`, callback present.
- Crocs: `Search` (25 contents, `query`, `value:null`), `ViewContent` (content_id 10001001, price/value 49.99, USD, clogs); advertiser events carry md5 event_id.
- Fashion Nova: browser pixel event_id equals server `eventId` from `POST ldpsh.fashionnova.com/tag` for ViewContent and Pageview on PDP and cart
  (`toolkit/out/fashionnova/pw-events.json`). FAN-1, FAN-2 confirmed.
- New pixel IDs: nike `CCUOCJ3C77UDPV42FEH0`, hellofresh `C5DGLHNGE0M3SF4IE89G`, statefarm `D71VDJJC77U0RAFV66Q0`.
- Semrush Nov 2026 (visits / mobile share): sephora 100.1M / 44.1%, crocs 18.3M / 80.7%, gymshark 23.1M / 64.7%, fashionnova 21.1M / 80.1%,
  nike 157.8M / 59.3%, ulta 79.3M / 40.9%, walmart 406M / 60.7%, target 194M / 52.4%, samsung 400M / 80.7% (global), hellofresh 10.1M / 88.9%,
  statefarm 17.6M / 77.6%. No channel split and no social/TikTok share in that source.

Not usable until retested:
- "Crocs loses ttclid on in-site navigation": each step was a new session (`_ttp` differs, no `ttclid` cookie on s2-s4).
- "SEP-1 refuted": only the homepage was tested; call-level capture shows the empty-string hash on PDP and add-to-cart.
- "Gymshark loads TikTok only after consent": waits differed between the two scans; not reproduced locally.
- "No TikTok at 26 s" negatives (ulta, samsung, uber, ...): the SDK took 25-45 s to load through that proxy, so these are unreliable.
- `vendor_matrix.json` status fields (blocked sites marked ok) and the P0/P1/P2 ranking in RESULTS.md section 7.
- Site refusals under automation: Crocs add-to-cart (both IPs), Sephora checkout (local), Sephora `/shop/*` by direct URL (both IPs; in-site click works locally).

## Proxy run v3 / round 2 (2026-12-23, same US datacenter IP, California exit): validated subset and corrections

Source: `proxy-run/RESULTS.md` v3, `funnel_matrix.json` (8 sites, 37 hypotheses all carry a status), `vendor_matrix.json`, `traffic.json`,
raw `toolkit/out/<site>/r2-*`. Checked with `toolkit/verify_r2.py <site>` plus ad-hoc HAR greps. Evidence level `observed` (network) unless noted.

Corrections to v3 (do not copy these v3 statements into the report):
- **Fashion Nova InitiateCheckout is unsupported.** v3 quotes event_id `SW5pdGlhdGVDaGVja291dA-3b3224be-…`; that id occurs in no raw file
  (only in RESULTS.md). `r2-s7-checkout-start.har` (583 entries) and `r2-s8-contact-info.har` contain no TikTok host and no
  `ldpsh.fashionnova.com/tag`; `ttq` is undefined on the checkout page. Treat FAN-4 as: AddToCart confirmed, InitiateCheckout not observed.
  Seen on checkout instead: Shopify `checkout_started` web-pixel events (`facebook_capi_enabled:true`), Optimizely `begin_checkout`, Snap, Meta
  `SubscribedButtonClick`, Northbeam collector `i.fashionnova.com/nb-collector`. A server-side TikTok event from Shopify cannot be seen from the browser.
- **Gymshark "2/2 ViewContent lost on landing" is consent, not the race.** Those two landings were before consent: `OptanonActiveGroups=",C0001,"`,
  no TikTok host contacted at all. Meta ViewContent fired before consent on both.
  The race is separately confirmed after consent: `r2-s4c-pdp` (`ee-productView` before `OptanonLoaded`) → Pageview only, no TikTok ViewContent, Meta
  ViewContent present; `r2-s4d-pdp`, `r2-s4e-pdp` (`OptanonLoaded` first) → ViewContent present. 1 of 3 lost from the US IP, 3 of 3 locally.
- **T6 "ttq object present" is wrong for 6 of 7 sites.** `state.ttq.type` is `undefined` on target/att/verizon/libertymutual/capitalone/apple
  (home and deeper page). Only uber.com has a `ttq` object, with no pixel id and no TikTok request before or after "Got it".
  The negative result (0 TikTok on home 60 s + one deeper page) stands; consent step was only done on uber, att, dollartree.
- **HelloFresh round 2 is not a TikTok finding.** The 60 s page loaded GTM only: no Meta, Snap, Bing, Criteo, TTD either (`fbq` etc. undefined),
  no consent click. Round 1 (26 s) had TikTok `C5DGLHNGE0M3SF4IE89G` plus the full stack. Status: inconsistent, keep as "pixel seen once".
- State Farm home "5 events" / Samsung "4 events" include `Metadata`; advertiser-relevant events are fewer (see below).

Validated per site:
- **Crocs** (one session, `_ttp 01MAF4ZQ58…` on s0/s2/s4): `ttclid` cookie persists, every event has `context.ad.callback`; user = `anonymous_id` only;
  ViewContent complete; `Download` (md5 event_id) also fires on the category page. Add-to-cart refused again under automation.
- **Gymshark** (pixel `C8PM4U59481U83L7JFP0`): before consent 0 TikTok (home + 2 PDP landings); after consent all events have empty event_id;
  in-site PDP: `context.user` = anonymous_id + `email 56515b48…` (= sha256("no@email.com")) + `external_id "GA1.1.<…>"` (raw `_ga` string);
  later Pageviews carry the same placeholder email. AddToCart: content_id 39795637977290 (variant), product, value/price "42.00", USD, no event_id.
  Checkout `us.checkout.gymshark.com` (Shopify): no `ttq`, only `/act` Click and `/inter` Pf referring to the PDP, no InitiateCheckout; Meta InitiateCheckout fired.
- **Sephora** (pixel `C4E2IGE9UAPKMTRVH0H0`): category event goes out as **`Lead`** (SDK renames SubmitForm), event_id `viewcategory…`,
  props `{currency:"USD",quantity:0,value:"0.00",content_category:"Skincare",content_type:"product_group",brand:""}`;
  Pageview `{value:"0.00",content_type:"product"}`; user = anonymous_id only; callback present. PDP not reached (SPA did not render, reload = Access Denied),
  so SEP-1/4/5/6 rest on local call-level evidence only.
- **Fashion Nova** (pixel `CNAIAVBC77U398K7PQ10`): first home load had no TikTok; PDP ViewContent and AddToCart carry the same id on
  `analytics.tiktok.com`, `ldpsh.fashionnova.com/tag`, Snap and a Meta gateway (`…ecs.us-east-1.on.aws/events`); props content_id 6543598878844,
  value 15, USD, quantity 1; user = anonymous_id + raw `external_id b36f4daf-…`; no email after entering a test email at checkout (no TikTok there at all).
- **Samsung US** (pixel `CG3RMEJC77UENQEJPDQ0`): before "Accept All" 0 TikTok and no `_ttp`; after: LandingPageView/Pageview/EngagedSession, empty event_id,
  anonymous_id only. PDP: TikTok Pageview only; Meta sends ViewContent + Lead. Tealium Collect (`collect.tealiumiq.com/samsung/live/2/i.gif`) PDP body has
  `es_trigger:"es_view_item"`, `es_tiktok_content_type:"product"`, `cp.ttclid`, `cp._ttp`, `product_id LS27HG802SNXZA`. That a TikTok ViewContent is then
  sent server-side is inferred, not observed.
- **Nike** (pixel `CCUOCJ3C77UDPV42FEH0`): home LandingPageView/Pageview/EngagedSession (empty event_id); PDP ViewContent with uuid event_id
  `820012c9-…`, content_id 1015989094, `content_merch_id`, product; user = anonymous_id only. Loads without a consent click.
- **State Farm** (pixel `D71VDJJC77U0RAFV66Q0`): home and `/insurance/auto` only Pageview + SDK auto events, empty event_id; has a first-party
  `sst.statefarm.com` endpoint.
- **Ulta** (pixel `CQ2N213C77U8BDE394M0`, new): TikTok loads on home and `/shop/fragrance/all` with no consent click (60 s); only Pageview + SDK auto events,
  empty event_id, anonymous_id only. No funnel test done.
- **T6 negatives at 60 s** (home + one deeper page): uber, target, att, verizon, libertymutual, capitalone, apple, dollartree (home only): 0 TikTok requests.
  doordash, lego, temu, shein, wayfair: blocked (status now correct in `vendor_matrix.json`).
- **Traffic:** Similarweb 403 for 11/11 from the proxy; `traffic.json.channels.status = unavailable`. Only Semrush visits/device split (21 sites).

Remaining gaps after two rounds:
- No browser-side TikTok event at checkout or purchase observed on any site (Gymshark and Fashion Nova checkouts have no `ttq`; Sephora/Crocs blocked).
- Sephora PDP/add-to-cart/basket: call-level only (local). Crocs add-to-cart and beyond: needs a human in a normal browser.
- Consent behaviour only for a California exit. HelloFresh inconsistent. No traffic channel split.
- Whether `external_id` must be pre-hashed by the advertiser was not confirmed from an official TikTok page (Gymshark and Fashion Nova send it raw).
