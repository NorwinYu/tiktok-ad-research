# Round 5 research notes (2026-12-23, refinement round)

User chose: items 1-5 plus a US-IP test script (items 6-8). Deliverables to update: PDF, dashboard, deck.

## Item 5a. Two urlscan definitions found in the report (to unify)
- `sites.py` URLSCAN_TT: last 30 days before 2026-12-22, specific hosts, page.status:200 (data/urlscan_matrix.json plus later manual additions). E.g. DoorDash 228/135, Samsung 571/87, Disney+ 77/11.
- `content4.py` LANDING: last 365 days, page.apexDomain (all subdomains and paths), any status (data/urlscan_landing.json). E.g. DoorDash 229/136, Samsung 715/90, Disney+ 78/11.
- Fix: collector extended to the 9 non-top-25 sites and rerun so that every urlscan figure uses the 365-day apex definition. Also added `tk` = pages whose URL contains the token "tiktok" (utm_source=tiktok etc.).

## Item 1. Campaign objective evidence per top spender
- TikTok Creative Center: ad detail pages show Region, Industry, Objective, Brand name, Landing Page (confirmed by fetching one detail page). Brand search needs login: without login the list shows 4 ads and ignores the keyword; the list API returns 40101 no permission. The local browser cannot reach ads.tiktok.com (connection reset from this network). So per-brand lookup is NOT possible for me; the user can do it logged in.
- urlscan ttclid pages per brand (365 days): only Amazon has one (product page with tag=ustiktoksp-20). All others zero.
- Official TikTok for Business case studies found (search level, 2026-12-23):
  - Walmart: Branded Mission + TopView, awareness/reach. https://ads.tiktok.com/business/en-US/inspiration/walmart-tiktok-branded-mission
  - Vinted: app downloads via creators (UK); awareness. https://ads.tiktok.com/business/en-GB/inspiration/vinted-creators-case-study ; https://ads.tiktok.com/business/en-US/inspiration/vinted-marketplace
  - Disney+ (France): awareness and purchase intent, Pulse. https://ads.tiktok.com/business/en/inspiration/disney-france
  - Ulta Beauty: Top Feed reach plus auction Traffic objective; UB Media retail media network. https://ads.tiktok.com/business/en-US/inspiration/ulta-beauty-tiktok-beauty-month ; https://ads.tiktok.com/business/en-US/inspiration/ulta-beauty-retail-media-network
  - Supercell: Pulse, user acquisition, in-app revenue. https://ads.tiktok.com/business/en-US/inspiration/supercell-clash-royale-tiktok-one ; https://ads.tiktok.com/business/en/inspiration/supercell-squad-busters
  - Samsung: TopView + Top Feed reach; Smart+ (S25); TikTok Shop (Germany). https://ads.tiktok.com/business/en/inspiration/samsung-tiktok-case-study ; https://ads.tiktok.com/business/en/inspiration/samsung-s25
  - McDonald's: awareness, app engagement, store visits (several markets). https://ads.tiktok.com/business/en/inspiration/mcdonalds-genz
  - DoorDash (US): Dasher acquisition, lead generation, Conversion Lift Study. https://ads.tiktok.com/business/en-US/inspiration/doordash-conversion-lift-case-study
  - None found for Amazon, Liberty Mutual, Target, Adobe, Allstate, Keytruda, AT&T, Dollar Tree, Lego, Verizon, Capital One, Apple, State Farm, H-E-B.
- Working classification (to finalise): W web conversion plausible = Liberty Mutual, Adobe, Allstate, Disney+ (mixed), AT&T, Ulta, Lego (weak), Verizon, Capital One, State Farm, Samsung, DoorDash (web lead part). A app-first = Vinted, Supercell. B brand/offline = Keytruda, Dollar Tree, Apple, H-E-B, McDonald's. C closed-loop retail = Amazon, Walmart, Target.
- Strongest own-data proxy: does the site run another social ad pixel (Meta, Snap, Pinterest, Reddit)? If yes, the advertiser measures web outcomes for paid social and the missing TikTok pixel is a real gap: Liberty Mutual, AT&T, Verizon. Capital One runs Google only.

## Item 5 result. urlscan unified (collector finished, data/urlscan_landing.json)
365 days, page.apexDomain, any status. scans / with TikTok: amazon 6602/9, walmart 205/0, libertymutual 47/0, target 161/0, adobe 3538/672, allstate 119/0, vinted 58/0, disneyplus 78/11, keytruda 0, att 0, dollartree 4/0, ulta 10/6, lego 40/0, verizon 155/0, capitalone 146/0, apple 0, statefarm 0, supercell 36/0, heb 9/0, samsung 715/90, mcdonalds 44/2, doordash 229/136, uber 505/6, sephora 24/17, crocs 4/4, gymshark 8/5, fashionnova 15/8, nike 83/12, hellofresh 7/5, shein 310/0, temu 814/0, wayfair 64/5. Pages whose URL contains "tiktok": 0 for every brand. Global ttclid pages 106, 24 with TikTok.

