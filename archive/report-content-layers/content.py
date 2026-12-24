"""Hand-authored bilingual content for the report and dashboard.
Every pair is [zh, en]. Evidence tags: N network (US IP), C call level (local), F container config,
T third-party data, I inferred. Sources: data/NOTES-tag-deep-dive.md."""

EV = {
    "N": ["网络层", "Network"],
    "C": ["调用层", "Call level"],
    "F": ["容器配置", "Config"],
    "T": ["第三方", "Third-party"],
    "I": ["推断", "Inferred"],
}
EV_LONG = {
    "N": ["美国机房 IP（洛杉矶）有头浏览器抓到的真实请求载荷", "Real request payloads captured with a headed browser on a US datacenter IP (Los Angeles)"],
    "C": ["本地（上海 IP）读取各厂商 SDK 队列，得到站点代码传给 SDK 的调用和参数", "Calls and arguments the site code passed to each vendor SDK, read from the SDK queues locally (Shanghai IP)"],
    "F": ["从公开 CDN 下载的标签管理容器代码（GTM、Adobe Launch、Tealium）", "Tag-manager container code downloaded from public CDNs (GTM, Adobe Launch, Tealium)"],
    "T": ["urlscan.io、Semrush、AdCurrent、MediaRadar、Sensor Tower 的公开数据或估算", "Public data or estimates from urlscan.io, Semrush, AdCurrent, MediaRadar, Sensor Tower"],
    "I": ["由以上证据推断，未直接观察到", "Inferred from the evidence above, not directly observed"],
}

TITLE = ["TikTok 广告主网站埋点研究", "TikTok Advertiser Website Tagging Study"]
SUBTITLE = ["广告供应商分布与 TikTok 像素优化建议", "Ad-vendor distribution and TikTok pixel optimisation priorities"]
AUDIENCE = ["内部研究，不对外", "Internal research, not for external distribution"]
PERIOD = ["采集时间：2026-12-22 至 2026-12-23", "Data collected 22-23 December 2026"]

FINDINGS = [
    dict(t=["TikTok 像素覆盖率低于 Meta 和 Google", "TikTok pixel coverage trails Meta and Google"],
         d=["24 个完整扫描的站点中，9 个有 TikTok 像素（38%），Meta 13 个（54%），Google 15 个（62%）。有 TikTok 的站点全部同时有 Meta；另有 4 个站点有 Meta 而没有 TikTok（AT&T、Verizon、Liberty Mutual、Uber）。",
            "Of 24 sites with a complete scan, 9 load the TikTok pixel (38%), 13 load Meta (54%) and 15 load Google (62%). Every site with TikTok also runs Meta; four run Meta without TikTok (AT&T, Verizon, Liberty Mutual, Uber)."],
         ev=["N", "C"]),
    dict(t=["头部广告主多数没有网页像素", "Most top spenders show no web pixel"],
         d=["AdCurrent 估算的美国前 25 大 TikTok 广告主中，17 个完成扫描，只有 3 个有像素（Ulta、State Farm、Samsung）。AT&T、Verizon、Liberty Mutual 各有 5 到 10 家其他广告厂商的标签，唯独没有 TikTok。浏览器看不到 Events API，所以这是测量缺口还是纯服务端接入，需要客户团队确认。",
            "Among AdCurrent's modeled top 25 US TikTok advertisers, 17 were scanned completely and only 3 load the pixel (Ulta, State Farm, Samsung). AT&T, Verizon and Liberty Mutual each run 5 to 10 other ad vendors but not TikTok. The browser cannot see the Events API, so account teams need to confirm whether this is a measurement gap or a server-only setup."],
         ev=["N", "C", "T"]),
    dict(t=["用户标识是最薄弱的环节", "Identifiers are the weakest part"],
         d=["5 个深度分析站点中 3 个向 TikTok 传了错误或空的标识：Sephora 传空字符串的哈希，Gymshark 传占位邮箱和未哈希的 _ga，Crocs 传空对象而同页的 Meta 和 Reddit 拿到了 external_id。8 个有像素的站点里，只有 Fashion Nova 给匿名访客传了自有的访客 id 作为 external_id。",
            "Three of five deep-dive sites send wrong or empty identifiers to TikTok: Sephora sends the hash of an empty string, Gymshark a placeholder email and an unhashed _ga, Crocs an empty object while Meta and Reddit get an external_id on the same page. Of eight sites with the pixel, only Fashion Nova sends its own visitor id as external_id for anonymous visitors."],
         ev=["N", "C", "F"]),
    dict(t=["事件在同意时序和结账域上丢失", "Events are lost to consent timing and checkout domains"],
         d=["Gymshark 在同意后整页加载商品页时仍会丢 ViewContent（美国 3 次丢 1 次，本地 3 次丢 3 次），而 Meta 不受影响。Gymshark 和 Fashion Nova 的 Shopify 结账页上没有 TikTok 像素；Gymshark 的 Meta InitiateCheckout 正常触发。",
            "Gymshark still loses ViewContent on full-load product pages after consent (1 of 3 from the US, 3 of 3 locally) while Meta is unaffected. Neither Gymshark's nor Fashion Nova's Shopify checkout page has the TikTok pixel; on Gymshark, Meta's InitiateCheckout fires normally."],
         ev=["N", "C", "F"]),
    dict(t=["同一页面上 TikTok 的事件少于 Meta", "TikTok gets fewer events than Meta on the same pages"],
         d=["Sephora 的搜索页和购物车页只给 TikTok 发 Pageview，Meta 有 Search 和 ViewCart；品类页事件被映射成 Lead，金额为 0。Samsung 商品页浏览器端只有 Pageview，Meta 有 ViewContent。Crocs 是正面例子：13 个事件映射，为同容器内最多。",
            "Sephora's search and basket pages send only Pageview to TikTok while Meta gets Search and ViewCart; its category event is mapped to Lead with zero value. Samsung's product page sends only Pageview in the browser while Meta gets ViewContent. Crocs is the positive case, with 13 event mappings, the most of any vendor in its container."],
         ev=["N", "C", "F"]),
]

GOOD_PRACTICES = [
    ["Fashion Nova：浏览器像素、自有服务端端点、Snap、Meta 网关使用同一个 event_id，去重条件完备。", "Fashion Nova: the browser pixel, first-party server endpoint, Snap and the Meta gateway share one event_id, so deduplication is in place."],
    ["Crocs：Tealium 官方模板自动生成 md5 event_id，事件映射覆盖搜索、收藏、结账、支付信息。", "Crocs: Tealium's official template generates an md5 event_id and maps search, wishlist, checkout and payment-info events."],
    ["Nike：商品页 ViewContent 带 uuid event_id，参数含 content_id 和金额。", "Nike: product-page ViewContent carries a uuid event_id with content_id and value."],
    ["所有测试到的站点：ttclid 在会话内保持，事件带 callback。", "All tested sites: ttclid persists within the session and events carry the callback."],
]

