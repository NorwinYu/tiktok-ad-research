# 美国代理执行结果（v2 · 2026-12-22 21:05 CST）

> 执行：2026-12-22 19:37–21:05 CST（约 1.5 小时，75 个机会点：Sephora s2 被 Akamai 拦、Crocs 加购被站点拒绝、FN 尺码未选出）
> 出口：`144.168.61.6`（185.220.x / AS25820 IT7 Networks, Los Angeles, **机房 IP 非住宅**）
> 证据文件：`toolkit/out/`（HAR / events.txt / events.json / state.json / png）；产物：`proxy-run/{vendor_matrix,funnel_matrix,traffic}.json`

## 1. 摘要（可直接拿去写分析的发现）

### A. 技术事实（observed）
1. **TikTok payload 结构已实测**：`POST https://analytics.tiktok.com/api/v2/pixel`，JSON body：`event`、`event_id`、`message_id`、`context.ad.callback`（ttclid）、`context.user`、`context.pixel.code`、`context.page`、`properties`。`/api/v2/pixel/act`（含 `_inspection`、`signal_diagnostic_labels`）为 SDK 辅助上报。`parse_har.py` 现有路径/解析正确，**无需改代码**；但 **SDK 在本机房 IP 下加载 25–45s**（9s/25s capture 会漏，45s 才能稳定抓到）。另发现 `analytics-ipv6.tiktokw.us`（IPv6 enrichment）请求。
2. **TikTok SDK 自动事件**（event_id 为空）：`LandingPageView`、`Metadata`、`EngagedSession`（触发有 `second_jump` / `duration_10s`）、`Download`。广告主显式事件（`Pageview`/`Search`/`ViewContent`）带 `event_id`（Crocs 32 位 md5；Sephora `Pageview` 为 `pageview<random><ts>`；FN base64(event)+uuid）。**“所有事件都有 event_id”不成立**。
3. **匿名高级匹配缺失**：Sephora / Crocs 的 `context.user` 只有 `anonymous_id`（如 `01MAES…_.tt.1.<ts>`），无 `external_id / email / phone`。Sephora 假设 SEP-1（external_id = sha256("")）**refuted**；Crocs CRO-1 confirmed。
4. **ttclid 传递问题（P1）**：Crocs s0 带 `?ttclid=…` 时 4/4 事件 `context.ad.callback` = `E.C.P.TESTCLICKID123.<ts>`；站内导航到 s2/s3/s4（URL 不再带 ttclid，`ttclid`/`_ttp` cookie 仍在）后**所有 TikTok 事件无 callback（click_id=no）**。Fashion Nova PDP 的 pixel `ViewContent` 仍带 `context.ad.callback`（ttclid 保留）；**Sephora 的行为未测**。→ 需核对是否仅 Crocs 的实现问题，还是 TikTok SDK/cookie 作用域问题。
5. **Fashion Nova 双路径去重（正面案例）**：服务端第一方 tag `POST ldpsh.fashionnova.com/tag?name=PageView|ViewContent` + 浏览器 pixel 同时上报，**两边 `event_id` 完全相同**（如 `ViewContent` 均为 `Vmlld0NvbnRlbnQ=-6a3a000e-…-3664.7000`）；server tag body 含 `eventName`、`eventId`、`providerData:{tiktok:{},snapchat:{},googleAdsClicks:{},facebook:{}}`。→ 同一个事件被浏览器+服务端各报一次，靠 event_id 去重；若某侧丢 event_id 就会双计。
6. **Consent gating（Gymshark）实证**：同意前只有 Meta/Google Ads/GTM；**同意后新增 TikTok + Pinterest + Reddit + Microsoft + TTD + Amazon Ads**（26s 重扫）。其余 Nike/Crocs/FashionNova/HelloFresh/StateFarm 在同意前已加载 TikTok。
7. **Search 事件质量**：Crocs `Search` 带 25 项 `contents` 与 `query:"black"`、`currency:"USD"`，但 **`value: null`**（应有商品金额？）；`ViewContent` 完整：`content_id=10001001`（商品 10001 + 颜色 001）、`content_type=product`、`price/value=49.99`、`currency=USD`、`content_category=clogs`。
8. **Sephora 首页 Pageview**：`value:"0.00"`、`content_type:"product"`（假设 SEP-2 首页部分 confirmed）。

