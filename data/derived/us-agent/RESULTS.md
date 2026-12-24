# 美国代理执行结果 v3（第 2 轮：补测与勘误）

> 执行：2026-12-22 23:09 – 2026-12-23 00:57 CST（约 1.5 小时）
> 出口：`144.168.61.6`，Los Angeles, California, US；AS25820 IT7 Networks Inc（**机房 IP，非住宅**）
> v2 存档：`proxy-run/v2/`；本轮证据：`toolkit/out/<site>/r2-*.{har,events.txt,events.json,state.json,png}`；上游本机调用层证据：`toolkit/out-local/`
> 本轮**没有修改 `parse_har.py`**；未做任何下单/支付/注册；未处理任何验证码。

## 0. 勘误（v2 → v3，对应清单第 1 节）

| # | v2 的说法 | v3 的写法（依据） |
|---|---|---|
| E1 | Crocs 站内跳转后 ttclid 丢失（列为 P0） | **撤回**。T1 连续会话三步 `_ttp` 同为 `01MAF4ZQ58DYH342BQ8C13B0EH_.tt`，`ttclid` cookie 三步都在，三步所有 TikTok 事件 `context.ad.callback` 都是 `E.C.P.TESTCLICKID123.1797952363686`（`out/crocs/r2-s0-landing|r2-s2-category|r2-s4-pdp.events.txt`）。v2 的 s0–s4 每一步都是新会话、URL 又不带 ttclid，本来就不会有 callback。 |
| E2 | SEP-1 refuted | 改为 **not tested (network) / observed-call (upstream)**：首页 60s payload 里 `context.user` 只有 `anonymous_id`（无 identify）；T3 站内点击到商品页后 SPA 未渲染（h1 仍 Skincare），reload 被 Access Denied → 网络层没拿到商品页 payload。引用上游本机 `toolkit/out-local/sephora/` 的 `ttq.identify({external_id:"e3b0c442…b855"})`。 |
| E3 | Download 是 SDK 自动事件、event_id 为空 | **改正**：三个 Download 都带 32 位 md5 `event_id`（如 `49d8f07f616c50912aa966a8061deaf9`），是 Crocs 在 Tealium 配的 `qualityTraffic→Download`，按停留时长/进入下一页面触发（T1 s2-category 60s 内就出现了），**与加购无关**。从 SDK 自动事件列表移除；CRO-5 保持 confirmed。 |
| E4 | SDK 加载 25–45s 是站点 P1 | 移出问题清单，写进方法说明：**机房代理→TikTok 链路慢的环境限制**（本轮 60s 等待下大部分站能加载）。 |
| E5 | Gymshark 同意后才加载 TikTok（P0） | 改为按 T2 实测结果记录：T2a 直接落地 PDP 两次（两个商品）**都没有任何 TikTok 请求**，`dataLayer` 里 `ee-productView` 在 `OneTrustLoaded/OptanonLoaded` 之前，`OptanonActiveGroups=",C0001,"`，`ttq` 不存在；同一步 Meta 有 ViewContent。T2d 首页对称 60s：同意前 0 事件、点 “Accept All Cookies” 后 60s 有 4 事件、groups 含 C0004、pixels `C8PM4U59481U83L7JFP0`。**是否“同意后才加载”见 §3.2；与上游本机 ttq.load 在点横幅前的现象不一致，不下定论。** |
| E6 | Sephora 的 s1/s1b 标为 consent 步骤 | 本轮改名 `r2-s0c-landing`（60s）等如实名字；没有匹配到 Sephora 的同意按钮，**不标 consent 步骤**。 |
| E7 | `vendor_matrix.json` 里被拦截的站点 `status: ok` | 按手册 8.2 取值改：wayfair 429 / lego 403 / doordash 403 / temu 安全验证 → `blocked`；补 `tiktok_pixel_ids`。 |
| E8 | 第 7 节的 P0/P1/P2 排序 | 已删。v3 只列事实，分级留给上游。 |

## 1. 摘要（只列事实，按 observed/config 标注）