METHOD = dict(
    steps=[
        ["站点选择：AdCurrent 估算的美国前 25 大 TikTok 广告主（去掉 Google、Microsoft、TikTok 自身，共 22 个），加上 10 个 TikTok 投放活跃的零售和 DTC 站点。", "Site selection: AdCurrent's modeled top 25 US TikTok advertisers (minus Google, Microsoft and TikTok itself, 22 sites) plus 10 retail and DTC sites that are active on TikTok."],
        ["首页扫描：本地有头浏览器（上海 IP）和美国机房 IP 各扫一遍，记录所有广告厂商请求；被拦截的站点用 urlscan.io 公开扫描结果补充。", "Homepage scans: one pass with a local headed browser (Shanghai IP) and one through a US datacenter IP, recording all ad-vendor requests; blocked sites are supplemented with public urlscan.io results."],
        ["容器解读：下载 Sephora、Crocs、Gymshark、Fashion Nova、Samsung 的标签管理容器，逐条读 TikTok 及其他厂商的规则。", "Container reading: tag-manager containers for Sephora, Crocs, Gymshark, Fashion Nova and Samsung were downloaded and the TikTok and other vendor rules read one by one."],
        ["漏斗测试：带 utm 参数和测试 ttclid 落地，在同一会话内走首页、搜索、品类、商品页、加购、购物车、结账起点，每步等待 60 秒，同意前后分别记录。不下单，不填真实个人信息。", "Funnel tests: land with utm parameters and a test ttclid, then walk home, search, category, product page, add to cart, cart and checkout start in one session, waiting 60 s per step and recording before and after consent. No orders placed and no real personal data entered."],
        ["复核：代理执行方的两轮结果全部对照原始抓包重新核对，无原始证据的结论不采用。", "Review: both rounds of results from the proxy operator were re-checked against the raw captures; claims without raw evidence were dropped."],
    ],
    env=[
        ["美国出口：机房 IP 144.168.61.6（洛杉矶，AS25820），桌面 Chrome。", "US exit: datacenter IP 144.168.61.6 (Los Angeles, AS25820), desktop Chrome."],
        ["本地：上海 IP，TikTok 和 Meta 的 SDK 无法加载，因此可以完整读到站点传给 SDK 的调用队列。", "Local: Shanghai IP; the TikTok and Meta SDKs cannot load, so the full queue of calls the site passed to them can be read."],
    ],
)

SPEND = [
    ["MediaRadar：2024 年 TikTok 美国广告收入约 48 亿美元，前 10 大广告主合计约 6.9 亿美元。", "MediaRadar: about $4.8B US ad spend on TikTok in 2024; the top 10 advertisers account for about $690M."],
    ["Sensor Tower：2024 年 Uber 约 30%、Coca-Cola 和 DoorDash 约 25% 的美国数字广告花费投在 TikTok。", "Sensor Tower: in 2024 Uber put about 30%, and Coca-Cola and DoorDash about 25%, of their US digital ad spend on TikTok."],
    ["AdCurrent 前 25 名单为 2026 年 9 至 11 月的模型估算。TikTok 没有官方的广告主排名。", "The AdCurrent top-25 list is a modeled estimate for September to November 2026. TikTok publishes no official advertiser ranking."],
]

# ---------- TikTok implementation scorecard ----------
DIMS = [
    ("load", ["加载与同意", "Loading & consent"]),
    ("clickid", ["点击 ID", "Click ID"]),
    ("identity", ["用户标识", "Identifiers"]),
    ("eventid", ["event_id", "event_id"]),
    ("coverage", ["事件覆盖", "Event coverage"]),
    ("params", ["参数质量", "Parameters"]),
    ("checkout", ["结账阶段", "Checkout"]),
]
STATUS = {
    "ok": ["正常", "OK"], "warn": ["有风险", "Risk"], "bad": ["有问题", "Issue"], "na": ["未测到", "Not tested"],
}


def c(st, zh, en, ev):
    return dict(st=st, t=[zh, en], ev=list(ev))