## Item 2. Partner template audit (fetched 2026-12-23)
GTM web, official TikTok Pixel template (github.com/tiktok/gtm-template-pixel, template.tpl):
- Fields: pixel id, event, advanced matching (hashed / non-hashed, email, phone, external_id), properties (GA ecommerce data layer ON by default), De-duplication "Event ID" = optional free field, no default.
- No consent field, no LDU field, no switch for automatic collection (words consent / limited data use: 0 hits).
- Validation: warns when a value given as plain email looks like SHA-256 (double-hash) or a "sha256_" field is not a hash. Nothing for empty or placeholder values.
GTM web, Meta Pixel template (github.com/facebookarchive/GoogleTagManager-WebTemplate-For-FacebookPixel):
- Has "Consent Granted (GDPR)" field (fbq consent grant/revoke), "Data Processing Options" group with a "Limited Data Use (LDU)" checkbox + country + state, "Disable Automatic Configuration" checkbox, "Event ID" field (optional), "Enable Advanced Matching", and "Opt in to a Meta-enabled Conversions API integration" with defaultValue true.
GTM server, TikTok Events API template (github.com/tiktok/gtm-template-eapi):
- event_id = tag field OR eventData.event_id (automatic fallback). ttclid read from URL, then cookie, and written back to a ttclid cookie; _ttp read from cookie. user data hashed (skips values already hashed). partner_name GoogleTagManagerServer. No limited_data_use, no consent handling (0 hits).
GTM server, Meta Conversions API tag (github.com/facebookincubator/ConversionsAPI-Tag-for-GoogleTagManager):
- event_id = eventModel.event_id. data_processing_options (+country, +state) passed through automatically from the event. Extends fbp/fbc cookies; optional event enhancement cookie.
Tealium (docs.tealium.com):
- TikTok Pixel tag: options "Generate Event ID" (needs Tealium Collect tag), automatic identify when user data is populated (on by default), automatic Pageview, "Limited Data Use" option and `ldu` mapping. No consent grant/revoke mapping.
- Facebook Pixel tag: "Generate Event ID", Cookie Consent mappings (grant / revoke), Limited Data Use mappings (use_ldu, geolocate, California), autoConfig toggle.
- TikTok Events connector: Event ID mapped per event from tiktok_event_id_<EVENT>_<TAG_UID>; ttclid, user agent automapped; "Limited Data Use" parameter exists.
- Facebook Conversions connector: "Automatic Deduplication" setting finds the event id attribute by itself; Data Processing Options parameter (LDU / None).
Segment (Twilio):
- TikTok Conversions: Event ID optional, "Limited Data Use" boolean optional, ttclid and _ttp fields. FAQ: "If you independently placed the TikTok Pixel... reach out to your TikTok representative" for dedup.
- Facebook Conversions API (Actions): Event ID optional, Data Processing Options boolean + country + state per action.
mParticle:
- TikTok Event: event_id defaults to source_message_id. No LDU, consent or CCPA setting on the page (0 hits).
- Facebook Event: "Send CCPA Limited Data Use" setting (enum, default Never), CCPA opt-out status mapped to a field. Event Match Quality Dashboard inside mParticle, fed by Meta's Dataset Quality API; supported outputs are Meta only ("Support for additional CAPI partners may be added over time").
Shopify:
- Meta: from 2026-11-11 the Standard / Enhanced / Maximum levels are gone; connecting a Meta pixel turns customer data sharing on (pixel + Conversions API) unless an older Standard/off setting was saved.
- TikTok: see below (to confirm).

## Item 3. Extra public evidence found
- TikTok for Business blog (privacy-enhancing technologies): advertisers with Advanced Matching enabled saw 37% lower CPA and 103% lift in conversion rate vs advertisers without. Observational comparison. https://ads.tiktok.com/business/en-US/blog/evolving-ads-ecosystem-privacy-enhancing-technologies
- Google: enhanced conversions, median conversion-rate improvement 5% on Search, 17% on YouTube. https://services.google.com/fh/files/misc/enhanced_conversions_overview.pdf
- Google: consent mode modelling recovers on average more than 70% of ad-click-to-conversion journeys lost to consent. https://blog.google/products/marketingplatform/360/conversion-modeling-through-consent-mode-google-ads/
- Dedup failure: only vendor/agency blog claims (reported CPA halves when events are double counted). No platform-published number.