1. **Crocs 的 ttclid 在连续会话里保持**（observed）：T1 三步同一 `_ttp`，`ttclid` cookie 三步都有，全部 TikTok 事件都带同一个 `context.ad.callback = E.C.P.TESTCLICKID123.1797952363686`。v2 的“站内跳转丢 ttclid”是每步新会话造成的假象。
2. **Gymshark 直接落地商品页时 TikTok 的 ViewContent 丢失**（observed，2 次不同商品复现）：60s 内没有任何 TikTok 请求；`dataLayer` 顺序 `ee-productView → OneTrustLoaded → OptanonLoaded`，`OptanonActiveGroups=",C0001,"`；同一步 Meta ViewContent 照常。**从站内点击到另一个商品**（同意后）时 TikTok ViewContent 正常发出（`event_id` 为空，`context.user` 有 anonymous_id、email 哈希、external_id）。
3. **Gymshark 匿名访客被传了 `email = sha256("no@email.com")`**（observed）：`56515b4823df94824d94de8d27c2696d00cc7931848c331687f6e4a56da8f54c` 在 T2b 的 HAR 出现 4 次；`external_id = GA1.1.2056998887.1797952770`（`_ga` 形态）。上游本机 T2c 的说法在网络层得到确认。
4. **Gymshark 加购/结账**（observed）：AddToCart `content_id=39795637977290`（variant）、`content_type=product`、`value/price="42.00"`、`currency=USD`、`quantity=1`、`event_id=""`；结账域 `us.checkout.gymshark.com` **没有 ttq**，未观察到 InitiateCheckout。已到 shipping step（Standard Delivery），只填测试邮箱+测试地址，未填支付。
5. **Sephora 的品类页事件名是 `Lead`（不是 SubmitForm）**（observed）：`r2-s2c-category` 的 Lead：`content_type="product_group"`、`value="0.00"`、`quantity=0`、`currency="USD"`、`content_category="Skincare"`、`event_id=viewcategorygncz9znoro91797955045878128924`。→ **SEP-3 confirmed（SDK 把 SubmitForm 变成 Lead）**。
6. **Sephora 站内点击可达品类页（Akamai 绕过直连限制）**（observed）：`/` → 点导航 Skincare → 点 All Skincare → `/shop/skincare`；但再点商品后 URL 变了页面却没渲染（h1 仍 “Skincare”），reload 直接 Access Denied。**PDP 网络层 payload 没拿到**（SEP-1/4/5 网络层 not tested）。
7. **Fashion Nova：服务端 tag 与浏览器 pixel 共用同一 event_id**（observed，r2 再次确认）：ViewContent 都是 `Vmlld0NvbnRlbnQ=-c84d23f9-6274-4d36-93d6-6326aea0e735-3112.6000`；PageView 都是 `UGFnZVZpZXc=-3df238de-6bd6-44a7-835f-4c9f1c250252-3113.8000`；ldpsh `/tag` body 的 `eventId` 与 pixel `event_id` 逐字相同。`external_id=b36f4daf-630e-48aa-b643-2dc4097bc58c-1797955602339` 跨 PDP→加购→购物车→结账稳定。
8. **Fashion Nova AddToCart / InitiateCheckout 均出现**（observed）：AddToCart `content_id=6543598878844`、value 15、USD、quantity 1；InitiateCheckout `SW5pdGlhdGVDaGVja291dA-3b3224be-c0e8-4061-800d-37faafb17b3d-18810.1000`，value 15 USD，content_id 6543598878844。结账页填测试邮箱后 15s 内没有新的 TikTok 请求，`context.user` 仍只有 anonymous_id + external_id（FAN-5 未观察到 email）。
9. **Samsung US 同意后 TikTok 才加载**（observed）：60s 同意前 0 事件、无 `_ttp`；点 “Accept All” 后 60s 出现 4 事件（LandingPageView、Pageview、Metadata、EngagedSession），pixel `CG3RMEJC77UENQEJPDQ0`，event_id 全为空。商品页只有 Pageview + Metadata（**没有 ViewContent**）。Tealium Collect POST 里有 `es_trigger:"es_view_item"`、`ttclid:"E.C.P.TESTCLICKID123"`、`_ttp`、`es_tiktok_content_type:"product"`。
10. **Nike / State Farm / HelloFresh**（observed）：Nike 首页 3 事件（LandingPageView/Pageview/EngagedSession，event_id 全空），PDP 有 `ViewContent`（event_id `820012c9-d7cd-4467-9e8c-66b0fd9b717c`，content_id `1015989094`，value 220 USD，content_merch_id）。State Farm 首页 5 事件，`/insurance/auto` 只有 Pageview+Metadata。**HelloFresh 本轮 60s 加载 + reload 后仍 `ttq undefined`、无 TikTok 主机请求（0 事件）**——与 B1 26s 扫描曾检出 TikTok 不一致，见 §3.6。
11. **T6 重扫（60s → 同意 → 60s）** 结果见 §4：Ulta 同意前 60s 就检出 TikTok（pixel `CQ2N213C77U8BDE394M0`，4 事件）；其余站点结果见表格。
12. **流量渠道**：Semrush 免费页只给 visits/device/country/inbound hosts（v2 §6 已有）；Similarweb 免费页本轮结果见 §6。

## 2. 方法说明