SCORE = {
    "sephora": dict(
        load=c("ok", "没有同意控件，像素直接加载。", "No consent control; the pixel loads directly.", "N"),
        clickid=c("ok", "首页到品类页的事件都带 callback，ttclid cookie 全程保持。", "Events from home to category carry the callback; the ttclid cookie persists.", "NC"),
        identity=c("bad", "商品页和加购时 identify 的 external_id 是空字符串的 SHA-256；从不传手机号；网络层只有 anonymous_id。", "On the product page and add-to-cart, identify sends the SHA-256 of an empty string as external_id; phone is never passed; only anonymous_id on the wire.", "CF"),
        eventid=c("ok", "广告主事件都带 event_id，并与 Meta、Pinterest 共用。", "Advertiser events all carry an event_id shared with Meta and Pinterest.", "NC"),
        coverage=c("bad", "搜索页和购物车页只有 Pageview，Meta 有 Search 和 ViewCart；容器里没有 InitiateCheckout、AddPaymentInfo、AddToWishlist。", "Search and basket pages send only Pageview while Meta gets Search and ViewCart; the container has no InitiateCheckout, AddPaymentInfo or AddToWishlist.", "CF"),
        params=c("bad", "品类页用 SubmitForm，线上变成 Lead，value 为 0、quantity 为 0；Pageview 带 value；AddToCart 没有 currency。", "Category uses SubmitForm, which becomes Lead on the wire with value 0 and quantity 0; Pageview carries value; AddToCart has no currency.", "NC"),
        checkout=c("na", "点击结账后站点报错。容器里有 3 条 CompletePayment 规则，可能重复计数。", "The site errors on checkout click. The container has three CompletePayment rules, a possible double count.", "F"),
    ),
    "crocs": dict(
        load=c("ok", "不点同意即加载。", "Loads without a consent click.", "N"),
        clickid=c("ok", "同一会话三步的 ttclid 和 callback 都在。", "ttclid and callback present on all three steps of one session.", "N"),
        identity=c("bad", "identify 传空对象；同一页面 Meta 和 Reddit 的 init 都拿到同一个 external_id。", "identify sends an empty object; on the same page Meta and Reddit init both receive the same external_id.", "NC"),
        eventid=c("ok", "每个广告主事件带 md5 event_id，并存入 utag.globals 供服务端去重。", "Every advertiser event carries an md5 event_id, also stored in utag.globals for server-side dedup.", "NF"),
        coverage=c("ok", "13 个事件映射，含 Search、AddToWishlist、InitiateCheckout、AddPaymentInfo；Search 和 ViewContent 已在网络层确认。", "13 event mappings including Search, AddToWishlist, InitiateCheckout and AddPaymentInfo; Search and ViewContent confirmed on the wire.", "NF"),
        params=c("warn", "停留型信号借用标准事件 Download；手机号哈希前没有加国家码；Search 的 value 为 null。", "An engaged-visit signal is sent as the standard event Download; phone is hashed without a country code; Search value is null.", "NF"),
        checkout=c("na", "两个 IP 下自动化加购都被站点拒绝。", "The site refuses automated add-to-cart on both IPs.", "N"),
    ),
    "gymshark": dict(
        load=c("bad", "加州出口：同意前 TikTok 为 0，Meta 的 ViewContent 已发出。同意后整页加载商品页仍因时序丢 ViewContent。", "California exit: zero TikTok before consent while Meta's ViewContent already fires. After consent, full-load product pages still lose ViewContent to a timing race.", "NCF"),
        clickid=c("ok", "同意后事件都带 callback。", "Events carry the callback after consent.", "N"),
        identity=c("bad", "匿名访客带占位邮箱 no@email.com 的哈希；external_id 是未哈希的 _ga；配置把 customerId 填进 phone_number。", "Anonymous visitors get the hash of the placeholder no@email.com; external_id is the unhashed _ga; the config puts customerId into phone_number.", "NCF"),
        eventid=c("bad", "所有事件的 event_id 为空。", "event_id is empty on every event.", "NF"),
        coverage=c("warn", "有 ViewContent 和 AddToCart；没有 Search、AddPaymentInfo、CompleteRegistration。", "ViewContent and AddToCart present; no Search, AddPaymentInfo or CompleteRegistration.", "NF"),
        params=c("warn", "ViewContent 用商品 id 和 product_group，AddToCart 用变体 id 和 product，层级不一致。", "ViewContent uses the product id with product_group; AddToCart uses the variant id with product. The levels differ.", "NF"),
        checkout=c("bad", "Shopify 结账域没有 ttq，没有 InitiateCheckout；Meta 的 InitiateCheckout 正常触发。", "The Shopify checkout domain has no ttq and no InitiateCheckout; Meta's InitiateCheckout fires.", "N"),
    ),
    "fashionnova": dict(
        load=c("warn", "不点同意即加载；一次首屏加载完全没有 TikTok，刷新后恢复。", "Loads without a consent click; one first load had no TikTok at all and recovered on reload.", "N"),
        clickid=c("ok", "商品页到购物车的事件都带 callback。", "Events from product page to cart carry the callback.", "N"),
        identity=c("warn", "匿名访客有稳定的 external_id（uuid，未哈希）；结账页填邮箱后没有任何 TikTok 请求。", "Anonymous visitors get a stable external_id (uuid, unhashed); no TikTok request after an email is entered at checkout.", "N"),
        eventid=c("ok", "浏览器像素与自有服务端端点使用同一个 event_id。", "The browser pixel and the first-party server endpoint use the same event_id.", "N"),
        coverage=c("warn", "ViewContent 和 AddToCart 正常；购物车页只有 Pageview。", "ViewContent and AddToCart fire; the cart page sends only Pageview.", "N"),
        params=c("ok", "content_id、value、currency、quantity 齐全。", "content_id, value, currency and quantity all present.", "N"),
        checkout=c("warn", "结账页没有 ttq，也没有自有服务端端点请求；未观察到 InitiateCheckout。服务端是否发送，浏览器不可见。", "The checkout page has no ttq and no first-party endpoint request; InitiateCheckout not observed. Whether a server sends it is not visible from the browser.", "N"),
    ),
    "samsung": dict(
        load=c("warn", "点 Accept All 后才加载。Launch 规则的生效日期到 2026-12-31 截止，之后基础像素不再加载。", "Loads only after Accept All. The Launch rule's date range ends on 2026-12-31, after which the base pixel stops loading.", "NF"),
        clickid=c("ok", "ttclid 和 _ttp 都在，并写入 Tealium Collect 数据。", "ttclid and _ttp present and also written into the Tealium Collect data.", "N"),
        identity=c("warn", "只有 anonymous_id，没有 identify。", "anonymous_id only; no identify call.", "NF"),
        eventid=c("bad", "浏览器 Pageview 的 event_id 为空，而服务端也有 es_page_view，存在重复计数风险。", "The browser Pageview has an empty event_id while the server side also has es_page_view, a double-count risk.", "NF"),
        coverage=c("warn", "浏览器端商品页只有 Pageview，Meta 有 ViewContent 和 Lead。ViewContent 依赖 Tealium EventStream，是否送达不可见。", "The browser sends only Pageview on the product page while Meta gets ViewContent and Lead. ViewContent depends on Tealium EventStream; delivery is not visible.", "NI"),
        params=c("na", "浏览器端没有带参数的事件。", "No browser event with parameters.", "N"),
        checkout=c("na", "未测加购和结账。", "Add-to-cart and checkout not tested.", ""),
    ),
    "nike": dict(
        load=c("ok", "不点同意即加载。", "Loads without a consent click.", "N"),
        clickid=c("ok", "首页和商品页事件都带 callback。", "Events on home and product page carry the callback.", "N"),
        identity=c("warn", "只有 anonymous_id。", "anonymous_id only.", "N"),
        eventid=c("ok", "ViewContent 带 uuid event_id；Pageview 为空。", "ViewContent carries a uuid event_id; Pageview has none.", "N"),
        coverage=c("ok", "商品页 ViewContent 已确认；加购之后未测。", "ViewContent confirmed on the product page; steps after it not tested.", "N"),
        params=c("ok", "content_id、content_merch_id、value 220、USD。", "content_id, content_merch_id, value 220, USD.", "N"),
        checkout=c("na", "未测。", "Not tested.", ""),
    ),
    "statefarm": dict(
        load=c("ok", "不点同意即加载。", "Loads without a consent click.", "N"),
        clickid=c("ok", "首页和车险页事件都带 callback。", "Events on home and auto page carry the callback.", "N"),
        identity=c("warn", "只有 anonymous_id。", "anonymous_id only.", "N"),
        eventid=c("na", "只观察到 Pageview，event_id 为空。", "Only Pageview observed, with an empty event_id.", "N"),
        coverage=c("warn", "首页和车险页只有 Pageview；报价流程未测。", "Only Pageview on home and auto page; the quote flow was not tested.", "N"),
        params=c("na", "没有带参数的事件。", "No event with parameters.", "N"),
        checkout=c("na", "不适用（保险报价流程未测）。", "Not applicable (insurance quote flow not tested).", ""),
    ),
    "ulta": dict(
        load=c("ok", "不点同意即加载（首页和品类页）。", "Loads without a consent click (home and category).", "N"),
        clickid=c("ok", "带 ttclid 落地的首页事件带 callback。", "Homepage events carry the callback when landing with a ttclid.", "N"),
        identity=c("warn", "只有 anonymous_id。", "anonymous_id only.", "N"),
        eventid=c("na", "只观察到 Pageview，event_id 为空。", "Only Pageview observed, with an empty event_id.", "N"),
        coverage=c("na", "只测了首页和品类页，都只有 Pageview。", "Only home and category tested; both send Pageview only.", "N"),
        params=c("na", "没有带参数的事件。", "No event with parameters.", "N"),
        checkout=c("na", "未测。", "Not tested.", ""),
    ),
}

# ---------- TikTok vs Meta by funnel step ----------
STEPS = [
    ("landing", ["落地页", "Landing"]), ("search", ["搜索", "Search"]), ("category", ["品类页", "Category"]),
    ("pdp", ["商品页", "Product page"]), ("atc", ["加购", "Add to cart"]), ("cart", ["购物车", "Cart"]),
    ("checkout", ["结账起点", "Checkout start"]),
]
FSTATUS = {
    "parity": ["持平", "Parity"], "gap": ["TikTok 落后", "TikTok behind"], "issue": ["语义或参数问题", "Semantics or parameters"],
    "lead": ["TikTok 更全", "TikTok ahead"], "na": ["未测到", "Not tested"],
}


def f(st, tt, meta, ev, note=None):
    return dict(st=st, tt=tt, meta=meta, ev=list(ev), note=note)