### B. 站点拦截（诚实记录）
- **Sephora**：直连 `/shop/skincare` → `Access Denied`（Akamai）；首页 headed 可访问（45s 可见 TikTok）。→ 仅完成 s0/首页；品类→结账未测。
- **Crocs**：s4 已到商品页；点 Add to Cart（已选 Women 8）→ 站点红字 **“We couldn't add this item to your cart. Please try again in a moment.”**，`POST /api/v1/baskets` 返回 200 但购物车 0 Items；无 `AddToCart` 事件 → **s5 后不可达**（疑似机房 IP 反欺诈）。
- **Fashion Nova**：首页/PDP 可访问；**尺寸选项未出现在可点按钮中**（“Find Your Size”），未选尺码就 Add to Bag → 购物车空；s5/s7 未完成。

## 2. 方法说明

- 出口 IP：`144.168.61.6`（Los Angeles, California, US；**IT7 Networks AS25820 机房**）；`preflight.sh`：**PREFLIGHT OK**（US exit；events.js HTTP 200 18826 bytes）。
- 工具：`agent-browser` 0.37.1（`~/.factory/bin`，不在默认 PATH，需 export）；Playwright（headed Chrome）用于交互步骤与事件日志；Semrush 免费 overview（Playwright）。
- TikTok SDK 加载耗时：**本环境下 25–45s**（Sephora：9s 无、25s 无、45s 有 4 事件；FN：首页 server tag 先到、PDP 14s 内出现 pixel 事件）。
- Consent：Gymshark/Ulta/B1 等共享通用 “Accept/Close” 选择器；部分站点未命中（Sephora/Crocs 需站点自有 CMP；Crocs 点击 “Close cookie banner” 可关；Gymshark 有 Accept 命中）。
- 未修改 `parse_har.py`（已验证其 TikTok 解析可用；需足够等待）。`parse_har.py` 的 `--raw-tiktok` 输出已用于逐条核对。
- 未做：任何下单/支付、注册账号、订阅；测试身份仅限手册给定 `tt.research.qa@example.com` / `202-555-0143`（实际漏斗因拦截未到填表步）。

## 3. 漏斗验证

### 3.1 Sephora（`https://www.sephora.com/`，TikTok Pixel `C4E2IGE9UAPKMTRVH0H0`，Adobe Launch）

| 步骤 | TikTok 事件（observed） |
|---|---|
| s0-landing-noconsent（9s） | —（SDK 未就绪） |
| s1-landing-consent（25s） | —（events.js 200 但 main.js status 0，未就绪） |
| **s1b-landing-consent（45s）** | **LandingPageView、Pageview、Metadata、EngagedSession** |
| s2-category 起 | **blocked**（`/shop/skincare` 403 Access Denied） |

**TikTok 事件明细（s1b）**

| 事件 | event_id | user | ttclid | properties |
|---|---|---|---|---|
| LandingPageView | 空 | anonymous_id | 有 | — |
| Pageview | `pageview4s707bo596t179793989771352940` | anonymous_id | 有 | `{"value":"0.00","content_type":"product"}` |
| Metadata | 空 | anonymous_id | 有 | — |
| EngagedSession | 空 | anonymous_id | 有 | — |

**假设验证**：SEP-1 **refuted**（无 external_id，仅 anonymous_id）；SEP-2 **confirmed（首页）**；SEP-7 **partial**（ttclid/_ttp cookie 存在，httpOnly/有效期未查）；SEP-8 **refuted（“所有事件”）**；SEP-3/4/5/6/9 **not tested**（被拦）。

### 3.2 Crocs（`https://www.crocs.com/`，TikTok Pixel `C0UJFC6F998V43B9CQH0`，Tealium iQ，`ttq._partner="Tealium"`）