- 执行日期：2026-12-22 23:09 – 2026-12-23 00:57 CST。出口 `144.168.61.6`，Los Angeles, California, US，AS25820 IT7 Networks（**datacenter**）。`preflight.sh`：PREFLIGHT OK（US exit；events.js 200，18826 bytes）。
- 工具：`toolkit/r2.sh`（fresh / nav / clk / cclk / pclk / ptap / find_ / links / dl / tt / ev / ttp）+ `capture.sh`（等待上限已放开，本轮每步 60s）；`agent-browser` 0.37.1（`~/.factory/bin`）；交互用 `agent-browser` snapshot ref 点击（Sephora 有 modal 时先点 “Close modal”）。
- **TikTok 请求实际地址**：`POST https://analytics.tiktok.com/api/v2/pixel`（body 顶层 `event`, `event_id`, `message_id`, `context`, `properties`）；辅助 `POST /api/v2/pixel/act`（`action: Click/Metadata/Pf` 等）、`POST /api/v2/pixel/inter`；`analytics-ipv6.tiktokw.us/ipv6/enrich_ipv6`。`context.ad.callback` = ttclid + `.` + 时间戳；`context.user` 常见 `anonymous_id`（Sephora/Crocs/Nike/StateFarm/Samsung/Ulta 只有这一个），Gymshark/FashionNova 另有 `email`/`external_id`。
- **parse_har.py**：本轮**未改**（v2 已验证能解析 TikTok 事件，含 `action`-only 的 Click/Metadata/Pf 与 `event` 字段两种 body）。
- **环境限制（非站点问题）**：本机房 IP 下 TikTok SDK 经常 25–45s 才加载（Sephora 9s 无、45s 有；Fashion Nova 首次加载没 SDK，reload 后才加载；HelloFresh 60s 仍无）。所以“60s 内没看到”不能直接当作“没有”。v2 把它写成站点 P1 是错的。
- **会话连续性**：每个站点用同一个 `AGENT_BROWSER_SESSION`，只在站点开头 `fresh` 一次。`ttp` 工具把不同会话的旧 `r2-*` state 文件也一起比，且同意前 `adCookies` 为空 → 会误报 `SESSION BROKEN`。**以 state 的 `_ttp` 分组为准**：Crocs T1 三步 `01MAF4ZQ…`；Gymshark T2 系列 `01MAF5PNQ…`（pre-consent 两步为空，同浏览器）；Sephora c 系列 `01MAF7GD4…`；FashionNova `01MAF83M1…`；Samsung `01MAF8ME3…`；Nike `01MAF8VSJ…`；StateFarm `01MAF968X…`。T1/T2/T3/T4/T5/T7 均为每站一个连续会话。
- **同意**：Gymshark 点 “Accept All Cookies”（T2d）；Samsung 点 “Accept All”（T5）；Crocs 用 “Close cookie banner”（T1，仅关闭）；Sephora 未找到同意按钮（不标 consent）；Ulta 60s 内没找到 consent 控件（未点）。点击文字均记录。
- **未做**：任何支付/下单/注册/订阅；没处理验证码；没有绕过 Akamai 直连（Sephora 只走站内点击）。
- **被拦/没测**（详 §7）：Sephora 商品页（SPA 不渲染 + reload Access Denied）；Crocs 加购（站点报错，见 §3.1）；HelloFresh TikTok 未加载；T6 部分站点深层页/同意控件未找到。

## 3. 漏斗验证

### 3.1 Crocs（T1：连续会话 ttclid 是否保持）

`https://www.crocs.com/`，Pixel `C0UJFC6F998V43B9CQH0`（Tealium iQ，`ttq._partner="Tealium"`）。
会话：`_ttp=01MAF4ZQ58DYH342BQ8C13B0EH_.tt`（s0/s2/s4 相同）；`ttclid` cookie 三步都在。

| 步骤 | TikTok | Meta | Google Ads | Snap | Pinterest | Reddit | MS Ads | 其他 |
|---|---|---|---|---|---|---|---|---|
| s0-landing | LandingPageView, Pageview, Metadata, EngagedSession | PageView | page_view, conversion | - | PageVisit | PageVisit | - | amazon_ads Pageview, ga4 page_view |
| s2-category | Pageview, Metadata, **Download** | PageView, “Quality Site Visit” | page_view | - | ViewCategory, PageVisit | PageVisit, Custom | - | amazon_ads Pageview, ga4 view_item_list |
| s4-pdp | **ViewContent**, Pageview, Metadata | ViewContent, PageView | page_view | - | PageVisit | ViewContent, PageVisit | - | amazon_ads Pageview, ga4 view_item |

TikTok 事件明细（全部 `click_id` 都是 `E.C.P.TESTCLICKID123.1797952363686`；user_keys 全部只有 `anonymous_id`）：

| 步骤 | 事件 | event_id | 用户标识 | ttclid | 参数/备注 |
|---|---|---|---|---|---|
| s0 | LandingPageView | 空 | anonymous_id | 有 | |
| s0 | Pageview | `42b13313eea7211d5bce8060ba3e47c3` | anonymous_id | 有 | |
| s0 | Metadata | 空 | anonymous_id | 有 | |
| s0 | EngagedSession | 空 | anonymous_id | 有 | |
| s2 | Pageview | `4c6cdc274598eb84c949057aa81ed0f2` | anonymous_id | 有 | |
| s2 | Download | `49d8f07f616c50912aa966a8061deaf9` | anonymous_id | 有 | **有 event_id**；进入第二页 60s 内出现 |
| s4 | ViewContent | `a3ad7dd3a4ba205693cfdfb90cafb354` | anonymous_id | 有 | |
| s4 | Pageview | `ecfb38dfb5fdcdb89769968ee37d712e` | anonymous_id | 有 | |

**假设**：CRO-1 confirmed（context.user 只有 anonymous_id）；CRO-2 partial（广告主事件有 32 位 md5 event_id，SDK 自动事件空）；CRO-3 confirmed（v2 `s3-search`: `Search`, query=black, 25 contents, value null）；CRO-4 partial（ViewContent `content_id=10001001`=商品10001+颜色001；AddToCart 未测）；CRO-5 confirmed（Download 有 md5 event_id，按停留时长触发）；CRO-6/7/8 not tested；CRO-9 partial（tealm utag*.js 加载，未见 Collect POST 带 tiktok_event_id）。

**加购只试一次**：选 Women's 8（pointer/snapshot 点击）后点 Add to Cart → 站点红字 “We couldn't add this item to your cart. Please try again in a moment.”，购物车 0 Items，无 AddToCart 事件 → `blocked: site refused add-to-cart under automation`，未重试。

### 3.2 Gymshark（T2）

