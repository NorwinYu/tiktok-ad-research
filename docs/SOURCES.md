# 数据来源与公开资料

> 本文件由 `report/build.py` 根据 `report/content/` 生成。要修改请改内容文件后重新生成。中英双语版本见 PDF 报告。


对应 PDF 报告附录 F 和附录 G。

## 1. 数据来源

| 来源 | 用于 | 取得方式与时间 | 性质与局限 |
| --- | --- | --- | --- |
| 本研究的抓包（美国 IP、本地） | 供应商分布、信号质量、条件测试的全部观察结果 | 自行采集，2026-12-22 至 12-23 | 一手观察。样本小，单一加州数据中心 IP，只看浏览器端。 |
| 标签管理容器文件 | 规则数、事件映射、同意条件 | 2026-12-22 从站点公开加载的地址下载 | 一手配置证据。容器里有规则不等于规则被触发。 |
| AdCurrent 前 25 大 TikTok 广告主 | 选站，头部广告主名单 | 公开网页，2026 年 9 至 11 月的估算 | 第三方模型估算。TikTok 没有官方排名。 |
| urlscan.io 公开扫描 | 被拦截站点的补充；首页以外页面上的像素 | Search API，2026-12-22 和 12-23，回看 30 天和 365 天 | 便利样本。只知道某次扫描是否请求过 TikTok，读不到事件明细。4 个品牌没有数据。 |
| Semrush 免费概览页 | 访问量、移动端占比、美国占比 | 2026-12-22 抓取，数据月份为 2026 年 11 月 | 第三方模型估算。 |
| Similarweb | 6 个流量来源数字 | 2026-12-22 尝试，11 个站点返回 403 | 没有取得完整数据，只引用了搜索结果摘要里的数字。 |
| HTTP Archive（经 Suff Digital 和 Web Almanac 2025）、W3Techs | 大样本的像素覆盖率 | 公开网页 | 抓取的是首页，各家口径不同。 |
| MediaRadar（经 Adweek）、eMarketer、Sensor Tower | 花费背景 | 公开报道 | 第三方估算。 |
| TikTok、Meta、Google 的官方文档和帮助中心 | 机制解释、产品对标、平台公布的效果数字 | 公开网页，截至 2026-12-23 | 平台公布的效果数字是观察性的平均值，方法没有公开。 |
| 合作伙伴模板的源码和文档（GTM、Tealium、Segment、mParticle、Shopify） | 模板审计 | GitHub 和官方文档，截至 2026-12-23 | 只读了源码和文档，没有在平台界面里配置。 |
| 法规原文、执法公告、律所简报、媒体报道 | 合规环境 | 公开网页 | 部分是二手报道，没有逐一核对原始文书。不是法律意见。 |
| 行业研究（Didomi、GWI、Blockthrough、WebKit、arXiv 论文、Jscrambler、Disconnect） | 同意率、广告拦截、浏览器限制、转化建模的基准 | 公开网页 | 口径各不相同，只作基准。 |

## 2. 项目内的材料

- 研究笔记：docs/notes/01-tag-deep-dive.md（逐站点的证据摘录），docs/notes/02-public-research.md（公开资料摘录和链接），其余见 docs/notes/README.md
- 原始抓包：data/raw/captures/（us-funnel、us-conditions、local-calls）
- 容器文件：data/raw/tag-containers/
- 汇总数据和数字复核结果：data/derived/
- 方法、数据字典、来源清单和修订记录：docs/METHOD.md、docs/DATA.md、docs/SOURCES.md、docs/CHANGELOG.md

## 3. 公开资料索引（7 类，92 条）

### TikTok 官方文档与公告（26 条）