NT = "—"
FUNNEL = {
    "sephora": dict(
        landing=f("issue", "Pageview {value:\"0.00\"}", "PageView", "N", ["Pageview 不应带 value。", "Pageview should not carry value."]),
        search=f("gap", "Pageview", "Search", "C", ["Pinterest 也有 Search。", "Pinterest also gets Search."]),
        category=f("issue", "SubmitForm → Lead {value:0}", "ViewCategory (custom)", "NC", ["浏览行为被记成线索。", "A browse action is recorded as a lead."]),
        pdp=f("na", "ViewContent", "not recorded", "C", ["TikTok 的 ViewContent 已在调用层确认；Meta 在该步的事件没有记录，无法对照。", "TikTok's ViewContent is confirmed at call level; Meta's event on this step was not recorded, so no comparison is possible."]),
        atc=f("issue", "AddToCart (no currency)", "AddToCart {value, contents}", "C", None),
        cart=f("gap", "Pageview", "ViewCart (custom)", "C", None),
        checkout=f("na", NT, NT, "", ["站点报错，未进入结账。", "Site error; checkout not reached."]),
    ),
    "crocs": dict(
        landing=f("parity", "Pageview", "PageView", "N", None),
        search=f("parity", "Search", "Search", "NF", ["Meta 一侧来自配置。", "Meta side from config."]),
        category=f("issue", "Pageview + Download", "PageView + Quality (custom)", "N", ["同一个停留信号，Meta 用自定义事件，TikTok 用标准事件 Download。", "The same engagement signal is a custom event on Meta but the standard Download on TikTok."]),
        pdp=f("parity", "ViewContent", "ViewContent", "N", None),
        atc=f("na", "AddToCart (config)", "AddToCart (config)", "F", ["站点拒绝自动化加购。", "Site refuses automated add-to-cart."]),
        cart=f("na", NT, NT, "", None),
        checkout=f("lead", "InitiateCheckout + AddPaymentInfo (config)", "InitiateCheckout (config)", "F", ["仅配置证据。", "Config evidence only."]),
    ),
    "gymshark": dict(
        landing=f("gap", "Pageview (after consent only)", "PageView", "N", ["同意前 TikTok 无请求。", "No TikTok request before consent."]),
        search=f("parity", "none", "none", "F", ["两家在浏览器端都没有 Search。", "Neither vendor has a browser Search event."]),
        category=f("parity", "Pageview", "PageView", "N", None),
        pdp=f("gap", "ViewContent (lost 1/3 US, 3/3 local)", "ViewContent", "NC", ["同意前 Meta 已发 ViewContent。", "Meta fires ViewContent even before consent."]),
        atc=f("parity", "AddToCart", "AddToCart", "N", ["TikTok 没有 event_id。", "TikTok has no event_id."]),
        cart=f("na", NT, NT, "", None),
        checkout=f("gap", "none", "InitiateCheckout", "N", ["结账域没有 ttq。", "No ttq on the checkout domain."]),
    ),
    "fashionnova": dict(
        landing=f("na", "none on first load", "none on first load", "N", ["首次加载两家都没有请求。", "Neither vendor sent a request on the first load."]),
        search=f("na", NT, NT, "", None),
        category=f("na", NT, NT, "", None),
        pdp=f("parity", "ViewContent", "ViewContent", "N", None),
        atc=f("parity", "AddToCart", "AddToCart", "N", None),
        cart=f("parity", "Pageview", "PageView", "N", None),
        checkout=f("gap", "none (no pixel on page)", "SubscribedButtonClick only", "N", ["结账页没有 TikTok 像素；Meta 像素在，但只有自动点击事件。两家在浏览器端都没有 InitiateCheckout。", "The checkout page has no TikTok pixel; the Meta pixel is there but sends only an automatic click event. Neither vendor has a browser InitiateCheckout."]),
    ),
    "samsung": dict(
        landing=f("gap", "Pageview", "PageView + Lead", "N", ["同意后。", "After consent."]),
        search=f("na", NT, NT, "", None),
        category=f("na", NT, NT, "", None),
        pdp=f("gap", "Pageview", "ViewContent + Lead", "NI", ["TikTok 的 ViewContent 走服务端（推断）。", "TikTok ViewContent goes server-side (inferred)."]),
        atc=f("na", NT, NT, "", None),
        cart=f("na", NT, NT, "", None),
        checkout=f("na", NT, NT, "", None),
    ),
    "nike": dict(
        landing=f("parity", "Pageview", "PageView", "N", None),
        search=f("na", NT, NT, "", None),
        category=f("na", NT, NT, "", None),
        pdp=f("parity", "ViewContent", "ViewContent", "N", None),
        atc=f("na", NT, NT, "", None),
        cart=f("na", NT, NT, "", None),
        checkout=f("na", NT, NT, "", None),
    ),
}


def i(zh, en, ev):
    return dict(t=[zh, en], ev=list(ev))