`https://www.gymshark.com/`，Pixel `C8PM4U59481U83L7JFP0`（同意后才出现）。

**T2a：直接落地 PDP，不点任何东西（两个商品各一次）**

| 商品 | TikTok 事件 | ttq | OptanonActiveGroups | dataLayer 事件顺序（节选） | Meta ViewContent |
|---|---|---|---|---|---|
| cosy-luxe-hoodie `…a5b8t-bb2j` | **0**（TikTok hosts NONE） | null | `,C0001,` | `gtm.js, ee-productImpression×5, ee-productView, …, OneTrustLoaded, OptanonLoaded, …` | 有 |
| cosy-luxe-cuffed-jogger-pants-black | **0** | null | `,C0001,` | 同上（`ee-productView` 在 `OneTrustLoaded` 之前） | 有 |

→ 直接落地 PDP 时 ViewContent 丢失，**2/2 复现**；同一步 Meta 有 ViewContent。

**T2b/T2c：同一会话，先点 “Accept All Cookies”（groups 变为 `,C0001,C0002,C0003,C0004,`，pixels=`C8PM4U59481U83L7JFP0`），再从站内点击另一个商品（蓝色 jogger）**

- TikTok 事件：LandingPageView, Pageview, Metadata, EngagedSession, Pageview, **ViewContent**, EnrichAM, Metadata×3, Pf 等 14 条。
- `ViewContent`：`event_id=""`；`context.user` = `{anonymous_id: "01MAF5GJJK06S65FME44JM82TQ_.tt.1.1797952916051", external_id: "GA1.1.2056998887.1797952770", email: "56515b4823df94824d94de8d27c2696d00cc7931848c331687f6e4a56da8f54c"}`。
- `email` = `sha256("no@email.com")`；该哈希在 `r2-s4b-pdp-spa.har` 出现 4 次（T2c）。
- `ViewContent` properties：`{"content_id":6806738796746,"content_type":"product_group","content_name":"cosy luxe cuffed joggers","quantity":1,"price":"56.00","value":"56.00","currency":"USD"}`。
- 其他厂商：Meta ViewContent、Pinterest viewcontent、Reddit ViewContent、Google Ads view_item、Microsoft view_item、Amazon Ads PageView。

**T2d：同意前 60s → 点同意 → 再 60s（等待时间相同）**

| 时间点 | TikTok 事件 | groups | pixels | 按钮 |
|---|---|---|---|---|
| 同意前（60s） | **0** | `,C0001,` | null | — |
| 点 “Accept All Cookies” 后（60s） | **4**：LandingPageView, Pageview, Metadata, EngagedSession | `,C0001,C0002,C0003,C0004,` | `C8PM4U59481U83L7JFP0` | “Accept All Cookies” |

→ 首页在 60s 对称等待下：同意前无 TikTok，同意后有。**与上游本机“点横幅前就看到 ttq.load”不一致**；不下定论，两个观察都保留。

**T2e：加购 → 结账到第 2 步**

- 选尺码：Gymshark 的 `label[class*=size_size]` 全部带 `will-restock`（不能据此判缺货，input 未 disabled）；用 snapshot 的 radio `M (6-8)`（checked=true 后）点 “Add to bag”。
- AddToCart：`event_id=""`；user_keys `[anonymous_id, email, external_id]`；properties `{"content_id":39795637977290,"content_type":"product","content_name":"training straight leg regular leggings","quantity":1,"price":"42.00","value":"42.00","currency":"USD"}`。
- 其他厂商：Meta AddToCart、Reddit AddToCart、Google Ads add_to_cart、Pinterest addtocart、Amazon Ads AddToShoppingCart。
- 点 “Checkout securely” → `us.checkout.gymshark.com/checkouts/cn/…`：**该域 `ttq undefined`，无 TikTok SDK** → 未观察到 InitiateCheckout。Meta 有 InitiateCheckout。
- 用测试数据填了 Email/First name/Last name/Address/City/State=DC/ZIP/Phone，到达 **SHIPPING METHOD（Standard Delivery 已选）**；**没有填支付信息、没有点 Pay now**。

**假设**：GYM-1 confirmed（所有 TikTok 事件 event_id 为空）；GYM-2 not tested（未查 phone_number）；GYM-3 partial（external_id 为 `GA1.1.…` 形态，state 只存 cookieNames 未存 `_ga` 原值，无法逐字比对）；GYM-4 not fully measured；GYM-5 confirmed（ViewContent product_group 6806738796746 / AddToCart product 39795637977290）；GYM-6 not observed（结账域无 ttq）；GYM-7/8 not tested。

### 3.3 Sephora（T3，不用 HOOK）

`https://www.sephora.com/`，Pixel `C4E2IGE9UAPKMTRVH0H0`（Adobe Launch）。会话 `_ttp=01MAF7GD4JMYGE0TNNFZ89QFWK_.tt`（c 系列），callback 全程 `E.C.P.TESTCLICKID123.1797955007632`。

| 步骤 | TikTok | Meta | Google Ads | Pinterest | Reddit | 其他 |
|---|---|---|---|---|---|---|
| r2-s0c-landing | LandingPageView, Pageview, Metadata | PageView | page_view | PageVisit | PageVisit | floodlight |
| r2-s2c-category（点 Skincare → All Skincare） | Direct, Click×2, Pageview, Pf, Metadata, Pageview, **Lead** | ViewCategory, PageView | page_view | ViewCategory | PageVisit, Custom | microsoft dedup, floodlight |
| r2-s4d-pdp（点商品） | Click, Pageview, Pf（**无 ViewContent/identify**） | — | page_view | — | — | — |