| 步骤 | TikTok 事件（observed） | 备注 |
|---|---|---|
| s0-landing-noconsent | LandingPageView、Pageview(md5)、Metadata、EngagedSession | 4/4 带 callback（ttclid=TESTCLICKID123） |
| s2-category `/c/women/footwear` | LandingPageView、Pageview、Metadata | **无 ttclid callback** |
| s3-search `/search?q=black` | LandingPageView、**Search**、Pageview、Metadata、EngagedSession | **无 callback；Search `value:null`** |
| s4-pdp `/p/classic-clog/10001.html?cid=001` | LandingPageView、**ViewContent**、Pageview、Metadata | **无 callback**；ViewContent `content_id=10001001`、`price/value=49.99` |
| s5-add-to-cart | **未触发**（点击后站点报错，购物车 0 Items） | 站点错误见摘要 B |
| s6-cart（空车） | Pageview、Metadata | Download 在点击加购/购物车阶段出现 |

**假设验证**：CRO-1 **confirmed**；CRO-2 **partial**（advertiser 事件有 md5 event_id；SDK 自动事件为空）；CRO-3 **confirmed**；CRO-4 **partial**（ViewContent content_id=10001001=商品10001+颜色001；AddToCart 未测）；CRO-5 **confirmed**（Download 在加购尝试后出现）；CRO-6/7/8 **not tested**；CRO-9 **partial**（tealm-c.crocs.com utag*.js 可见；未观察到 Tealium Collect POST 带 tiktok_event_id_*）。

### 3.3 Fashion Nova（`https://www.fashionnova.com/`，Pixel `CNAIAVBC77U398K7PQ10`，Blotout EdgeTag 第一方服务端 tag + 浏览器 pixel）

| 步骤 | 服务端 `ldpsh…/tag`（observed） | 浏览器 pixel（observed） |
|---|---|---|
| s0-landing（Playwright、26s） | **PageView**（含 eventId、providerData.tiktok） | 本次未捕到 pixel POST（SDK 加载慢，可能延后） |
| s4-pdp `erin-contrast-ruched-maxi-dress` | **ViewContent、PageView** | LandingPageView、ViewContent、Pageview（**event_id 与服务端相同**） |
| s5-add-to-bag | 无（未选尺码；bag 空） | 无 AddToCart |
| s6-cart | **PageView** | Pageview |
| s7-checkout | 未达（bag 空） | 未达 |

**假设验证**：FAN-1 **confirmed**（顶层 `event_id` 有值，且与 server `eventId` 相同）；FAN-2 **confirmed**（server tag body 含 eventName、eventId、providerData.tiktok）；FAN-3/4/5 **not tested**。
（Note：Fashion Nova 在 Playwright 14s 等待下 PDP pixel 已发；agent-browser 26s capture 的 HAR 只看到 server tag，说明 SDK 有时异步延迟到 >26s。）

## 4. 厂商分布（美国 IP，26s 重扫 23 站 + 5 站旧 12s）

### 检出 TikTok（同意后）

| 站点 | HTTP | 同意前 | 同意后 | Pixel ID |
|---|---|---|---|---|
| nike.com | 200 | **tiktok**, meta, google_ads, pinterest, snapchat, reddit, microsoft, ttd, amazon_ads, gtm | 同左 | `CCUOCJ3C77UDPV42FEH0` |
| crocs.com | 200 | tiktok, meta, pinterest, snapchat, reddit, microsoft, linkedin, ttd, amazon_ads, gtm, tealium | 同左 | `C0UJFC6F998V43B9CQH0` |
| fashionnova.com | 200 | tiktok, meta, google_ads, snapchat, gtm | 同左 | `CNAIAVBC77U398K7PQ10` |
| hellofresh.com | 200 | tiktok, meta, snapchat, microsoft, criteo, ttd, amazon_ads, gtm | 同左 | `C5DGLHNGE0M3SF4IE89G` |
| statefarm.com | 200 | tiktok, meta, google_ads, google_cm, pinterest, snapchat, reddit, ttd, amazon_ads, gtm | 同左 | `D71VDJJC77U0RAFV66Q0` |
| **gymshark.com** | 200 | meta, google_ads, gtm | **+ tiktok, pinterest, reddit, microsoft, ttd, amazon_ads** | （从 HAR 提取，未单独记录 sdkid） |

### 未检出 TikTok（26s）