CASES = [
    dict(key="sephora", deep=True,
         stack=["Adobe Launch（179 条规则，其中 9 条 TikTok）", "Adobe Launch (179 rules, 9 for TikTok)"],
         good=[
             i("广告主事件都带 event_id，并与 Meta、Pinterest 共用同一个 id。", "Advertiser events all carry an event_id shared with Meta and Pinterest.", "NC"),
             i("ttclid 在整段会话中保持，事件带 callback。", "ttclid persists through the session and events carry the callback.", "NC"),
         ],
         issues=[
             i("external_id 是空字符串的 SHA-256（e3b0c442…b855）。匿名访客的 profileID 为空，仍被哈希后上报，商品页和加购各一次。", "external_id is the SHA-256 of an empty string (e3b0c442…b855). The profileID is empty for anonymous visitors but is still hashed and sent, once on the product page and once on add-to-cart.", "CF"),
             i("品类页事件用 SubmitForm，线上被改名为 Lead，value 为 \"0.00\"，quantity 为 0。", "The category event uses SubmitForm, renamed to Lead on the wire, with value \"0.00\" and quantity 0.", "NCF"),
             i("搜索页和购物车页只有 Pageview；同页 Meta 发 Search 和 ViewCart，Pinterest 发 Search。", "Search and basket pages send only Pageview; on the same pages Meta gets Search and ViewCart and Pinterest gets Search.", "C"),
             i("Pageview 带 value 和 content_type（首页为 \"0.00\"，商品页为商品价格）。", "Pageview carries value and content_type (\"0.00\" on home, the product price on product pages).", "NC"),
             i("AddToCart 没有 currency；Pinterest 的同一事件有。", "AddToCart has no currency; Pinterest's version of the same event has it.", "C"),
             i("容器里 TikTok 没有 Search、AddToWishlist、InitiateCheckout、AddPaymentInfo，而 Meta、Reddit、Snap 有。", "The container has no TikTok Search, AddToWishlist, InitiateCheckout or AddPaymentInfo, while Meta, Reddit and Snap have them.", "F"),
             i("有 3 条 CompletePayment 规则，可能重复计数；从不传手机号。", "Three CompletePayment rules exist, a possible double count; phone is never passed.", "F"),
         ],
         untested=["结账与支付（点击 Checkout 后站点报错）；商品页之后的网络层载荷（美国 IP 下商品页未渲染）。", "Checkout and payment (site error on Checkout click); network payloads after the product page (the product page did not render on the US IP)."]),
    dict(key="crocs", deep=True,
         stack=["Tealium iQ 官方 TikTok 模板", "Tealium iQ official TikTok template"],
         good=[
             i("13 个事件映射，是同一容器内标准事件覆盖最宽的厂商（Meta 为 9 个）。", "13 event mappings, the widest standard-event coverage of any vendor in the container (Meta has 9).", "F"),
             i("每个广告主事件带 md5 event_id，并写入 utag.globals 供服务端去重。", "Every advertiser event carries an md5 event_id, also written to utag.globals for server-side dedup.", "NF"),
             i("同一会话内 ttclid 和 callback 保持；Search 和 ViewContent 参数完整。", "ttclid and callback persist within one session; Search and ViewContent parameters are complete.", "N"),
         ],
         issues=[
             i("identify 传空对象；同一页面上 Meta 和 Reddit 的 init 都拿到同一个 external_id（uuid）。", "identify sends an empty object; on the same page Meta and Reddit init both receive the same external_id (a uuid).", "NC"),
             i("停留型信号 qualityTraffic 被映射为标准事件 Download。", "The engaged-visit signal qualityTraffic is mapped to the standard event Download.", "NF"),
             i("手机号在哈希前只去掉非数字字符，没有加国家码。", "Phone is hashed after stripping non-digits, without adding a country code.", "F"),
             i("没有注册或订阅事件，而 Meta 有 Lead，Snap 有 SUBSCRIBE。", "No registration or subscription event, while Meta has Lead and Snap has SUBSCRIBE.", "F"),
         ],
         untested=["加购及之后的步骤（两个 IP 下自动化都被站点拒绝）；Tealium EventStream 是否向 Events API 发送。", "Add-to-cart and later steps (automation refused on both IPs); whether Tealium EventStream sends to the Events API."]),
    dict(key="gymshark", deep=True,
         stack=["GTM（6 个自定义 HTML 标签），OneTrust，Shopify 结账", "GTM (six custom-HTML tags), OneTrust, Shopify checkout"],
         good=[
             i("同意后 ttclid 和 callback 保持。", "ttclid and callback persist after consent.", "N"),
             i("AddToCart 参数完整（content_id、价格、币种、数量）。", "AddToCart parameters are complete (content_id, price, currency, quantity).", "N"),
         ],
         issues=[
             i("加州出口下，同意前没有任何 TikTok 请求，而 Meta 的 ViewContent 在同意前已发出。", "From a California exit there is no TikTok request before consent, while Meta's ViewContent already fires before consent.", "N"),
             i("同意后整页加载商品页仍会丢 ViewContent：ee-productView 早于 OptanonLoaded 时标签被拦截且不重放。美国 3 次丢 1 次，本地 3 次丢 3 次。", "After consent, full-load product pages still lose ViewContent: when ee-productView precedes OptanonLoaded the tag is blocked and never replayed. Lost 1 of 3 from the US and 3 of 3 locally.", "NCF"),
             i("所有事件的 event_id 为空。", "event_id is empty on every event.", "NF"),
             i("匿名访客带占位邮箱 no@email.com 的哈希；external_id 是未哈希的 _ga cookie；配置把 customerId 填进 phone_number。", "Anonymous visitors carry the hash of the placeholder no@email.com; external_id is the unhashed _ga cookie; the config puts customerId into phone_number.", "NCF"),
             i("Shopify 结账域没有 ttq，没有 InitiateCheckout；Meta 的 InitiateCheckout 正常触发。", "The Shopify checkout domain has no ttq and no InitiateCheckout; Meta's InitiateCheckout fires.", "N"),
             i("ViewContent 用商品 id 和 product_group，AddToCart 用变体 id 和 product，层级不一致。", "ViewContent uses the product id with product_group while AddToCart uses the variant id with product.", "NF"),
         ],
         untested=["支付与 Purchase；其他州或地区的同意默认值。", "Payment and Purchase; consent defaults in other states or regions."]),
    dict(key="fashionnova", deep=True,
         stack=["自有服务端端点 ldpsh.fashionnova.com（EdgeTag 模式），Shopify 结账", "First-party server endpoint ldpsh.fashionnova.com (EdgeTag pattern), Shopify checkout"],
         good=[
             i("ViewContent、AddToCart、Pageview 在 TikTok 像素、自有服务端端点、Snap、Meta 网关使用同一个 event_id。", "ViewContent, AddToCart and Pageview use the same event_id on the TikTok pixel, the first-party server endpoint, Snap and the Meta gateway.", "N"),
             i("参数完整：content_id、value、currency、quantity。", "Parameters complete: content_id, value, currency, quantity.", "N"),
             i("匿名访客有稳定的 external_id，ttclid 保持。", "Anonymous visitors get a stable external_id and ttclid persists.", "N"),
         ],
         issues=[
             i("结账页没有 ttq，也没有自有服务端端点请求，未观察到 InitiateCheckout。", "The checkout page has no ttq and no first-party endpoint request; InitiateCheckout was not observed.", "N"),
             i("结账页填入测试邮箱后没有任何 TikTok 请求，邮箱没有进入匹配。", "No TikTok request after a test email is entered at checkout, so the email never reaches matching.", "N"),
             i("一次首屏加载完全没有 TikTok，刷新后恢复。", "One first load had no TikTok at all and recovered on reload.", "N"),
         ],
         untested=["支付与 Purchase；服务端是否发送结账事件（浏览器不可见）。", "Payment and Purchase; whether a server sends checkout events (not visible from the browser)."]),
    dict(key="samsung", deep=True,
         stack=["Adobe Launch（146 条规则，TikTok 1 条），Tealium EventStream，TrustArc", "Adobe Launch (146 rules, 1 for TikTok), Tealium EventStream, TrustArc"],
         good=[
             i("ttclid 和 _ttp 写入 Tealium Collect 数据，服务端可以用于归因。", "ttclid and _ttp are written into the Tealium Collect data, so the server side can use them for attribution.", "N"),
             i("商品页的 Tealium 数据带 es_view_item 和 es_tiktok_content_type。", "Tealium data on the product page carries es_view_item and es_tiktok_content_type.", "N"),
         ],
         issues=[
             i("浏览器端商品页只有 Pageview；Meta 同页发 ViewContent 和 Lead。TikTok 的 ViewContent 依赖服务端，是否送达不可见。", "The browser sends only Pageview on the product page; Meta gets ViewContent and Lead there. TikTok's ViewContent depends on the server side and its delivery is not visible.", "NI"),
             i("浏览器 Pageview 没有 event_id，而服务端也有 es_page_view，存在重复计数风险。", "The browser Pageview has no event_id while the server side also has es_page_view, a double-count risk.", "NF"),
             i("Launch 规则的生效日期到 2026-12-31 截止，之后基础像素不再加载。", "The Launch rule's date range ends on 2026-12-31, after which the base pixel stops loading.", "F"),
             i("同容器规则数：Meta 6、Google Ads 5、Floodlight 4、Criteo 3、TikTok 1。", "Rule counts in the same container: Meta 6, Google Ads 5, Floodlight 4, Criteo 3, TikTok 1.", "F"),
         ],
         untested=["加购和结账。", "Add-to-cart and checkout."]),
    dict(key="nike", deep=False, stack=["GTM", "GTM"],
         good=[i("商品页 ViewContent 带 uuid event_id、content_id、content_merch_id、value 220 USD。", "Product-page ViewContent carries a uuid event_id, content_id, content_merch_id and value 220 USD.", "N")],
         issues=[i("只有 anonymous_id；Pageview 的 event_id 为空。", "anonymous_id only; Pageview has an empty event_id.", "N")],
         untested=["加购及之后。", "Add-to-cart and later steps."]),
    dict(key="statefarm", deep=False, stack=["GTM，自有服务端端点 sst.statefarm.com", "GTM, first-party endpoint sst.statefarm.com"],
         good=[i("像素不点同意即加载，事件带 callback。", "The pixel loads without a consent click and events carry the callback.", "N")],
         issues=[i("首页和车险页只有 Pageview，没有带业务含义的事件。", "Only Pageview on home and auto page; no business event.", "N")],
         untested=["报价流程。", "The quote flow."]),
    dict(key="ulta", deep=False, stack=["GTM + Tealium", "GTM + Tealium"],
         good=[i("新发现的像素；首页和品类页不点同意即加载。", "Newly found pixel; loads on home and category without a consent click.", "N")],
         issues=[i("两个页面都只有 Pageview。", "Both pages send Pageview only.", "N")],
         untested=["商品页及之后。", "Product page and later steps."]),
    dict(key="hellofresh", deep=False, stack=["GTM", "GTM"],
         good=[],
         issues=[i("两轮结果不一致：第一轮见到像素和完整广告栈，第二轮整页只加载了 GTM（Meta、Snap 等也没有加载）。", "The two rounds disagree: round 1 showed the pixel and a full ad stack; in round 2 the page loaded GTM only (Meta, Snap and others did not load either).", "N")],
         untested=["全部漏斗。", "The whole funnel."]),
    dict(key="walmart", deep=False, stack=["自有标签 + Criteo", "First-party tags + Criteo"],
         good=[],
         issues=[i("HTML、241 个脚本包、CSP、347 个请求里都没有 TikTok；第三方扫描 140 次中 0 次。", "No TikTok in the HTML, 241 bundles, CSP or 347 requests; 0 of 140 third-party scans.", "CT")],
         untested=["服务端 Events API 是否接入（浏览器不可见）。", "Whether the server-side Events API is connected (not visible from the browser)."]),
]