**SEP-3 关键 payload（observed，`out/sephora/r2-s2c-category.events.txt: Lead`）**：
`{"event":"Lead","event_id":"viewcategorygncz9znoro91797955045878128924","context":{"ad":{"callback":"E.C.P.TESTCLICKID123.1797955007632",…},"user":{"anonymous_id":"…"}},"properties":{"currency":"USD","quantity":0,"value":"0.00","content_category":"Skincare","content_type":"product_group","brand":""}}`
→ 网络层看到的事件名是 **Lead**（不是 SubmitForm）；参数与上游调用层看到的一致（content_type=product_group, value="0.00", quantity=0）。

- `Pageview` properties（首页/品类）：`{"value":"0.00","content_type":"product"}`（SEP-2 confirmed）。
- 首页 `context.user` 只有 `anonymous_id`（无 external_id）→ SEP-1 的 refuted 撤回，改为网络层 not tested（PDP 没拿到）。
- 站内点击进入 `/shop/skincare` 成功；点商品后 URL 变为 `/product/glazing-milk-P519160?skuId=2898419…` 但页面 h1 仍是 “Skincare”（SPA 未渲染），reload → **Access Denied**（Akamai）→ PDP 的 ViewContent/identify/AddToCart 都没测到（SEP-4/5/6 not tested；引用上游 out-local）。
- 本轮**没做** Add to Basket / View Basket / Checkout（PDP 没渲染，做不了）；SEP-9 not tested。
- SEP-7 confirmed（ttclid cookie 三步都在、callback 三步都在）；SEP-8 refuted（SDK 自动事件 event_id 空）。

### 3.4 Fashion Nova（T4：加购 → 结账起点）

`https://www.fashionnova.com/`，Pixel `CNAIAVBC77U398K7PQ10`（Blotout EdgeTag 第一方服务端 tag + 浏览器 pixel）。会话 `_ttp=01MAF83M1WEGK984D63PJDBE85_.tt`；`ttclid` cookie 有。

**注意**：本轮首次加载首页时 `ttq undefined`、无 ldpsh 请求（0 事件）；**reload 后** `ttq` 出现（pixel 同上）、`_ttp`/`ttclid` cookie 出现 → 后面步骤都正常。记录该现象。

| 步骤 | TikTok（浏览器 pixel） | 服务端 ldpsh `/tag` | Meta | Google Ads | 其他 |
|---|---|---|---|---|---|
| r2-s4-pdp | LandingPageView, ViewContent, EngagedSession, Pageview | ViewContent, PageView | ViewContent, PageView | page_view, remarketing | ga4 view_item |
| r2-s5-add-to-cart | **AddToCart** | （同 session 有） | AddToCart | — | — |
| r2-s6-cart | Pageview | PageView | PageView | page_view | ga4 view_cart |
| r2-s7-checkout-start（点 Proceed to Checkout） | 0（当时窗口内）→ 稍后网络层看到 **InitiateCheckout**, Pageview | — | — | — | — |
| r2-s8-contact-info（填邮箱后） | 0 新请求 | — | — | — | — |

| 事件 | event_id | 用户标识 | ttclid | properties |
|---|---|---|---|---|
| ViewContent | `Vmlld0NvbnRlbnQ=-c84d23f9-6274-4d36-93d6-6326aea0e735-3112.6000` | anonymous_id, external_id | 有 | value 15, currency USD, content_type product, price 15, quantity 1, content_id 6543598878844, content_name “Erin Contrast Ruched Maxi Dress - Black/White”, content_category Dresses |
| AddToCart | `QWRkVG9DYXJ0-72fc98ce-95ae-4878-8b63-53b3f5016f19-114465.3000` | anonymous_id, external_id | 有 | 同上 + content_name “… - M” |
| InitiateCheckout | `SW5pdGlhdGVDaGVja291dA-3b3224be-c0e8-4061-800d-37faafb17b3d-18810.1000` | anonymous_id, external_id | 有 | value 15, currency USD, content_type product, price 15, quantity 1, content_id 6543598878844 |
| Pageview（cart） | `UGFnZVZpZXc=-bf4e76aa-3318-4d07-b291-36e2c7cbf3c5-9001.5000` | anonymous_id, external_id | 有 | {} |

- `external_id = b36f4daf-630e-48aa-b643-2dc4097bc58c-1797955602339` 跨 PDP/AddToCart/cart/checkout 不变（FAN-3 confirmed）。
- 服务端 tag `eventId` 与 pixel `event_id` **逐字一致**（ViewContent、PageView 各比对 1 次，FAN-1/FAN-2 confirmed）。ldpsh body 的 `providerData` 有 tiktok 键。
- 加购前用 pointer/snapshot 选中 Size M（`data-testid=item-2-selected-in-stock`）；Add to Bag 后页面显示 “View bag (1)”。
- 结账页 `https://www.fashionnova.com/checkouts/cn/…`：填了 `tt.research.qa@example.com`（`#email`），15s 内没有新的 TikTok 请求；`context.user` 仍是 anonymous_id + external_id（**FAN-5 未观察到 email**）。
- 没有填地址/支付，没有下单。
- FAN-4 confirmed（AddToCart、InitiateCheckout 均有，参数如上）。