| 站点 | 同意前 | 同意后 |
|---|---|---|
| ulta.com | tealium | google_ads, gtm, tealium |
| walmart.com | criteo | criteo |
| target.com | google_ads, gtm, adobe_launch | 同左 |
| apple.com | — | — |
| att.com | meta, google_ads, google_cm, pinterest, snapchat, reddit, microsoft, ttd, amazon_ads, gtm, adobe_launch | 同左 |
| verizon.com | meta, google_ads, pinterest, snapchat, reddit, x, ttd, amazon_ads, gtm, adobe_launch | 同左 |
| capitalone.com | gtm, tealium | 同左 |
| libertymutual.com | meta, google_ads, snapchat, ttd, amazon_ads, gtm, tealium | 同左 |
| dollartree.com | tealium | 同左 |
| samsung.com | adobe_launch | google_ads, x, criteo, ttd, gtm, adobe_launch, tealium |
| uber.com | tealium | meta, google_ads, microsoft, ttd, gtm, tealium |
| temu.com / vinted.com | — | — |
| sephora.com | —（26s 未加载；**45s headed 已见 TikTok**） | — |

### 被拦 / 未测 / 旧数据

- **wayfair.com 429**；**lego.com 403**；**doordash.com 403**；amazon(202)/heb/shein/us.shein/allstate 为旧 12s 数据或失败。
- **Ulta** 26s 同意后无 TikTok，但上游 urlscan 6/8 有 → 可能加载更慢（未复测 45s）。
- 完整数据：`proxy-run/vendor_matrix.json`（含每站 `scan` 字段：`26s` / `stale-12s`）。

## 5. 新站 TikTok 配置与流量

### 5.1 配置摘要（来自实测）

| 站点 | 实现 | 事件（observed） | 备注 |
|---|---|---|---|
| Nike | TikTok Pixel SDK | （未做逐事件明细） | 同意前加载，像素全栈最全（10+ 厂商） |
| Fashion Nova | Blotout EdgeTag 服务端 + 浏览器 pixel | 服务端 PageView/ViewContent；浏览器 LandingPageView/ViewContent/Pageview | 双路径同 event_id，去重可验证 |
| HelloFresh / StateFarm | SDK（26s 检出） | 未逐事件 | 同意前加载 |
| Gymshark | SDK（同意后出现） | 未完成漏斗 | 同意策略影响最大 |
| Ulta / Walmart / Target / Apple / ATT / Verizon / CapitalOne / LibertyMutual / DollarTree / Samsung / Uber | 无 TikTok 检出（26s） | — | Ulta 需 45s 复测；Sephora 45s 有；samsung 只有 Adobe Launch/Tealium/Google/X/Criteo/TTD 等 |

### 5.2 流量构成（Semrush 免费 overview，2026-11 估算）

> 来源：`https://www.semrush.com/website/<domain>/overview/`（Playwright，2026-12-22 抓取）
> 口径：visits = 2026-11 估算；mobile share = 2026-11-01；top_sources = **trafficJourney 的 inbound hosts（2026-11-15）**，是“列出的入站来源占比”，不等于全渠道构成；**免费页未给出 organic/paid/social/email 的完整渠道拆分**。
> 数据文件：`proxy-run/traffic.json`（每项带 source_url 与 `as_of`）。

| 站点 | 月访问量（估） | 移动占比 | 同意前 TikTok | 入站来源 Top（share） | Top 国家 |
|---|---|---|---|---|---|
| sephora.com | 100,098,719 | 44.1% | **有（45s）** | Direct 65.4%、Google organic 4.0%、amazon 1.3%、macys 0.6% | US 85.3%、CA 9.8% |
| crocs.com | 18,250,463 | 80.7% | 有 | Direct 48.3%、Google organic 6.6%、mail.google 0.7%、capitaloneshopping 0.5% | US 95.7% |
| gymshark.com | 23,054,818 | 64.7% | **无（同意后才有）** | Direct 37.5%、Google organic 20.1%、mail.google 0.9%、bing 0.5% | US 38.3%、GB 14.4%、FR 9.4% |
| fashionnova.com | 21,097,652 | 80.1% | 有 | Direct 46.7%、Google organic 9.5%、mail.google 1.4%、bing 0.6% | US 81.5%、CA 4.6%、GB 2.5% |
| nike.com | 157,825,721 | 59.3% | 有 | Direct 52.2%、Google organic 8.5%、l.facebook 0.4%、sng.link 0.3% | US 38.5%、GB 5.7%、FR 5.0% |
| ulta.com | 79,273,357 | 40.9% | 无（26s） | Direct 64.3%、Google organic 2.2%、amazon 1.5%、sephora 0.9% | US 98.4% |
| walmart.com | 406,265,227 | 60.7% | 无（26s） | Direct 53.0%、Google organic 10.2%、amazon 1.8%、mail.google 0.8% | US 90.8% |
| target.com | 194,445,620 | 52.4% | 无（26s） | Direct 58.9%、Google organic 8.2%、amazon 2.3%、walmart 0.8% | US 94.6% |
| samsung.com | 400,312,031 | 80.7% | 无（26s） | Direct 45.7%、Google organic 14.4%、bing 0.5%、mail.google 0.4% | US 20.8%（全球） |
| hellofresh.com | 10,144,656 | 88.9% | 有 | Direct 48.5%、Google organic 7.5%、mail.google 1.4%、linkedin 1.2% | US 95.0% |
| statefarm.com | 17,575,038 | 77.6% | 有 | Direct 51.0%、Google organic 13.7%、mail.google 3.6%、mail.yahoo 0.8% | US 98.6% |