- [Pixel + Events API benefit (19% events, 15% CPA)](https://ads.tiktok.com/business/en-US/blog/data-connections-performance-marketing)
- [Shopify integration and Events API (2023-08-17)](https://ads.tiktok.com/business/en-US/blog/shopify-ecommerce-integration-pixel-events-api)
- [Event deduplication](https://ads.tiktok.com/resources/help/article/event-deduplication?lang=en)
- [Standard events and parameters](https://ads.tiktok.com/resources/help/article/standard-events-parameters?lang=en)
- [Updated standard events (Lead, Purchase)](https://ads.tiktok.com/resources/help/article/how-to-adopt-tiktoks-updated-standard-events)
- [Advanced Matching for web](https://ads.tiktok.com/help/article/advanced-matching-web)
- [Learning phase](https://ads.tiktok.com/help/article/learning-phase)
- [Attribution window](https://ads.tiktok.com/resources/help/article/about-the-attribution-window-on-tiktok-ads-manager)
- [VBO for web specifications](https://ads.tiktok.com/help/article/specifications-for-value-based-optimization-for-web)
- [Bidding methods (oCPM)](https://ads.tiktok.com/help/article/bidding-methods?lang=en)
- [Limited Data Use for Events API and Pixel](https://business-api.tiktok.com/portal/docs/events-api-v1-limited-data-use/v1.3)
- [mParticle Events API guide](https://ads.tiktok.com/help/article/tiktok-mparticle-eapi-implementation-guide?lang=en)
- [Blotout (EdgeTag) Events API guide](https://ads.tiktok.com/resources/help/article/tiktok-blotout-eapi-implementation-guide?lang=en)
- [SAN integration for apps](https://ads.tiktok.com/help/article/integrate-to-san-for-new-apps)
- [Amazon native checkout in TikTok](https://ads.tiktok.com/business/en-US/blog/amazon-ads-native-checkout)
- [USDS joint venture announcement](https://newsroom.tiktok.com/announcement-from-the-new-tiktok-usds-joint-venture-llc?lang=en)
- [TikTok help: About Engaged Session](https://ads.tiktok.com/help/article/about-engaged-session)
- [TikTok help: How to set up Engaged Session](https://ads.tiktok.com/help/article/how-to-set-up-engaged-session)
- [TikTok help: Events Manager, monitor and diagnose](https://ads.tiktok.com/help/article/tiktok-events-manager-monitor-and-diagnose)
- [TikTok help: About Events API Gateway](https://ads.tiktok.com/help/article/about-events-api-gateway)
- [TikTok: Pixel cookie consent mode](https://business-api.tiktok.com/portal/docs/pixel-cookie-consent-mode/v1.3)
- [TikTok GTM web template (source)](https://github.com/tiktok/gtm-template-pixel)
- [TikTok GTM Events API server template (source)](https://github.com/tiktok/gtm-template-eapi)
- [TikTok help: Data sharing on the TikTok app on Shopify](https://ads.tiktok.com/help/article/data-sharing-tiktok-app-shopify)
- [TikTok for Business blog: adapting to an evolving ads ecosystem (Advanced Matching, Events API figures)](https://ads.tiktok.com/business/en-US/blog/evolving-ads-ecosystem-privacy-enhancing-technologies)
- [TikTok Events API: Limited Data Use](https://business-api.tiktok.com/portal/docs/events-api-v2-limited-data-use/v1.3)

### TikTok 官方案例（10 条）

- [Ulta Beauty retail media case](https://ads.tiktok.com/business/en-US/inspiration/ulta-beauty-retail-media-network)
- [TikTok case: Walmart Branded Mission](https://ads.tiktok.com/business/en-US/inspiration/walmart-tiktok-branded-mission)
- [TikTok case: Vinted](https://ads.tiktok.com/business/en-GB/inspiration/vinted-creators-case-study)
- [TikTok case: Disney+ France](https://ads.tiktok.com/business/en/inspiration/disney-france)
- [TikTok case: Ulta Beauty](https://ads.tiktok.com/business/en-US/inspiration/ulta-beauty-tiktok-beauty-month)
- [TikTok case: Supercell](https://ads.tiktok.com/business/en-US/inspiration/supercell-clash-royale-tiktok-one)
- [TikTok case: Samsung](https://ads.tiktok.com/business/en/inspiration/samsung-tiktok-case-study)
- [TikTok case: McDonald's](https://ads.tiktok.com/business/en/inspiration/mcdonalds-genz)
- [TikTok case: DoorDash conversion lift](https://ads.tiktok.com/business/en-US/inspiration/doordash-conversion-lift-case-study)
- [TikTok Creative Center: Top Ads](https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en)

### Meta 与 Google 官方（11 条）

- [Meta: Conversions API benefit (13% CPA)](https://business.meta.com/news/smb-better-ad-performance-with-conversions-api/)
- [Meta: Dataset Quality API](https://developers.facebook.com/docs/marketing-api/conversions-api/dataset-quality-api)
- [Meta: Signals Gateway](https://developers.facebook.com/docs/marketing-api/gateway-products/signals-gateway)
- [Meta: Conversions API Gateway](https://developers.facebook.com/docs/marketing-api/gateway-products/conversions-api-gateway)
- [Google: tag gateway for advertisers](https://developers.google.com/tag-platform/tag-manager/gateway)
- [Google Ads help: tag gateway](https://support.google.com/google-ads/answer/16214371)
- [Google Ads help: Tag Diagnostics](https://support.google.com/google-ads/answer/14681508)
- [Meta Pixel GTM web template (source)](https://github.com/facebookarchive/GoogleTagManager-WebTemplate-For-FacebookPixel)
- [Meta Conversions API GTM server tag (source)](https://github.com/facebookincubator/ConversionsAPI-Tag-for-GoogleTagManager)
- [Google: enhanced conversions overview](https://services.google.com/fh/files/misc/enhanced_conversions_overview.pdf)
- [Google: conversion modelling through consent mode](https://blog.google/products/marketingplatform/360/conversion-modeling-through-consent-mode-google-ads/)

### 合作伙伴与标签管理平台（10 条）

- [mParticle TikTok event integration (custom flags, event_id)](https://docs.mparticle.com/integrations/tiktok/event/)
- [Tealium TikTok Events connector (dedup naming)](https://docs.tealium.com/server-side-connectors/tiktok-events-connector/)
- [Tealium: TikTok Pixel tag](https://docs.tealium.com/client-side-tags/tiktok-pixel-tag/)
- [Tealium: Facebook Pixel tag](https://docs.tealium.com/client-side-tags/facebook-pixel-tag/)
- [Tealium: Facebook Conversions connector](https://docs.tealium.com/server-side-connectors/facebook-conversions-connector/)
- [Segment: TikTok Conversions destination](https://segment.com/docs/connections/destinations/catalog/tiktok-conversions/)
- [Segment: Facebook Conversions API (Actions)](https://segment.com/docs/connections/destinations/catalog/actions-facebook-conversions-api/)
- [mParticle: Facebook event integration](https://docs.mparticle.com/integrations/facebook/event/)
- [mParticle: Event Match Quality dashboard](https://docs.mparticle.com/guides/data-platform/event-match-quality/)
- [Shopify help: Meta customer data sharing](https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-data-sharing)

### 法规与执法（15 条）

- [DOJ Data Security Program, 28 CFR Part 202](https://www.ecfr.gov/current/title-28/chapter-I/part-202)
- [California AG: Sephora settlement (2022)](https://oag.ca.gov/news/press-releases/attorney-general-bonta-announces-settlement-sephora-part-ongoing-enforcement)
- [Morgan Lewis: Filson, FedEx, Hertz orders; server-side in scope (Dec 2026)](https://www.morganlewis.com/pubs/2026/12/california-privacy-enforcement-and-litigation-risks-expand-beyond-traditional-cookies)
- [Morgan Lewis: SB 690 (Oct 2026)](https://www.morganlewis.com/pubs/2026/10/california-eliminates-private-right-of-action-under-cipas-pen-register-and-trap-and-trace-provision)
- [K&L Gates: SB 690](https://www.klgates.com/thought-leadership/California-Narrows-CIPA-Litigation-SB-690-Ends-Pen-Register-and-Trap-and-Trace-Claims-10-8-2026)
- [TikTok pixel CIPA rulings tracker](https://consentpixel.com/blogs/tiktok-pixel-lawsuit/)
- [Reuters: pixel tracking litigation (Apr 2026)](https://www.reuters.com/legal/legalindustry/your-website-is-satisfying-target-what-you-need-know-about-pixel-tracking--pracin-2026-04-13/)
- [FTC: GoodRx order](https://www.ftc.gov/news-events/news/press-releases/2023/02/ftc-enforcement-action-bar-goodrx-sharing-consumers-sensitive-health-info-advertising)
- [Holland & Knight: pixels and health data (Aug 2026)](https://www.hklaw.com/en/insights/publications/2026/08/the-pixel-problem-advertising-triggers-health-data-obligations)
- [Orrick: first My Health My Data Act suit](https://www.orrick.com/en/Insights/2025/02/First-Lawsuit-Filed-Under-Washingtons-My-Health-My-Data-Act)
- [SelectQuote settlement](https://www.claimdepot.com/settlements/select-quote-data-settlement)
- [Krieg DeVault: pixel suits against financial institutions](https://www.kriegdevault.com/insights/latest-developments-in-meta-pixel-class-action-litigation-impacting-financial-institutions)
- [Federal Register: amended COPPA Rule](https://www.federalregister.gov/documents/2025/04/22/2025-05904/childrens-online-privacy-protection-rule)
- [FCC location-data fines (2024)](https://www.privacyworld.blog/2024/05/fcc-fines-national-mobile-providers-for-sharing-customer-location-information-what-are-the-lessons-and-what-to-expect-in-this-new-era-of-fcc-mobile-data-privacy-oversight/)
- [FAR 52.204-27](https://www.acquisition.gov/far/52.204-27)

### 市场数据与大样本研究（15 条）

- [Jscrambler: TikTok and Meta pixels study (Mar 2026)](https://jscrambler.com/blog/beyond-analytics-tiktok-meta-ad-pixels/)
- [eMarketer: TikTok US ad revenue 2026](https://www.emarketer.com/chart/c/355694/tiktok-will-generate-over-17-billion-us-ad-revenue-2026-355694)
- [Adweek / MediaRadar: top TikTok advertisers 2024](https://www.adweek.com/media/brands-advertising-tiktok/)
- [AdCurrent: top TikTok advertisers](https://adcurrent.ai/spend/top-tiktok-advertisers)
- [Web Almanac 2025: privacy chapter](https://almanac.httparchive.org/en/2025/privacy)
- [Didomi consent benchmark (via privacyterms.io)](https://privacyterms.io/cookie-acceptance-by-country-2026)
- [Ad-blocker usage (GWI, Blockthrough via privacyterms.io)](https://privacyterms.io/how-many-people-use-ad-blockers)
- [arXiv 2505.14959: conversion modeling in data clean rooms](https://arxiv.org/abs/2505.14959)
- [arXiv 2002.02068: delayed feedback in conversion prediction](https://arxiv.org/abs/2002.02068)
- [Triple Whale: Event Match Quality explained](https://www.triplewhale.com/blog/event-match-quality)
- [Disconnect: TikTok pixel tracking and health data](https://disconnect.me/research/tiktok-pixel-tracking-health-data)
- [Suff Digital: TikTok Pixel adoption growth (HTTP Archive)](https://www.suffdigital.com/resources/data-studies/tiktok-pixel-adoption-growth)
- [W3Techs: Meta Pixel vs TikTok Pixel](https://w3techs.com/technologies/comparison/ta-facebookpixel,ta-tiktokpixel)
- [Web Almanac 2025: Third Parties](https://almanac.httparchive.org/en/2025/third-parties)
- [urlscan.io search API](https://urlscan.io/docs/api/)

### 浏览器、隐私标准与媒体报道（5 条）

- [WebKit tracking prevention (cookie limits)](https://webkit.org/tracking-prevention/)
- [WebKit GPC API](https://webkit.org/blog/18646/global-privacy-control-gpc-webkit-api/)
- [TechRepublic: Safari 27.3 adds GPC](https://www.techrepublic.com/article/news-safari-global-privacy-control/)
- [Global Privacy Control overview](https://en.wikipedia.org/wiki/Global_Privacy_Control)
- [BBC Future (Feb 2026): TikTok is tracking you even if you don't use the app](https://www.bbc.com/future/article/20260210-tiktok-is-tracking-you-even-if-you-dont-use-the-app-heres-how-to-stop-it)