### 3.5 Samsung US（T5）

`https://www.samsung.com/us/`，Pixel `CG3RMEJC77UENQEJPDQ0`（同意后出现）。会话 `_ttp=01MAF8ME3XYTNWZTWKVPAH89FQ_.tt`。

| 步骤 | TikTok | 备注 |
|---|---|---|
| r2-s0-landing（同意前 60s） | **0** | 无 `_ttp`；页面有 “Accept All” 按钮 |
| r2-s1-landing-consent（点 Accept All 后 60s） | **4**：LandingPageView, Pageview, Metadata, EngagedSession | pixel `CG3RMEJC77UENQEJPDQ0`；event_id 全空；user 只有 anonymous_id |
| r2-s4-pdp（27" Odyssey OLED G8 显示器页） | **Pageview, Metadata**（无 ViewContent） | — |

- Tealium Collect（`collect.tealiumiq.com/samsung/live/2/i.gif`，POST）：同意后首页 `es_trigger:"es_qualified_landing"`（`ttclid` 出现 6 次，`_ttp` 1 次）；PDP `es_trigger:"es_view_item"`，`ttclid:"E.C.P.TESTCLICKID123"`，`_ttp:"01MAF8ME3XYTNWZTWKVPAH89FQ_.tt.1.1797956188286"`，`es_tiktok_content_type:"product"`，`es_order_subtotal:1099.99`。
- 其他厂商：首页 Meta PageView、Lead；PDP Meta ViewContent/PageView/Lead；Google Ads、Floodlight 等。
- 假设：SAM-1 confirmed（浏览器 TikTok 只有 Pageview + SDK 自动事件，event_id 空，无 identify）；SAM-2 confirmed（es_qualified_landing / es_view_item）；SAM-3 confirmed（ttclid、_ttp 都在 Tealium data）；SAM-4 not checked；SAM-5 not tested；SAM-6 not applicable（未到 2026-12-31）。

### 3.6 Nike / HelloFresh / State Farm（T7）

| 站点 | 步骤 | TikTok | event_id / 参数 | 其他厂商（同一步） |
|---|---|---|---|---|
| Nike（pixel `CCUOCJ3C77UDPV42FEH0`） | r2-s0-landing | LandingPageView, Pageview, EngagedSession | eid 全空；user anonymous_id | Meta PageView；Google page_view；Pinterest pagevisit；Snap PAGE_VIEW；Reddit PageVisit；Amazon Ads PageView；GA4 page_view |
| Nike | r2-s4-pdp | Pageview, **ViewContent** | ViewContent eid `820012c9-d7cd-4467-9e8c-66b0fd9b717c`；content_id `1015989094`，content_merch_id `f7ec53fb-5460-52f4-a9c3-25016a45f49d`，content_type product，content_name “WMNS AIR JORDAN 4 RETRO”，quantity 1，currency USD，value 220；user anonymous_id | Meta ViewContent；Google page_view；Pinterest pagevisit；Snap PAGE_VIEW；Reddit ViewContent；Amazon Ads PageView；GA4 view_item |
| State Farm（pixel `D71VDJJC77U0RAFV66Q0`） | r2-s0-landing | LandingPageView, Pageview, Metadata, Direct, EngagedSession | eid 全空；user anonymous_id | Meta PageView；Google page_view；Snap PAGE_VIEW；Reddit PageVisit；Amazon Ads PageView；GA4 page_view |
| State Farm | r2-s2-category `/insurance/auto` | Pageview, Metadata | eid 空 | Meta PageView；Google page_view；Snap PAGE_VIEW；Reddit PageVisit；Amazon Ads PageView |
| HelloFresh | r2-s0-landing（60s，reload 后） | **0** | `ttq undefined`；无 TikTok 主机请求 | 无（0 events） |

**HelloFresh 不一致记录**：B1 26s 扫描（v2）在首页见过 TikTok SDK 请求 `events.js?sdkid=C5DGLHNGE0M3SF4IE89G`；本轮 60s 加载 + reload 后仍无 SDK。两次结果不同，按观察如实记录，**不下“有/无 TikTok”的结论**。

### 3.7 与 v2 的其它不同
- v2 的 `s1b-landing-consent`（Sephora 45s）不是 consent 步骤，v3 只保留为 `r2-s0c-landing`（60s）。
- v2 说的“B1 12s/26s 扫描”只作参考；T6 用 60s 重扫（§4）。

## 4. 厂商分布（美国 IP）

> 数据：`vendor_matrix.json`。v2 的 26s 重扫（B1）保留；本轮 T6 用 60s→同意→60s 重扫下面 12 站（`out/<site>/r2-s0-landing*`、`r2-s1-landing-consent*`、`r2-s2-deeper*`）。

### 4.1 T6 结果（60s 重扫）