（其他 10 站数据见 `traffic.json`：amd、apple、att、capitalone、dollartree、heb、lego、libertymutual、uber、verizon。）

## 6. 未完成事项 / 下一步

1. **Crocs s5–s9**：本轮被站点在“加购”环节拒绝（`We couldn't add this item to your cart`）——likely 机房 IP 反欺诈。若要完成，需要**住宅 IP** 或换时段/会话重试；s2–s4 已有事件；`AddToCart` 假设 CRO-4/6/8 未验证（仅 Download/CRO-5 确认）。
2. **Sephora s2–s9**：Akamai 拦 `/shop/skincare`（403）；可尝试落地页内导航点击进入品类（本轮未成功）、或换住宅 IP。Sephora 的 s3–s9 未测。
3. **Fashion Nova s5–s9**：尺码选项未通过自动化点选（“Find Your Size”），购物车空；需人工/截图辅助选择尺码并加购，再验证 FAN-4（AddToCart 事件）。
4. **Gymshark / Samsung 漏斗**：未跑（Gymshark 同意后才有 TikTok；Samsung 浏览器端仅 Pageview、服务端 Tealium 事件未验证）。
5. **Nike / Ulta / Wayfair 配置拆解**：Nike 仅知道 Pixel ID 和“同意前全栈加载”；Ulta/Wayfair 被拦/慢加载未见 TikTok 标签；未做 10 维度拆解。
6. **流量渠道拆分**：Semrush 免费页仅给 visits/device/country/inbound hosts；**organic/paid/social/email 的完整 distribution 未取得**（可能要 Similarweb 或 Semrush 登录）。

## 7. 给上游分析的结论线索（素材）

- **P0（影响最大、证据最硬）**
  1. **Gymshark 的同意策略**：同类 DTC 站在 consent 后才加载 TikTok → 可归因流量少一大截（对比 Nike/Crocs/FashionNova 同意前加载）。
  2. **Crocs 的 ttclid 传递**：落地页有 callback，站内导航全部丢 → 归因断链（若是站点/SDK 实现问题，值得作为“最常见 P1 修复点”）。
  3. **无匿名高级匹配**：Sephora/Crocs 的匿名事件只有 `anonymous_id`，无 email/phone/外部 ID → 再营销与转化归因受损（可用 FN 的 event_id 去重做对照）。
  4. **事件命名/参数不一致**：Crocs `Search` 的 `value:null`；Sephora `Pageview` `value:"0.00"` + `content_type:"product"`（首页）；FN 使用 base64(event)+uuid 的 event_id（非 md5）。
- **P1**
  5. **SDK 自动事件污染评估**：LandingPageView/Metadata/EngagedSession/Download 的 event_id 为空 → 报表口径/去重需排除。
  6. **双路径（FN）**：server tag + pixel 同 event_id 去重是正确做法；若某侧丢 event_id 会双计；建议作为“正面案例/可复制方案”。
  7. **Sephora / Ulta / Walmart 等的缺失**：大流量站未检出 TikTok（Sephora 45s 才有 → 加载延迟本身也是 P1）。
- **P2**
  8. Consent 弹窗交互（部分站需特定按钮）；首屏加载时延（25–45s）。