## 第 5 轮收尾：整合、更正与交付物状态（2026-12-23 晚）

### 整合时发现的额外问题与处理
- `_pretty` 大小写缺陷：证据索引里行尾的站点小写键（如 "ulta" 在句尾）不会被替换，改为词边界正则替换。
- R10 证据里 "Crocs 为 0/14" 改为 "Crocs 的 13 个事件都没有"（14 个请求里有 1 个不带事件名，索引 E05 已说明）。
- R15 证据里 mParticle 长句缩短；模板审计 notes 删去一条与 R15 重复的 mParticle 看板说明（保留在 R15 证据里）。
- 印刷版模板表不再带图例（图例的四色语义不适合该表），仪表盘保留无图例版本；附录"更早一版的更正"用次要样式块展示。
- "机会规模与试点计划"一章不再强制另起一页，消除了 R15 卡片结尾造成的孤页。PDF 最终 87 页。
- KPI 3 改为 "6 / 12 可能投网页转化的头部广告主见到像素"（抓到 3 + 第三方扫描 3；5 没有、1 未知），build.py 新增分组一致性断言。

### 第 4 项（可行性）落点
- FEASIBILITY 三项请求各含：怎么做（3 步）、4 条可能的反对意见与回应、停止或调整条件。
- 关键回应：无效值不需要还原哈希（常量哈希查表 + 同一哈希出现在大量 cookie 上）；评分先作诊断项上线一个季度再计入；开放数据走广告主访问令牌授权（mParticle 读 Meta 就是这种方式）；模板改动两个 GTM 模板在 TikTok 自己的仓库，其余三家的 Meta 模板已有同样设置项。
- 停止条件：离线统计无效值花费占比 <1% 则 R1 降级；经模板接入的花费占比低则第 2 项改为文档和诊断提示；第 0 到 2 周数据显示服务端事件已带齐标识和去重 id 则多数建议不成立，应停止并说明。

### 第 5b 项（复核脚本）结果
- `data/verify_claims.py` 重算 18 组数字全部复现（E01-E18），输出 `data/evidence_index.json`。
- 复核发现的更正如第 5 轮更正列表：Gymshark 14→22（事件端点 10）、Sephora 空值哈希出处、Crocs Meta 0/14→0/13 事件、SDK 加载时间补全（7 次，13.2-54.1 秒，中位 42.3）。

### 美国 IP 测试脚本（第 6 到 8 项，未运行）
- `toolkit/r3.sh`（start/accept/reject/choices/note/sum3）、`toolkit/README-r3.md`、`toolkit/verify_r3.py`、`toolkit/gpc.js`。
- 机制验证（本机中性页面）：`open about:blank` 时传 --user-agent 和 --init-script 才生效；`set viewport 390 844 3`；`set headers '{"Sec-GPC":"1"}'` 后服务端可见 sec-gpc 请求头；gpc.js 让 navigator.globalPrivacyControl 为 true。`set device` 不采用（会重启浏览器丢抓包且 UA 不变）。
- 改动：`capture.sh` 支持 OUTROOT；`r2.sh` 的 tt/ev/ttp 支持 OUTROOT 和 STEP_PREFIX；`snapshot.js` 增加 ua 和 vw 字段。
- verify_r3.py 在既有 r2 抓包上验证：Crocs 落地步识别出 4/4 个事件带测试点击 id（callback 带时间戳后缀，用前缀匹配），SDK 加载由 HAR 里 events.js/static main 的 200 判定（不依赖 performance 条目）。
- 结果输出到 `toolkit/out-r3/`，不动之前的抓包。

### 交付物状态
- PDF：87 页（上版 73 页），新增章节：按投放目标重新分组（第 4 章）、模板审计（对标章内）、证据分级（建议章内）、可行性（试点章内）、美国 IP 测试计划（局限章内）、数字复核索引与更早更正（附录）。
- 仪表盘：10 个页签不变；概览更正提示改为 6 处；供应商页加分组卡片（汇总表 + 逐个依据，旧版按标签分组图折叠保留）；对标页加模板审计；建议页加证据分级；规模页加可行性；方法页加测试计划与复核索引。
- 演示文稿：12 页，更正页 6 条，第 4 页右栏改为按目标分组（6/12、5、1、10），第 7 页 22 个载荷，第 8 页加模板行，第 9 页第二项请求改写，第 10 页加证据分级警告，第 12 页试点主指标与复测脚本状态。排版检查通过（FIT OK），8 张改动页缩略图目检通过；未在真实 PowerPoint 打开。