| 站点 | 同意前 60s（TikTok 事件数） | 同意按钮（点击文字） | 同意后 60s（事件数） | Pixel ID | 深层页（TikTok） | 备注 |
|---|---|---|---|---|---|---|
| ulta.com | **4**（LandingPageView/Pageview/Metadata/EngagedSession） | no consent control found | — | `CQ2N213C77U8BDE394M0` | `/shop/fragrance/all` → **4**（新会话、无 ttclid） | 60s 同意前就加载 → 26s 扫描漏报 |
| samsung.com | 0 | “Accept All” | **4** | `CG3RMEJC77UENQEJPDQ0` | PDP → Pageview+Metadata | T5 |
| uber.com | 0 | “Got it” | 0 | — | （见下） | |
| target.com | 0 | no consent control found | — | — | （见下） | 26s 时见过 google_ads/gtm/adobe_launch |
| att.com | 0 | “Continue without changes” | 0 | — | （见下） | |
| verizon.com | 0 | no consent control found | — | — | （见下） | |
| libertymutual.com | 0 | no consent control found | — | — | （见下） | |
| capitalone.com | 0 | no consent control found | — | — | （见下） | |
| apple.com | 0 | no consent control found | — | — | （见下） | |
| dollartree.com | 0 | “Accept Advertising Cookies” | 0 | — | links eval 为空，未取深层 | |
| sephora.com | **3**（`r2-s0c-landing`） | no consent control matched（不是 consent 步骤） | — | `C4E2IGE9UAPKMTRVH0H0` | `/shop/skincare` → **8**（含 Lead） | T3 |
| gymshark.com | 0 | “Accept All Cookies” | **4** | `C8PM4U59481U83L7JFP0` | `/collections/new-releases/womens` → 2（Pageview/Metadata） | T2 |

> T6 里没有匹配到 consent 按钮的站（ulta/target/verizon/libertymutual/capitalone/apple）没有做“同意后”步骤，`vendor_matrix.json` 里 `consent` 沿用 v2 的 26s 数据并加了 `consent_note` 说明，不能当作 60s 同意后的结论。

**T6 深层页（deeper pass）** — 新会话、无 ttclid，60s：

| 站点 | 深层页 URL | TikTok 事件 | 备注 |
|---|---|---|---|
| uber.com | https://www.uber.com/us/en/ride/ | 0 | 页面加载正常，ttq object 存在 |
| target.com | https://www.target.com/c/top-deals/-/N-4xw74 | 0 | 同上 |
| att.com | https://www.att.com/plans/wireless/ | 0 | 同上 |
| verizon.com | https://www.verizon.com/smartphones/ | 0 | 同上 |
| libertymutual.com | https://www.libertymutual.com/vehicle/auto-insurance | 0 | 同上 |
| capitalone.com | https://www.capitalone.com/credit-cards/ | 0 | 同上 |
| apple.com | https://www.apple.com/macbook-air/ | 0 | 同上 |
| ulta.com | https://www.ulta.com/shop/fragrance/all | 4（LandingPageView, Pageview, Metadata, EngagedSession） | 新会话无 ttclid（click_id=no） |
| sephora.com | https://www.sephora.com/shop/skincare | 8（含 Lead） | T3 |
| gymshark.com | https://www.gymshark.com/collections/new-releases/womens | 2（Pageview, Metadata） | 同意后会话 |
| samsung.com | 显示器 PDP | 2（Pageview, Metadata） | T5 |
| crocs.com | Classic Clog PDP | 3（ViewContent, Pageview, Metadata） | T1 |
| nike.com | AJ4 PDP | 2（Pageview, ViewContent） | T7 |
| statefarm.com | https://www.statefarm.com/insurance/auto | 2（Pageview, Metadata） | T7 |

> 7 个 0 事件的深层页在 `vendor_matrix.json` 的 `deeper_page` 里 `tiktok:false`；`state.ttq` 是 object（SDK 对象在），但 60s 内没有任何 TikTok 事件（新会话无 ttclid、未点同意）。dollartree.com 的 links eval 返回空，未取深层页。



### 4.2 v2 已有（未重扫，只补 Pixel ID）

Nike `CCUOCJ3C77UDPV42FEH0`；Crocs `C0UJFC6F998V43B9CQH0`；FashionNova `CNAIAVBC77U398K7PQ10`；HelloFresh `C5DGLHNGE0M3SF4IE89G`；StateFarm `D71VDJJC77U0RAFV66Q0`；Sephora `C4E2IGE9UAPKMTRVH0H0`；Gymshark `C8PM4U59481U83L7JFP0`；Ulta `CQ2N213C77U8BDE394M0`；Samsung `CG3RMEJC77UENQEJPDQ0`。

### 4.3 blocked 修正（E7）
`wayfair.com` 429；`lego.com` 403；`doordash.com` 403；`temu.com` 安全验证 → `status:"blocked"`。

## 5. 新站点 TikTok 配置（10 维度简表）