# ---------- Recommendations ----------
OWN = {
    "diag": ["诊断工具", "Diagnostics"], "sdk": ["像素 SDK", "Pixel SDK"], "partner": ["合作伙伴集成", "Partner integrations"],
    "account": ["客户方案团队", "Account & solutions"],
}
RECS = [
    dict(id="R1", pri="P1", owners=["diag", "account"],
         t=["校验标识参数的值，而不只是校验是否存在", "Validate identifier values, not just their presence"],
         problem=["站点传了标识，但值没有匹配价值：空字符串的哈希、占位邮箱、未哈希的 cookie、非手机号的 phone_number、空对象。", "Sites pass identifiers whose values cannot match anyone: the hash of an empty string, a placeholder email, an unhashed cookie, a non-phone phone_number, an empty object."],
         evidence=["Sephora、Gymshark、Crocs（5 个深度站点中的 3 个）。", "Sephora, Gymshark, Crocs (3 of 5 deep-dive sites)."], ev=["N", "C", "F"],
         actions=[
             ["诊断：识别常量哈希值（如空字符串的 SHA-256）、常见占位邮箱、形如 GA1.1.x 的 external_id、不符合 E.164 的手机号，并在事件管理工具中告警。", "Diagnostics: detect constant hashes (such as the SHA-256 of an empty string), common placeholder emails, external_id values shaped like GA1.1.x and non-E.164 phones, and alert in Events Manager."],
             ["客户：Sephora 修正 profileID 取值并在为空时不调用 identify；Gymshark 去掉占位邮箱、修正 phone_number 映射；Crocs 把已传给 Meta 和 Reddit 的 uuid 同样传给 TikTok。", "Accounts: Sephora to fix the profileID source and skip identify when empty; Gymshark to drop the placeholder email and fix the phone_number mapping; Crocs to pass TikTok the uuid it already gives Meta and Reddit."],
         ]),
    dict(id="R2", pri="P1", owners=["partner", "diag", "account"],
         t=["解决同意时序造成的事件丢失", "Stop losing events to consent timing"],
         problem=["广告主在标签管理器里按同意状态拦截 TikTok 标签。事件早于同意状态就绪时被直接丢弃，不会补发。", "Advertisers block TikTok tags in the tag manager on consent state. An event that fires before the consent state is ready is dropped and never replayed."],
         evidence=["Gymshark：整页加载商品页丢 ViewContent（美国 1/3，本地 3/3），Meta 不受影响；同意前 Meta 已发事件而 TikTok 为 0。", "Gymshark: ViewContent lost on full-load product pages (1/3 US, 3/3 local) while Meta is unaffected; before consent Meta already fires while TikTok sends nothing."], ev=["N", "C", "F"],
         actions=[
             ["集成：GTM 模板和 OneTrust、TrustArc 接入指引默认使用像素的同意模式（holdConsent 排队，grantConsent 后补发），替代在标签管理器里拦截标签的做法。", "Integrations: make the GTM template and the OneTrust and TrustArc guides default to the pixel's consent mode (holdConsent queues, grantConsent releases) instead of blocking tags in the tag manager."],
             ["诊断：按 URL 类型监控“商品页 Pageview 多而 ViewContent 少”的比例，提示时序丢失。", "Diagnostics: monitor the ratio of product-page Pageviews to ViewContent by URL type to flag timing loss."],
             ["客户：Gymshark 把 ViewContent 标签改为在同意就绪后触发或重放。", "Accounts: Gymshark to fire or replay the ViewContent tag once consent is ready."],
         ]),
    dict(id="R3", pri="P1", owners=["partner", "account"],
         t=["补上 Shopify 结账域的事件", "Cover the Shopify checkout domain"],
         problem=["主站的像素不会跟到 Shopify 结账页。结账起点、支付信息、购买这三个最接近转化的事件在浏览器端没有 TikTok。", "The storefront pixel does not follow the shopper to Shopify checkout. The three events closest to conversion (checkout start, payment info, purchase) have no TikTok presence in the browser."],
         evidence=["Gymshark 和 Fashion Nova 的结账页都没有 ttq；Gymshark 上 Meta 的 InitiateCheckout 正常触发。", "Neither Gymshark's nor Fashion Nova's checkout page has ttq; on Gymshark, Meta's InitiateCheckout fires."], ev=["N"],
         actions=[
             ["客户：核对这两个账户是否在 Shopify 的 Customer Events 中安装了 TikTok 像素，并在事件管理工具中确认是否收到 InitiateCheckout 和 Purchase。", "Accounts: check whether these two accounts installed the TikTok pixel in Shopify Customer Events, and confirm in Events Manager whether InitiateCheckout and Purchase arrive."],
             ["集成：对自建主站加 Shopify 结账的广告主，提供单独的结账域接入检查项。", "Integrations: add a checkout-domain check for advertisers running a custom storefront with Shopify checkout."],
         ]),
    dict(id="R4", pri="P2", owners=["diag", "partner"],
         t=["让 event_id 成为默认项", "Make event_id the default"],
         problem=["自定义 HTML 方式接入的广告主常常不带 event_id。一旦同时接入服务端，事件无法去重。", "Advertisers using custom-HTML tags often omit event_id. Once a server-side path is added, events cannot be deduplicated."],
         evidence=["Gymshark 所有事件为空；Samsung 浏览器 Pageview 为空而服务端有同类事件。对照：Crocs（Tealium 模板）和 Fashion Nova 自动带。", "Empty on all Gymshark events; empty on Samsung's browser Pageview while the server side has the same event. Contrast: Crocs (Tealium template) and Fashion Nova set it automatically."], ev=["N", "F"],
         actions=[
             ["诊断：像素与 Events API 同时活跃且像素事件缺 event_id 时告警。", "Diagnostics: alert when the pixel and Events API are both active and pixel events lack event_id."],
             ["集成：GTM 模板默认生成 event_id 并暴露给服务端容器。", "Integrations: have the GTM template generate event_id by default and expose it to the server container."],
         ]),
    dict(id="R5", pri="P2", owners=["account", "diag"],
         t=["按竞品对照补齐事件", "Close event gaps against competitors"],
         problem=["同一个容器里，其他厂商有的事件 TikTok 没有。", "In the same container, other vendors have events that TikTok lacks."],
         evidence=["Sephora：Search、ViewCart、InitiateCheckout、AddPaymentInfo、AddToWishlist；Samsung：浏览器端 ViewContent；Gymshark：Search。", "Sephora: Search, ViewCart, InitiateCheckout, AddPaymentInfo, AddToWishlist; Samsung: browser ViewContent; Gymshark: Search."], ev=["C", "F", "N"],
         actions=[
             ["客户：接入验收时做“同容器厂商对照”，逐步列出 Meta 等已有而 TikTok 缺失的事件。", "Accounts: add a same-container vendor comparison to onboarding reviews, listing step by step the events Meta and others have that TikTok lacks."],
             ["诊断：对 URL 像搜索页或购物车页但只有 Pageview 的情况给出补事件建议。", "Diagnostics: suggest events when a URL looks like a search or cart page but only Pageview is sent."],
         ]),
    dict(id="R6", pri="P2", owners=["diag", "account"],
         t=["纠正事件语义和参数", "Correct event semantics and parameters"],
         problem=["标准事件被用于别的含义，或参数缺失，会污染优化目标和商品匹配。", "Standard events used for other meanings, or missing parameters, pollute optimisation goals and catalog matching."],
         evidence=["Sephora：品类浏览记为 Lead 且金额为 0，Pageview 带 value，AddToCart 缺 currency；Crocs：停留信号记为 Download；Gymshark：ViewContent 与 AddToCart 的 content_id 层级不同。", "Sephora: category views recorded as Lead with zero value, Pageview with value, AddToCart without currency; Crocs: an engagement signal recorded as Download; Gymshark: different content_id levels on ViewContent and AddToCart."], ev=["N", "C", "F"],
         actions=[
             ["诊断：对列表页 URL 上金额为 0 的 Lead、带 value 的 Pageview、有 value 无 currency 的事件告警；按事件展示商品匹配率。", "Diagnostics: alert on zero-value Lead on listing URLs, Pageview with value, and events with value but no currency; show catalog match rate per event."],
             ["客户：推动 Sephora 把品类事件改为 ViewContent 或自定义事件。", "Accounts: move Sephora's category event to ViewContent or a custom event."],
         ]),
    dict(id="R7", pri="P2", owners=["account"],
         t=["核实头部广告主的测量接入状态", "Verify measurement status of top spenders"],
         problem=["花费靠前的广告主网站上看不到 TikTok 像素，而竞品的标签齐全。", "Top-spending advertisers show no TikTok pixel on their sites while competitor tags are all in place."],
         evidence=["AT&T、Verizon、Liberty Mutual：有 Meta、Google、Snap 等 5 到 10 家，没有 TikTok。Target、Capital One 只有 Google。Walmart、Amazon、Apple 没有第三方社交像素。", "AT&T, Verizon, Liberty Mutual: Meta, Google, Snap and others (5 to 10 vendors), no TikTok. Target and Capital One: Google only. Walmart, Amazon and Apple: no third-party social pixel."], ev=["N", "C", "T"],
         actions=[
             ["客户：逐一确认这些账户是否通过 Events API、应用事件或其他方式回传；都没有的，列为接入优先对象。", "Accounts: confirm for each whether it reports through the Events API, app events or another route; where none exists, prioritise onboarding."],
         ]),
    dict(id="R8", pri="P3", owners=["account"],
         t=["提醒 Samsung 规则即将到期", "Warn Samsung about the expiring rule"],
         problem=["Samsung US 加载 TikTok 基础像素的 Launch 规则，生效日期到 2026-12-31 截止。", "The Launch rule that loads the TikTok base pixel on Samsung US has a date range ending on 2026-12-31."],
         evidence=["Adobe Launch 规则 LC-B2C-AD(TikTok)-CM-WL。", "Adobe Launch rule LC-B2C-AD(TikTok)-CM-WL."], ev=["F"],
         actions=[["客户：到期前与 Samsung 确认是否续期。", "Accounts: confirm renewal with Samsung before the date."]]),
    dict(id="R9", pri="P3", owners=["diag"],
         t=["把这套审计方法固化并扩展到移动端", "Make this audit repeatable and extend it to mobile"],
         problem=["本次只测了桌面 Chrome 和一个加州出口。这些站点 41% 到 89% 的访问来自移动端，TikTok 流量主要在应用内浏览器。", "This study tested only desktop Chrome and one California exit. Between 41% and 89% of visits to these sites are mobile, and TikTok traffic is mostly in-app browser."],
         evidence=["Semrush 2026 年 11 月设备占比。", "Semrush device split, November 2026."], ev=["T"],
         actions=[["用住宅 IP 和应用内浏览器重复漏斗测试，并覆盖多个州的同意默认值。", "Repeat the funnel tests with residential IPs and the in-app browser, covering consent defaults in several states."]]),
]
PRI = {
    "P1": ["直接丢失信号", "Signal lost outright"],
    "P2": ["信号质量下降", "Signal degraded"],
    "P3": ["单点或方法层面", "Single case or method"],
}
PRI_NOTE = ["优先级是研究者的判断，依据是受影响站点数量，以及问题是让信号完全丢失还是质量下降。它不是基于收入影响的测算。", "Priorities are the analyst's judgment, based on how many sites are affected and whether the problem removes the signal or degrades it. They are not a revenue-impact estimate."]