| 站点 | SDK/容器 | 事件 | event_id | 用户标识 | ttclid | 备注 |
|---|---|---|---|---|---|---|
| Nike | TikTok Pixel SDK（同意前加载） | LandingPageView/Pageview/EngagedSession；PDP ViewContent | ViewContent uuid；Pageview 空 | anonymous_id | 有 | ViewContent 参数完整（content_merch_id 等） |
| Ulta | TikTok Pixel `CQ2N213C77U8BDE394M0`（60s 同意前已加载） | 4 事件（LandingPageView/Pageview/Metadata/EngagedSession） | 空 | anonymous_id | 有 | 60s 才加载（26s 扫不到） |
| Samsung | TikTok Pixel `CG3RMEJC77UENQEJPDQ0`（同意后） | 4 事件；PDP 仅 Pageview+Metadata | 空 | anonymous_id | 有 | Tealium Collect es_view_item 带 ttclid/_ttp |
| Fashion Nova | Blotout EdgeTag 服务端 + pixel | 浏览器 + server tag | base64+uuid；两侧一致 | anonymous_id + external_id | 有 | 双路径同 event_id 去重 |
| Gymshark | TikTok Pixel `C8PM4U59481U83L7JFP0`（同意后） | 同意后全部；ViewContent/AddToCart | 全空 | anonymous_id+email(sha256 no@email.com)+external_id | 有 | 直接落地 PDP 时 ViewContent 丢失 |
| HelloFresh | 本轮未加载 | — | — | — | — | B1 26s 曾见 SDK，矛盾记录 |
| State Farm | TikTok Pixel `D71VDJJC77U0RAFV66Q0` | 5 事件；深层 Pageview+Metadata | 空 | anonymous_id | 有 | — |

## 6. 流量构成

### 6.1 Semrush 免费 overview（2026-11 估算，v2 已抓，未变）

| 站点 | 月访问量（估） | 移动占比 | 入站来源 Top（trafficJourney in，share） | Top 国家 |
|---|---|---|---|---|
| sephora.com | 100,098,719 | 44.1% | Direct 65.4%、Google organic 4.0%、amazon 1.3% | US 85.3%、CA 9.8% |
| crocs.com | 18,250,463 | 80.7% | Direct 48.3%、Google organic 6.6% | US 95.7% |
| gymshark.com | 23,054,818 | 64.7% | Direct 37.5%、Google organic 20.1% | US 38.3%、GB 14.4%、FR 9.4% |
| fashionnova.com | 21,097,652 | 80.1% | Direct 46.7%、Google organic 9.5% | US 81.5%、CA 4.6% |
| nike.com | 157,825,721 | 59.3% | Direct 52.2%、Google organic 8.5% | US 38.5%、GB 5.7% |
| ulta.com | 79,273,357 | 40.9% | Direct 64.3%、Google organic 2.2% | US 98.4% |
| walmart.com | 406,265,227 | 60.7% | Direct 53.0%、Google organic 10.2% | US 90.8% |
| target.com | 194,445,620 | 52.4% | Direct 58.9%、Google organic 8.2% | US 94.6% |
| samsung.com | 400,312,031 | 80.7% | Direct 45.7%、Google organic 14.4% | US 20.8%（全球） |
| hellofresh.com | 10,144,656 | 88.9% | Direct 48.5%、Google organic 7.5% | US 95.0% |
| statefarm.com | 17,575,038 | 77.6% | Direct 51.0%、Google organic 13.7% | US 98.6% |

来源：`https://www.semrush.com/website/<domain>/overview/`，抓取 2026-12-22；as_of 2026-11-01（trafficJourney 为 2026-11-15 样本）。**免费页没有 organic/paid/social/email 的完整渠道拆分**，只有 inbound hosts。数据在 `traffic.json`（每项带 source_url、as_of）。

### 6.2 Similarweb 免费页（T8）— unavailable

- 2026-12-23 用 agent-browser headed 访问 `https://www.similarweb.com/website/<domain>/`（11 个站），等 12s 取 text + screenshot。
- **11/11 返回 403 ERROR — CloudFront “Request blocked”**，text 513 bytes，无渠道数据（`toolkit/out/similarweb/<domain>.txt|png`）。
- `traffic.json` 的 `channels` 字段：`status:"unavailable"`, `reason:"HTTP 403 ERROR — CloudFront Request blocked"`, 每站带 `source_url` 与 `attempted:"2026-12-23"`。
- 因此 **Direct/Organic/Paid/Social/Referrals/Email/Display 与社交平台占比没拿到**。

## 7. 未完成事项

1. **Sephora PDP**：站内点击后 URL 变商品页但 SPA 没渲染（h1 仍 Skincare），reload → Access Denied（Akamai）。SEP-1/4/5/6 网络层 not tested，引用上游 `toolkit/out-local/sephora/`；SEP-9 not tested。
2. **Crocs 加购**：站点报 “We couldn't add this item to your cart…”，购物车 0 Items，无 AddToCart → CRO-4 的 AddToCart 部分、CRO-6/7/8 not tested。
3. **HelloFresh**：本轮 60s + reload 后仍 `ttq undefined`、无 TikTok 主机请求（0 事件）；与 v2 B1 26s 曾见 `C5DGLHNGE0M3SF4IE89G` 不一致，需再测。
4. **T6 深层页**：uber/target/att/verizon/libertymutual/capitalone/apple 的 deeper pass 见下表；dollartree links eval 为空没取到深层页。
5. **Similarweb**：11/11 403 → 渠道拆分 unavailable（§6.2）。
6. **Ulta / Nike / Wayfair 配置拆解**（手册 10 维度）：未做完整拆解；Wayfair 仍 429。
7. **`ttp` 工具**：跨会话比较 + 同意前无 `_ttp` 会误报 `SESSION BROKEN`，本轮以 state `_ttp` 分组人工核对为准（§2）。
8. 未做任何支付/下单/注册/验证码处理；测试身份仅用 `tt.research.qa@example.com` 等手册给定值。
9. `proxy-run/v2/` 已存 v2 四个文件；`proxy-run/RESULTS.md` 已升 v3，三个 JSON 已同步。