TRAFFIC_NOTE = [
    ["访问量和设备占比来自 Semrush 免费概览页（2026 年 11 月估算）。samsung.com 为全球域名，美国占 21%。", "Visits and device split come from the free Semrush overview pages (November 2026 estimates). samsung.com is a global domain with 21% US traffic."],
    ["没有渠道构成：Similarweb 对 11 个站点全部返回 403，Semrush 免费页不提供渠道拆分。因此本报告无法估算 TikTok 或社交渠道的流量占比。", "No channel mix: Similarweb returned 403 for all 11 sites, and the free Semrush page has no channel split. This report therefore cannot size the share of traffic from TikTok or social."],
    ["有 TikTok 像素的 9 个站点中，7 个的移动端占比在 59% 以上（Crocs 81%、Fashion Nova 80%、HelloFresh 89%）。本次测试只用了桌面浏览器。", "Seven of the nine sites with a TikTok pixel have a mobile share above 59% (Crocs 81%, Fashion Nova 80%, HelloFresh 89%). This study tested desktop browsers only."],
]
SIMILARWEB = [
    ["Similarweb 搜索摘要（桌面端）：Sephora 直接访问 56.12%；Fashion Nova 直接访问 65.03%；Walmart 直接访问 36.44%；Crocs 自然搜索 25.2%；Gymshark 自然搜索 35.18%；Samsung 自然搜索 36.91%。", "Similarweb search snippets (desktop): Sephora direct 56.12%; Fashion Nova direct 65.03%; Walmart direct 36.44%; Crocs organic search 25.2%; Gymshark organic search 35.18%; Samsung organic search 36.91%."],
]

LIMITS = [
    ["只能看到浏览器端。Events API、应用内事件、TikTok Shop 都不可见，所以“没有网页像素”不等于“没有测量”。", "Browser side only. The Events API, app events and TikTok Shop are invisible, so \"no web pixel\" does not mean \"no measurement\"."],
    ["扫描以首页为主。24 个完整扫描的站点中多数只看了首页和一个深层页，广告落地页上可能另有标签。", "Scans are homepage-led. Most of the 24 completely scanned sites were checked on the homepage and one deeper page only; campaign landing pages may carry other tags."],
    ["美国出口只有一个加州机房 IP。同意行为只代表加州；该 IP 下 TikTok SDK 常需 25 到 45 秒才加载；DoorDash、Lego、Temu、Shein、Wayfair 等被拦截。", "The only US exit is one California datacenter IP. Consent behaviour represents California only; the TikTok SDK often took 25 to 45 s to load on it; DoorDash, Lego, Temu, Shein, Wayfair and others blocked it."],
    ["只测了桌面 Chrome，没有测移动端和应用内浏览器。", "Desktop Chrome only; mobile and the in-app browser were not tested."],
    ["结账和支付阶段没有任何站点的 TikTok 事件证据。未下单，Purchase 事件全部未测。", "No TikTok event evidence at checkout or payment on any site. No orders were placed, so Purchase is untested everywhere."],
    ["Sephora 商品页、加购、购物车的结论只有调用层证据（本地，上海 IP），没有美国 IP 的网络层证据。", "Sephora's product-page, add-to-cart and basket findings rest on call-level evidence only (local, Shanghai IP), with no network evidence from the US IP."],
    ["样本量小。时序丢失比例（1/3、3/3）来自 6 次加载；HelloFresh 两轮结果不一致；Crocs 加购需要人工在普通浏览器中测试。", "Small samples. The timing-loss ratios (1/3, 3/3) come from six loads; HelloFresh's two rounds disagree; Crocs add-to-cart needs a human in a normal browser."],
    ["广告主排名、花费、访问量都是第三方模型估算。", "Advertiser rankings, spend and visits are third-party modeled estimates."],
    ["external_id 是否必须由广告主先哈希，未从官方文档确认，因此“未哈希”只作为事实记录，不判定为错误。", "Whether advertisers must pre-hash external_id was not confirmed from official documentation, so \"unhashed\" is recorded as a fact, not judged an error."],
]

SOURCES = [
    ["研究笔记：tiktok-ad-research/data/NOTES-tag-deep-dive.md", "Research notes: tiktok-ad-research/data/NOTES-tag-deep-dive.md"],
    ["原始抓包：tiktok-ad-research/toolkit/out（美国 IP）和 out-local（本地）", "Raw captures: tiktok-ad-research/toolkit/out (US IP) and out-local (local)"],
    ["容器代码：tiktok-ad-research/data/tags", "Container code: tiktok-ad-research/data/tags"],
    ["代理执行结果：tiktok-ad-research/proxy-run（RESULTS.md 及三个数据文件）", "Proxy run results: tiktok-ad-research/proxy-run (RESULTS.md and three data files)"],
    ["TikTok 文档：标准事件更名（SubmitForm 改为 Lead，CompletePayment 改为 Purchase）、事件去重（event_id，48 小时）、像素同意模式（holdConsent、grantConsent）。", "TikTok documentation: standard event renaming (SubmitForm to Lead, CompletePayment to Purchase), event deduplication (event_id, 48 h), pixel consent mode (holdConsent, grantConsent)."],
]

BOTTOM_LINE = [
    "结论：在样本站点中，TikTok 像素的覆盖率低于 Meta 和 Google。在已安装像素的站点上，信号损失主要来自四处：标识参数的值有误、同意时序、结账域没有像素、事件覆盖少于 Meta。",
    "Bottom line: across the sampled sites the TikTok pixel is less widely deployed than Meta and Google. Where it is deployed, signal is lost mainly in four places: wrong identifier values, consent timing, no pixel on the checkout domain, and fewer events than Meta.",
]
VENDOR_NOTES = [
    ["有 TikTok 像素的 9 个站点全部同时有 Meta。反过来，AT&T、Verizon、Liberty Mutual、Uber 有 Meta 而没有 TikTok。", "All nine sites with the TikTok pixel also run Meta. Conversely AT&T, Verizon, Liberty Mutual and Uber run Meta without TikTok."],
    ["有像素的站点集中在服饰美妆 DTC 和零售（Sephora、Crocs、Gymshark、Fashion Nova、Nike、Ulta、Samsung）。电信、金融类头部广告主里只有 State Farm 有。", "Sites with the pixel cluster in apparel and beauty DTC and retail (Sephora, Crocs, Gymshark, Fashion Nova, Nike, Ulta, Samsung). Among telecom and finance top spenders only State Farm has it."],
    ["8 个站点两个 IP 都没能完整加载。urlscan.io 的公开扫描显示 DoorDash 228 次中 135 次、Disney+ 77 次中 11 次、Wayfair 41 次中 3 次有 TikTok 请求；Shein 31 次、Temu 809 次中都是 0 次。", "Eight sites could not be loaded completely from either IP. Public urlscan.io scans show a TikTok request in 135 of 228 DoorDash scans, 11 of 77 Disney+ scans and 3 of 41 Wayfair scans, and in 0 of 31 Shein and 0 of 809 Temu scans."],
    ["Amazon、Walmart、Apple、Lego、Dollar Tree、Adobe、Supercell、Keytruda 的首页没有第三方社交广告像素。这类广告主可能只用服务端回传，或以应用和站外渠道为主。", "The homepages of Amazon, Walmart, Apple, Lego, Dollar Tree, Adobe, Supercell and Keytruda carry no third-party social ad pixel. Such advertisers may report server-side only, or focus on apps and off-site channels."],
]
SCORE_NOTE = [
    "评分只反映本次观察到的情况。“未测到”表示该步骤没有走到或被站点拦截，不代表没有问题。",
    "Ratings reflect only what this study observed. \"Not tested\" means the step was not reached or the site blocked it; it does not mean there is no problem.",
]
