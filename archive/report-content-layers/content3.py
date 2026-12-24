"""Round-3 revisions to content.py: extra findings, revised and new recommendations, deep analysis per case,
cases for top spenders without a pixel, extra limits. build.py applies revise() to the content module."""
from content import i


def B(zh, en):
    return [zh, en]


FINDING_EDITS = {
    1: B("AdCurrent 估算的美国前 25 大 TikTok 广告主中，17 个完成扫描，只有 3 个有像素（Ulta、State Farm、Samsung）。AT&T、Verizon、Liberty Mutual 各有 5 到 10 家其他广告厂商的标签，唯独没有 TikTok。AT&T 的自有采集端点里有 ttclid 和 _ttp 字段，但本次都是空的。浏览器看不到 Events API，所以这是测量缺口、纯服务端接入，还是出于合规的有意回避，需要客户团队确认。",
         "Among AdCurrent's modeled top 25 US TikTok advertisers, 17 were scanned completely and only 3 load the pixel (Ulta, State Farm, Samsung). AT&T, Verizon and Liberty Mutual each run 5 to 10 other ad vendors but not TikTok. AT&T's first-party collection endpoint has ttclid and _ttp fields, both empty in this capture. The browser cannot see the Events API, so account teams need to confirm whether this is a measurement gap, a server-only setup or deliberate avoidance for compliance reasons."),
    3: B("Gymshark 在同意后整页加载商品页时仍会丢 ViewContent（美国 3 次丢 1 次，本地 3 次丢 3 次），而 Meta 不受影响。Gymshark 和 Fashion Nova 的 Shopify 结账页上没有 TikTok 像素；Gymshark 的 Meta InitiateCheckout 正常触发。两站都有服务端通道，这些事件可能在服务端补发，见第 6 条。",
         "Gymshark still loses ViewContent on full-load product pages after consent (1 of 3 from the US, 3 of 3 locally) while Meta is unaffected. Neither Gymshark's nor Fashion Nova's Shopify checkout page has the TikTok pixel; on Gymshark, Meta's InitiateCheckout fires normally. Both sites have a server path that may send these events, see finding 6."),
}
FINDINGS_EXTRA = [
    dict(t=B("5 个深度站点中 4 个有服务端通道，浏览器端的缺口不等于信号缺失", "Four of five deep-dive sites have a server path, so a browser gap is not proof of a missing signal"),
         d=B("Gymshark 经 mParticle 发送的每个事件都带 TikTok 专用标记；Fashion Nova 的 EdgeTag 端点与像素共用 event_id；Crocs 的数据层带有 Tealium TikTok 连接器使用的 event_id 字段；Samsung 把 ttclid 和 _ttp 送进 Tealium。在这些站点上，主要风险从事件缺失转为去重和服务端事件的匹配：Gymshark 浏览器端 event_id 为空，服务端批次里没有用户标识。",
             "Every event Gymshark sends through mParticle carries TikTok-specific flags; Fashion Nova's EdgeTag endpoint shares event_id with the pixel; Crocs's data layer carries the event-id fields used by Tealium's TikTok connector; Samsung passes ttclid and _ttp into Tealium. On these sites the main risk moves from missing events to deduplication and matching of server events: Gymshark's browser event_id is empty and its server batches carry no user identity."),
         ev=["N", "F", "I"]),
    dict(t=B("隐私信号给了 Meta，没有给 TikTok", "Privacy signals reach Meta but not TikTok"),
         d=B("Sephora 和 Crocs 都为 Meta 设置了有限数据使用（LDU），TikTok 没有对应设置。5 个深度站点没有一个使用像素的同意模式；Gymshark 和 Samsung 用整体拦截的方式处理同意，Gymshark 对 TikTok 比对 Meta 更严。加州监管机构在 2026 年 11 月明确，退出请求也必须阻止服务端传输；2027 年起浏览器必须提供退出信号的设置。",
             "Sephora and Crocs both set Limited Data Use (LDU) for Meta with no equivalent for TikTok. None of the five deep-dive sites uses the pixel's consent mode; Gymshark and Samsung handle consent by blocking the tag outright, and Gymshark is stricter for TikTok than for Meta. In November 2026 California's regulator made clear that an opt-out must also stop server-side transfers, and from 2027 browsers must offer an opt-out signal setting."),
         ev=["F", "N", "T"]),
]

RECS_REVISED = {
    "R3": dict(id="R3", pri="P1", owners=["account", "partner"],
               t=B("核实 Shopify 结账域的事件由哪条通道发送", "Verify which path sends events from the Shopify checkout domain"),
               problem=B("主站的像素不会跟到 Shopify 结账页。结账起点、支付信息、购买这三个最接近转化的事件在浏览器端没有 TikTok。它们要么由服务端补发，要么完全缺失，浏览器端无法区分。", "The storefront pixel does not follow the shopper to Shopify checkout. The three events closest to conversion (checkout start, payment info, purchase) have no TikTok presence in the browser. They are either sent server-side or missing altogether, and the browser cannot tell which."),
               evidence=B("Gymshark 和 Fashion Nova 的结账页都没有 ttq；Gymshark 上 Meta 的 InitiateCheckout 正常触发。两站都有服务端通道（mParticle、EdgeTag）。结账页加载了多个 Shopify 网页像素，其内容没有抓到。", "Neither Gymshark's nor Fashion Nova's checkout page has ttq; on Gymshark, Meta's InitiateCheckout fires. Both sites have a server path (mParticle, EdgeTag). The checkout pages load several Shopify web pixels whose contents were not captured."), ev=["N", "I"],
               actions=[
                   B("客户：在事件管理工具中按来源查看这两个账户的 InitiateCheckout 和 Purchase，并与 Shopify 订单数对比。", "Accounts: in Events Manager, view InitiateCheckout and Purchase by source for both accounts and compare with Shopify order counts."),
                   B("客户：没有覆盖的，通过 Shopify 的 Customer Events 或 TikTok 应用的增强数据共享补上。", "Accounts: where not covered, add them through Shopify Customer Events or the TikTok app's Enhanced data sharing."),
                   B("集成：对自建主站加 Shopify 结账的广告主，在接入检查中单列结账域一项。", "Integrations: add a separate checkout-domain item to onboarding checks for advertisers running a custom storefront with Shopify checkout."),
               ]),
    "R4": dict(id="R4", pri="P2", owners=["diag", "partner"],
               t=B("让 event_id 成为默认项，并在两条通道上保持一致", "Make event_id the default and keep it identical on both paths"),
               problem=B("自定义 HTML 方式接入的广告主常常不带 event_id。只要同时有服务端通道，两边都发的事件就无法去重。", "Advertisers using custom-HTML tags often omit event_id. Once a server path exists, events sent on both paths cannot be deduplicated."),
               evidence=B("Gymshark 浏览器事件的 event_id 全部为空，而 mParticle 默认用自己的消息 id 作为服务端事件的 event_id；Samsung 浏览器 Pageview 为空而服务端有同类事件。对照：Crocs（Tealium 模板）和 Fashion Nova 两边一致。", "Gymshark's browser events all have an empty event_id while mParticle defaults to its own message id as the server event_id; Samsung's browser Pageview is empty while the server side has the same event. Contrast: Crocs (Tealium template) and Fashion Nova keep both sides identical."), ev=["N", "F", "T"],
               actions=[
                   B("诊断：像素与 Events API 同时活跃，且同名事件的 event_id 重合率低时告警。", "Diagnostics: alert when the pixel and Events API are both active and the event_id overlap for same-name events is low."),
                   B("集成：GTM 模板默认生成 event_id 并写入数据层，供服务端容器和客户数据平台读取。", "Integrations: have the GTM template generate event_id by default and write it to the data layer for server containers and customer data platforms to read."),
                   B("集成：与 mParticle 核对其集成文档，写明网页端如何让浏览器像素与转发事件共用同一个 id。", "Integrations: review mParticle's integration guide and document how a web setup makes the browser pixel and forwarded events share one id."),
               ]),
}
RECS_EXTRA = [
    dict(id="R10", pri="P2", owners=["partner", "sdk", "account"],
         t=B("让隐私信号在 TikTok 上与 Meta 对齐", "Bring privacy signalling to parity with Meta"),
         problem=B("广告主为 Meta 配置了有限数据使用（LDU），却没有为 TikTok 配置。退出用户的事件要么被整体拦截，要么不带标记地发送。2027 年起浏览器端的退出信号会更普遍，监管也已明确服务端传输在范围内。", "Advertisers configure Limited Data Use (LDU) for Meta but not for TikTok. Events from opted-out users are either blocked outright or sent unflagged. From 2027 browser opt-out signals become more common, and regulators have made clear that server-side transfers are in scope."),
         evidence=B("Sephora（Adobe Launch）和 Crocs（Tealium）都对 Meta 设置了 LDU；5 个深度站点的容器里都没有 TikTok 的 LDU 或同意模式调用。", "Sephora (Adobe Launch) and Crocs (Tealium) both set LDU for Meta; none of the five deep-dive containers contains a TikTok LDU or consent-mode call."), ev=["F", "N"],
         actions=[
             B("集成：在 Tealium、Adobe Launch、GTM 模板和 Shopify 应用中加入 LDU 设置，与 Meta 的同类设置并排，默认跟随站点的退出状态。", "Integrations: add an LDU setting to the Tealium, Adobe Launch and GTM templates and the Shopify app, next to Meta's equivalent, following the site's opt-out state by default."),
             B("集成：服务端连接器（mParticle、Tealium EventStream、EdgeTag）同样透传 LDU。", "Integrations: have server-side connectors (mParticle, Tealium EventStream, EdgeTag) pass LDU through as well."),
             B("诊断：在事件管理工具中展示带 LDU 的事件占比，以及来自开启 GPC 的浏览器却不带 LDU 的事件占比。", "Diagnostics: show in Events Manager the share of events flagged LDU, and the share coming from GPC-enabled browsers without LDU."),
             B("客户：优先提醒 Sephora，它在 2022 年因未识别 GPC 被加州处罚。", "Accounts: alert Sephora first; California penalised it in 2022 for not honouring GPC."),
         ]),
    dict(id="R11", pri="P1", owners=["account", "diag", "partner"],
         t=B("核实并修复服务端通道的事件质量", "Verify and repair the quality of server-side events"),
         problem=B("在有服务端通道的站点上，问题不在事件有没有，而在服务端事件能不能匹配、会不会与浏览器事件重复。这两点在浏览器端都看不到，前面多条结论是否成立取决于此。", "On sites with a server path the question is not whether events exist but whether server events can be matched and whether they duplicate browser events. Neither is visible from the browser, and several earlier findings depend on the answer."),
         evidence=B("Gymshark 的 mParticle 批次没有用户标识和 _ttp，ttclid 只在 71 个事件中的 22 个上。Samsung 的 Pageview 两条通道都发。AT&T 自有端点里的 ttclid 和 _ttp 字段为空。", "Gymshark's mParticle batches carry no user identity and no _ttp, and ttclid on only 22 of 71 events. Samsung sends Pageview on both paths. The ttclid and _ttp fields in AT&T's first-party endpoint are empty."), ev=["N", "I"],
         actions=[
             B("客户：对 Gymshark、Fashion Nova、Crocs、Samsung 四个账户，在事件管理工具中导出按来源拆分的事件数、去重率和各匹配键的覆盖率。", "Accounts: for Gymshark, Fashion Nova, Crocs and Samsung, export from Events Manager the event counts by source, the dedup rate and the coverage of each match key."),
             B("诊断：把“服务端事件缺 ttclid 或 _ttp 的比例”和“同名事件两条通道都有但未去重的比例”做成默认诊断项。", "Diagnostics: make two checks standard, the share of server events lacking ttclid or _ttp, and the share of same-name events present on both paths but not deduplicated."),
             B("集成：在各客户数据平台的接入文档中写明，网页端必须把 _ttp 和 ttclid 透传给服务端。", "Integrations: state in each customer-data-platform guide that web setups must pass _ttp and ttclid through to the server."),
         ]),
    dict(id="R12", pri="P2", owners=["partner", "account"],
         t=B("为受监管行业提供专门的接入方案", "Offer a setup designed for regulated sectors"),
         problem=B("保险、金融、电信、医药和儿童类广告主的法律风险集中在表单数据和敏感页面上。标准像素加自动高级匹配的方案对它们风险过高。", "For insurance, finance, telecom, pharma and children's advertisers, legal risk concentrates on form data and sensitive pages. The standard pixel with Automatic Advanced Matching is too risky for them."),
         evidence=B("14 个没有像素的头部广告主中，5 个属于这些行业。State Farm 是同类中有像素的一个。SelectQuote 因 Meta 和 TikTok 像素采集报价表单数据，以 825 万美元和解。", "Five of the 14 top spenders without a pixel are in these sectors. State Farm is the one peer with a pixel. SelectQuote settled for $8.25M over Meta and TikTok pixels capturing quote-form data."), ev=["N", "T"],
         actions=[
             B("集成：提供一套受监管行业配置：关闭自动高级匹配，只用手动匹配；事件白名单；排除敏感路径；默认开启同意模式和 LDU。", "Integrations: provide a regulated-sector profile: Automatic Advanced Matching off and manual matching only; an event allow-list; sensitive paths excluded; consent mode and LDU on by default."),
             B("客户：准备一份给广告主法务的书面说明，回答数据由哪个实体接收、存放在哪里、与美国合资公司是什么关系。", "Accounts: prepare a written note for advertisers' counsel answering which entity receives the data, where it is stored and how that relates to the US joint venture."),
             B("客户：以 State Farm 的做法为参照，接触 Liberty Mutual、Capital One、Allstate。", "Accounts: approach Liberty Mutual, Capital One and Allstate using State Farm's setup as the reference."),
         ]),
    dict(id="R13", pri="P3", owners=["sdk"],
         t=B("提供可用于优化的互动类标准事件", "Provide an optimisable standard event for engaged visits"),
         problem=B("广告主想把有质量的访问作为优化目标，但自定义事件不能用于优化，于是借用含义不符的标准事件。", "Advertisers want to optimise for quality visits, but custom events cannot be optimisation goals, so they borrow standard events with a different meaning."),
         evidence=B("Crocs 把停留信号映射为 Download。Sephora 把品类浏览映射为 SubmitForm（线上为 Lead），可能出于同样的原因，这一点是推断。", "Crocs maps an engagement signal to Download. Sephora maps category views to SubmitForm (Lead on the wire), possibly for the same reason; that part is an inference."), ev=["N", "F", "I"],
         actions=[
             B("评估增加一个表示互动访问的标准事件，或允许选定的自定义事件作为优化目标。", "Assess adding a standard event for engaged visits, or allowing selected custom events as optimisation goals."),
             B("在此之前，在诊断中标出发生在没有下载、没有表单的页面上的 Download 和 Lead。", "Until then, flag in diagnostics any Download or Lead fired on pages with no download or form."),
         ]),
]

PRI_NOTE = B("优先级是研究者的判断，依据是受影响站点数量，以及问题是让信号完全丢失还是质量下降。每条建议下的“预计影响”是情景估算，假设和换算方法见本节开头，不是测量值。",
             "Priorities are the analyst's judgment, based on how many sites are affected and whether the problem removes the signal or degrades it. The expected impact under each recommendation is a scenario estimate; assumptions and the conversion method are at the start of this section. It is not a measurement.")

BOTTOM_LINE = B(
    "结论：在样本站点中，TikTok 像素的覆盖率低于 Meta 和 Google。已安装像素的站点多数还有服务端通道，所以问题主要不在事件缺失，而在三处：标识参数的值有误、两条通道之间无法去重、隐私信号没有像对 Meta 那样传给 TikTok。头部广告主不装像素的原因，一部分是自有闭环或以应用为主，一部分与行业监管和对 TikTok 的数据顾虑有关。",
    "Bottom line: across the sampled sites the TikTok pixel is less widely deployed than Meta and Google. Most sites that have it also have a server path, so the problem is less about missing events than about three things: wrong identifier values, no deduplication between the two paths, and privacy signals that reach Meta but not TikTok. Top spenders without a pixel are partly closed-loop or app-first businesses, and partly held back by sector regulation and data concerns specific to TikTok.")

LIMIT_EDITS = {
    8: B("TikTok 的一份合作伙伴指南写明 Events API 的 external_id 需要 SHA-256 哈希；像素端是否自动处理没有确认。因此“未哈希”只作为事实记录，不判定为错误。", "A TikTok partner guide states that external_id must be SHA-256 hashed for the Events API; whether the pixel handles this automatically was not confirmed. \"Unhashed\" is therefore recorded as a fact, not judged an error."),
}
LIMITS_EXTRA = [
    B("服务端通道的判断全部是推断。看到的是站点把数据发给了 mParticle、Tealium、EdgeTag，以及其中带有 TikTok 相关字段；没有看到这些平台是否真的转发给 TikTok、转发了哪些事件。", "Every judgment about server paths is an inference. What was seen is sites sending data to mParticle, Tealium or EdgeTag with TikTok-related fields; whether those platforms actually forward to TikTok, and which events, was not seen."),
    B("影响估算是情景区间。没有任何账户的投放数据，没有测到购买事件，换算区间（0.3 到 0.8）来自 TikTok 公布的一个跨广告主平均值。数字只用于判断量级和排序。", "Impact figures are scenario ranges. There is no delivery data from any account and no observed purchase event, and the conversion band (0.3 to 0.8) derives from one cross-advertiser average published by TikTok. Use the numbers for scale and order only."),
    B("合规部分不是法律意见。部分案例和金额来自律所、媒体的二手报道，未逐一核对原始文书。法规在快速变化，内容截至 2026-12-23。", "The compliance section is not legal advice. Some cases and amounts come from secondary reports by law firms and media and were not each checked against the original filings. The rules are changing quickly; content is as of 2026-12-23."),
    B("没有在开启 GPC 的浏览器中测试，也没有测试点击拒绝后的行为（Gymshark、Samsung 除同意前后外未测拒绝）。各站点对退出用户实际发送了什么，没有证据。", "No test was run with GPC switched on, nor after a reject click (Gymshark and Samsung were tested before and after consent only). There is no evidence of what each site sends for opted-out users."),
    B("Shopify 结账页加载的网页像素（Gymshark 8 个、Fashion Nova 18 个）内容没有抓到，无法确认其中是否包含 TikTok。", "The contents of the web pixels loaded on Shopify checkout (8 on Gymshark, 18 on Fashion Nova) were not captured, so whether any of them is TikTok's is unconfirmed."),
]
SOURCES_EXTRA = [
    B("公开调研笔记（含全部来源链接）：tiktok-ad-research/data/NOTES-public-research.md", "Public research notes with all source links: tiktok-ad-research/data/NOTES-public-research.md"),
]

# ---------- Deep analysis per case ----------
CASE_X = {
    "sephora": dict(
        context=B("美妆零售商，不在 AdCurrent 前 25 名单内。2026 年 9 月在 TikTok Shop 开店（Sephora 新闻稿），TikTok 对它既是广告渠道也是销售渠道。TikTok Shop 内的成交不经过网页像素，官网像素衡量的是被引到 sephora.com 的那部分。", "Beauty retailer, not on AdCurrent's top-25 list. It opened a TikTok Shop storefront in September 2026 (Sephora newsroom), so TikTok is both an ad channel and a sales channel. Sales inside TikTok Shop never touch the web pixel; the site pixel measures only traffic sent to sephora.com."),
        impact=B("按本报告的模型，最大的可修复项是商品页和加购事件上的标识（R1），以及把品类浏览记成 Lead（R6）。标识问题影响换浏览器和 cookie 过期后的归因。购买事件没有测到，所以不给出成本数字。合规上，它是样本中唯一有 CCPA 处罚记录的站点，而 TikTok 没有像 Meta 那样拿到 LDU。", "Under this report's model the largest fixable items are identifiers on product-page and add-to-cart events (R1) and category views recorded as Lead (R6). The identifier defect affects attribution after a browser switch or cookie expiry. No purchase event was observed, so no cost figure is given. On compliance it is the only sampled site with a CCPA penalty on record, and TikTok does not get the LDU flag Meta gets."),
        actions=[
            B("profileID 为空时不调用 identify；已登录用户同时传哈希后的邮箱和手机号。", "Skip identify when profileID is empty; for logged-in users also pass hashed email and phone."),
            B("品类页事件改为 ViewContent 或自定义事件。修改前先确认账户里没有以 Lead 为目标的广告组。", "Move the category event to ViewContent or a custom event. First confirm no ad group in the account optimises to Lead."),
            B("参照同容器内 Meta 的规则，补上 Search、ViewCart、InitiateCheckout、AddPaymentInfo、AddToWishlist。", "Following Meta's rules in the same container, add Search, ViewCart, InitiateCheckout, AddPaymentInfo and AddToWishlist."),
            B("AddToCart 加上 currency；Pageview 去掉 value。", "Add currency to AddToCart; remove value from Pageview."),
            B("合并三条 CompletePayment 规则，或确认它们互斥。", "Merge the three CompletePayment rules or confirm they are mutually exclusive."),
            B("用开启 GPC 的浏览器测试；参照对 Meta 的做法给 TikTok 加上 LDU。", "Test with GPC switched on; add LDU for TikTok the way it is set for Meta."),
        ]),
    "crocs": dict(
        context=B("鞋类品牌。公开数据显示它是 TikTok Shop 上销售额最高的鞋类卖家，截至 2026 年 4 月的 12 个月约 5240 万美元（Charm 数据，Yahoo Finance 报道）。相当一部分由 TikTok 带来的成交发生在 TikTok Shop 内，不经过 crocs.com 的像素。", "Footwear brand. Public data ranks it the top footwear seller on TikTok Shop, with about $52.4M in the 12 months to April 2026 (Charm data reported by Yahoo Finance). A good part of TikTok-driven sales therefore closes inside TikTok Shop and never touches the crocs.com pixel."),
        impact=B("实施质量在样本中靠前。可修复项成本很低：把已经传给 Meta 和 Reddit 的 uuid 作为 external_id 传给 TikTok。Download 的映射如果是有意作为互动目标，用途可以保留，但应换成不会与真实下载混淆的事件。", "Implementation quality is among the best in the sample. The fix is cheap: pass TikTok the uuid already given to Meta and Reddit as external_id. If the Download mapping is a deliberate engagement goal, the purpose can stay but the event should be one that cannot be confused with a real download."),
        actions=[
            B("identify 传入 external_id（已有的 uuid）；已登录用户加上哈希后的邮箱。", "Pass external_id (the existing uuid) in identify; add hashed email for logged-in users."),
            B("手机号先加国家码再哈希。", "Add the country code to the phone before hashing."),
            B("确认 EventStream 的 TikTok 连接器已启用，且 event_id 映射与 516 号标签一致。", "Confirm the TikTok connector in EventStream is active and its event_id mapping matches tag 516."),
            B("qualityTraffic 改用自定义事件，或确认账户确实以它为优化目标。", "Move qualityTraffic to a custom event, or confirm the account really optimises to it."),
            B("补上注册或订阅事件。", "Add a registration or subscription event."),
            B("由人工在普通浏览器中测试加购到结账。", "Have a person test add-to-cart through checkout in a normal browser."),
        ]),
    "gymshark": dict(
        context=B("英国健身服饰 DTC 品牌。主站是自建前端，结账在 Shopify 的独立域名 us.checkout.gymshark.com，数据经 mParticle 分发给各平台。主站、结账、数据平台三段分离，是 TikTok 信号问题最集中的一类架构。", "UK fitness-apparel DTC brand. The storefront is a custom front end, checkout runs on Shopify's separate domain us.checkout.gymshark.com, and data is distributed to platforms through mParticle. This split of storefront, checkout and data platform is where TikTok signal problems concentrate."),
        impact=B("发现服务端通道后，重心从事件缺失转为两条通道对不上：浏览器端没有 event_id，服务端没有用户标识和 _ttp。如果 mParticle 确实在转发，浏览器端丢掉的 ViewContent 已被补上，但成功发出的那部分会被记两次。", "With the server path found, the weight moves from missing events to two paths that do not line up: no event_id in the browser, no user identity or _ttp on the server. If mParticle does forward, the ViewContent lost in the browser is covered, but the ones that did fire are counted twice."),
        actions=[
            B("在事件管理工具中确认 mParticle 转发了哪些事件，并按来源拆分数量。", "Confirm in Events Manager which events mParticle forwards and split counts by source."),
            B("在数据层生成一个事件 id，同时传给 ttq 和 mParticle，使两边一致；或者让两条通道发不同的事件。", "Generate one event id in the data layer and pass it to both ttq and mParticle so the two match; or have the two paths send different events."),
            B("去掉占位邮箱；phone_number 不再填 customerId；external_id 改用哈希后的客户 id。", "Remove the placeholder email; stop putting customerId into phone_number; use the hashed customer id as external_id."),
            B("在 mParticle 批次中带上 _ttp 和已登录用户的邮箱，并让每个事件都带 TikTok.Callback。", "Include _ttp and the logged-in user's email in mParticle batches and put TikTok.Callback on every event."),
            B("用像素的同意模式替代在 GTM 里拦截标签，解决时序丢失。", "Replace tag blocking in GTM with the pixel's consent mode to end the timing loss."),
            B("确认 Shopify 结账域的 Purchase 由哪条通道发送；没有的话通过 Shopify 的 Customer Events 安装。", "Confirm which path sends Purchase from the Shopify checkout domain; if none, install through Shopify Customer Events."),
            B("统一 ViewContent 和 AddToCart 的 content_id 层级，与商品目录一致。", "Use one content_id level on ViewContent and AddToCart, matching the catalog."),
        ]),
    "fashionnova": dict(
        context=B("快时尚 DTC 品牌，Shopify 结账，数据经 EdgeTag 的自有域名端点分发。2022 年因隐藏差评被 FTC 罚 420 万美元，与追踪无关，但说明它在监管视野内。", "Fast-fashion DTC brand on Shopify checkout, with data distributed through EdgeTag's first-party endpoint. In 2022 the FTC fined it $4.2M for suppressing negative reviews; unrelated to tracking, but it shows the company is on regulators' radar."),
        impact=B("样本中去重做得最完整的站点。需要核实的只有结账阶段：如果服务端的 Purchase 带邮箱和 ttclid，这个站点没有明显的信号缺口。", "The site with the most complete deduplication in the sample. Only the checkout stage needs verifying: if the server-side Purchase carries email and ttclid, there is no obvious signal gap here."),
        actions=[
            B("在事件管理工具中确认 InitiateCheckout 和 Purchase 来自服务器，并带邮箱和 ttclid。", "Confirm in Events Manager that InitiateCheckout and Purchase arrive from the server with email and ttclid."),
            B("排查首屏偶发不加载的原因。", "Investigate the occasional first-load failure."),
            B("用开启 GPC 的浏览器重测，观察 /consent 接口如何影响转发。", "Retest with GPC switched on and observe how the /consent route affects forwarding."),
        ]),
    "samsung": dict(
        context=B("AdCurrent 排名第 23。samsung.com 是全球域名，美国访问占 21%。Meta 的转化 API 网关部署在自有子域名上，说明服务端回传在这家是成熟做法。", "Ranked 23 by AdCurrent. samsung.com is a global domain with 21% US traffic. A Meta Conversions API Gateway runs on its own subdomain, which shows server-side reporting is established practice here."),
        impact=B("最紧迫的是 12 月 31 日到期的规则（R8）。其次是 Pageview 的重复计数。商品页事件很可能已经走服务端，“落后于 Meta”主要是浏览器端的表象。", "Most urgent is the rule expiring on 31 December (R8), then double counting of Pageview. Product-page events probably already go server-side, so trailing Meta is mostly a browser-side appearance."),
        actions=[
            B("12 月 31 日前确认规则续期。", "Confirm renewal of the rule before 31 December."),
            B("浏览器 Pageview 加上 event_id，或只保留一条通道发 Pageview。", "Add event_id to the browser Pageview, or send Pageview on one path only."),
            B("确认 EventStream 的 ViewContent 已送达并带 ttclid 和 _ttp。", "Confirm EventStream's ViewContent is delivered with ttclid and _ttp."),
            B("已登录用户加上 identify。", "Add identify for logged-in users."),
            B("用像素的同意模式保留同意前的事件。", "Use the pixel's consent mode to keep events from before consent."),
        ]),
    "nike": dict(
        context=B("不在 AdCurrent 前 25 名单内。会员体系和应用是 Nike 直营的核心，官网只是转化路径之一。", "Not on AdCurrent's top-25 list. Membership and apps are the core of Nike's direct business; the website is one conversion path among several."),
        impact=B("已测的部分没有问题。会员登录后的标识是最大的潜在增量，没有测到。", "Nothing wrong in what was tested. Identifiers after member login are the largest potential gain and were not tested."),
        actions=[
            B("测试加购到结账。", "Test add-to-cart through checkout."),
            B("确认会员登录后是否传哈希后的邮箱。", "Confirm whether hashed email is passed after member login."),
        ]),
    "statefarm": dict(
        context=B("AdCurrent 排名第 20，是金融保险类头部广告主中唯一有 TikTok 像素的。", "Ranked 20 by AdCurrent and the only top spender in finance and insurance with the TikTok pixel."),
        impact=B("测到的页面只有 Pageview。如果报价流程里没有 Lead 或 SubmitApplication 之类的事件，账户只能按点击或落地页浏览优化。这一点没有测到。", "Only Pageview on the pages tested. If the quote flow has no event such as Lead or SubmitApplication, the account can optimise only to clicks or landing-page views. This was not tested."),
        actions=[
            B("测试报价流程，确认是否有业务事件以及走哪条通道。", "Test the quote flow and confirm whether business events exist and on which path."),
            B("确认报价页的自动高级匹配是否关闭，改用手动方式。", "Confirm Automatic Advanced Matching is off on quote pages and use the manual method."),
            B("把它的做法整理为受监管行业的参考案例。", "Document its setup as the reference case for regulated sectors."),
        ]),
    "ulta": dict(
        context=B("AdCurrent 排名第 12。2026 年 3 月入驻 TikTok Shop。TikTok 发布过它的零售媒体网络 UB Media 的案例，说明 Ulta 也代品牌在 TikTok 投放，像素数据同时服务于它的零售媒体衡量。", "Ranked 12 by AdCurrent. It joined TikTok Shop in March 2026. TikTok has published a case study on its retail media network UB Media, which shows Ulta also runs TikTok campaigns for brands, so pixel data serves its retail-media measurement too."),
        impact=B("只看到 Pageview，无法评估。", "Only Pageview was seen; no assessment possible."),
        actions=[
            B("测试商品页到结账。", "Test from product page to checkout."),
            B("按 Sephora 的清单逐项核对。", "Check against the Sephora list item by item."),
        ]),
    "hellofresh": dict(
        context=B("订阅制餐食。两轮扫描结果不一致，原因可能是机房 IP 触发了站点的防护或同意逻辑。", "Meal-kit subscription. The two scan rounds disagree, possibly because the datacenter IP triggered the site's protection or consent logic."),
        impact=B("无法评估。", "No assessment possible."),
        actions=[
            B("用住宅 IP 重测，并测试订阅流程。", "Retest with a residential IP and test the subscription flow."),
        ]),
    "walmart": dict(
        context=B("AdCurrent 排名第 2。Walmart Connect 是它的零售媒体业务，代品牌投放 TikTok，并用自有购买数据做闭环归因。", "Ranked 2 by AdCurrent. Walmart Connect, its retail media business, runs TikTok campaigns for brands and attributes them in a closed loop on its own purchase data."),
        impact=B("对 Walmart 推网页像素没有意义。它的购买数据比像素更完整，而且是它自己的商业资产。", "Pitching a web pixel to Walmart makes no sense. Its purchase data is more complete than a pixel and is its own commercial asset."),
        actions=[
            B("确认现有的数据合作方式；评估洁净室或合作伙伴接口层面的衡量对接。", "Confirm the current data arrangement; assess measurement through a clean room or a partner interface."),
        ]),
    "amazon": dict(
        context=B("AdCurrent 排名第 1。自 2024 年 8 月起，用户可以在 TikTok 内直接用 Amazon 账户结账。", "Ranked 1 by AdCurrent. Since August 2024 users can check out with their Amazon account inside TikTok."),
        impact=B("转化在 TikTok 内或 Amazon 自有体系内完成，网页像素不在路径上。", "Conversions complete inside TikTok or inside Amazon's own systems; a web pixel is not on the path."),
        actions=[
            B("不适用像素方案。关注站内结账的归因数据是否满足 Amazon 的衡量需要。", "The pixel setup does not apply. Check whether attribution data from in-app checkout meets Amazon's measurement needs."),
        ]),
    "att": dict(
        context=B("AdCurrent 排名第 10，电信。网站上有 8 家广告厂商的标签，是样本中广告栈最全的站点之一。", "Ranked 10 by AdCurrent, telecom. The site runs eight ad vendors, one of the fullest ad stacks in the sample."),
        impact=B("如果 AT&T 只走服务端，本次看到的空字段说明服务端事件既没有点击 ID 也没有 cookie，只能靠邮箱、手机号或 IP 匹配。如果完全没有接入，这是头部广告主中最值得跟进的缺口之一。", "If AT&T reports server-side only, the empty fields seen here mean its server events carry neither click id nor cookie and can match only on email, phone or IP. If it is not connected at all, this is one of the gaps most worth following up among top spenders."),
        actions=[
            B("在事件管理工具中查看是否有 Events API 事件。", "Check Events Manager for Events API events."),
            B("如果有：指出没有像素时 _ttp 为空，建议至少在落地时采集 URL 里的 ttclid。", "If yes: point out that _ttp is empty without the pixel and recommend at least capturing the ttclid from the landing URL."),
            B("如果没有：了解是否存在针对 TikTok 的内部政策限制。", "If no: find out whether an internal policy specific to TikTok is the blocker."),
        ]),
    "verizon": dict(
        context=B("AdCurrent 排名第 17，电信。网站上有 10 家广告厂商的标签，包括 X 和 LinkedIn，是样本中最多的。", "Ranked 17 by AdCurrent, telecom. The site runs ten ad vendors including X and LinkedIn, the most in the sample."),
        impact=B("同 AT&T。抓到的请求里没有任何 TikTok 相关字段，无法区分纯服务端和没有接入。", "As for AT&T. No TikTok-related field appears in the captured requests, so server-only and not connected cannot be told apart."),
        actions=[
            B("同 AT&T。", "As for AT&T."),
        ]),
    "libertymutual": dict(
        context=B("AdCurrent 排名第 3，保险。网站上有 Meta、Google、Snap、TTD、Amazon 五家。", "Ranked 3 by AdCurrent, insurance. The site runs Meta, Google, Snap, TTD and Amazon."),
        impact=B("排名靠前而没有网页信号。保险报价是典型的线索类转化，如果以品牌曝光为主则影响有限；如果有报价类投放，没有像素意味着无法按报价优化。", "A high rank with no web signal. Insurance quotes are a typical lead conversion; if spend is mostly brand awareness the effect is limited, but any quote-driven campaign cannot optimise to quotes without a pixel."),
        actions=[
            B("确认投放目标和测量方式。", "Confirm campaign objectives and the measurement route."),
            B("以 State Farm 为参照，提供受监管行业的接入方案（R12）。", "Offer the regulated-sector setup with State Farm as the reference (R12)."),
        ]),
    "uber": dict(
        context=B("不在 AdCurrent 前 25 名单内。Sensor Tower 估算 2024 年 Uber 约 30% 的美国数字广告花费投在 TikTok。业务以应用为主。", "Not on AdCurrent's top-25 list. Sensor Tower estimates Uber put about 30% of its US digital ad spend on TikTok in 2024. The business is app-first."),
        impact=B("转化主要发生在应用内，通过应用事件衡量。网页像素只影响网页注册等少数场景。页面上的空 ttq 对象说明曾经或计划接入。", "Conversions happen mainly in the app and are measured through app events. A web pixel matters only for a few flows such as web sign-up. The empty ttq object on the page suggests a past or planned setup."),
        actions=[
            B("确认应用事件接入状态，以及网页端 ttq 对象为何为空。", "Confirm the app-event setup and why the web ttq object is empty."),
        ]),
}

CASES_EXTRA = [
    dict(key="amazon", deep=False, absent=True, stack=B("自有广告系统", "Own ad system"), good=[],
         issues=[i("首页只有 Amazon 自家广告系统的请求，没有任何第三方社交像素。", "The homepage shows only Amazon's own ad system and no third-party social pixel.", "N")],
         untested=B("商品页和结账。", "Product pages and checkout.")),
    dict(key="libertymutual", deep=False, absent=True, stack=B("GTM + Tealium", "GTM + Tealium"), good=[],
         issues=[i("首页和车险页 60 秒内有 Meta、Google、Snap、TTD、Amazon 的请求，没有 TikTok。", "Home and auto pages show Meta, Google, Snap, TTD and Amazon within 60 s, and no TikTok.", "N"),
                 i("抓到的请求载荷里没有 ttclid 或 _ttp 字段。", "No ttclid or _ttp field in the captured payloads.", "N")],
         untested=B("报价流程；服务端是否接入。", "The quote flow; whether a server-side connection exists.")),
    dict(key="att", deep=False, absent=True, stack=B("GTM + Adobe Launch", "GTM + Adobe Launch"), good=[],
         issues=[i("点击同意后，首页和套餐页 60 秒内有 Meta、Google、Microsoft、Pinterest、Snap、Reddit、TTD、Amazon 的请求，没有 TikTok。", "After the consent click, home and plans pages show Meta, Google, Microsoft, Pinterest, Snap, Reddit, TTD and Amazon within 60 s, and no TikTok.", "N"),
                 i("自有端点 /ssaf/ssafc/v1/controllerdata 的数据里有 ttclid 和 _ttp 字段，与 gclid、fbclid 等并列；两者都为空，尽管落地 URL 带了 ttclid。", "Data sent to the first-party endpoint /ssaf/ssafc/v1/controllerdata has ttclid and _ttp fields beside gclid, fbclid and others; both are empty although the landing URL carried a ttclid.", "N")],
         untested=B("下单流程；服务端是否接入。", "The order flow; whether a server-side connection exists.")),
    dict(key="verizon", deep=False, absent=True, stack=B("GTM + Adobe Launch", "GTM + Adobe Launch"), good=[],
         issues=[i("首页和手机页 60 秒内有 10 家广告厂商的请求，没有 TikTok。", "Home and smartphones pages show ten ad vendors within 60 s, and no TikTok.", "N"),
                 i("抓到的请求载荷里没有 ttclid 或 _ttp 字段。", "No ttclid or _ttp field in the captured payloads.", "N")],
         untested=B("下单流程；服务端是否接入。", "The order flow; whether a server-side connection exists.")),
    dict(key="uber", deep=False, absent=True, stack=B("GTM + Tealium", "GTM + Tealium"), good=[],
         issues=[i("点击同意后有 Meta、Google、Microsoft、TTD 的请求，没有 TikTok；页面上有一个空的 ttq 对象。", "After the consent click there are Meta, Google, Microsoft and TTD requests and no TikTok; an empty ttq object exists on the page.", "N")],
         untested=B("注册流程；应用事件。", "The sign-up flow; app events.")),
]


def revise(C):
    """Apply the round-3 revisions to the content module in place."""
    for idx, d in FINDING_EDITS.items():
        C.FINDINGS[idx]["d"] = d
    C.FINDINGS.extend(FINDINGS_EXTRA)
    C.RECS[:] = [RECS_REVISED.get(r["id"], r) for r in C.RECS] + RECS_EXTRA
    C.PRI_NOTE = PRI_NOTE
    C.BOTTOM_LINE = BOTTOM_LINE
    for idx, t in LIMIT_EDITS.items():
        C.LIMITS[idx] = t
    C.LIMITS.extend(LIMITS_EXTRA)
    C.SOURCES.extend(SOURCES_EXTRA)
    C.CASES.extend(CASES_EXTRA)
    for c in C.CASES:
        c["x"] = CASE_X[c["key"]]
    C.OWN["sdk"] = B("像素与产品", "Pixel & product")
    C.SUBTITLE = B("广告供应商分布、信号质量、合规环境与 TikTok 优化建议",
                   "Ad-vendor distribution, signal quality, compliance context and TikTok optimisation priorities")
    C.METHOD["steps"].extend([
        B("服务端旁证：重新检索全部抓包，找客户数据平台、服务端标签和第一方采集端点中与 TikTok 有关的字段，据此给每个站点的 Events API 接入可能性分级。",
          "Server-side evidence: all captures were searched again for TikTok-related fields in customer data platforms, server-side tagging and first-party collection endpoints, and each site was given a level for how likely the Events API is connected."),
        B("公开资料：查阅 TikTok 官方文档、合作伙伴文档、法规原文、执法公告、行业研究和媒体报道，用于解释机制、给出基准和梳理合规环境。网址见附录。",
          "Public sources: TikTok's official documentation, partner documentation, legal texts, enforcement notices, industry studies and press reports were used to explain mechanisms, provide benchmarks and map the compliance context. URLs are in the appendix."),
        B("影响估算：以公开基准和一个换算区间推出每条建议的量级，标明假设和可信度。不是测量结果。",
          "Impact estimates: public benchmarks and a conversion band give the order of magnitude for each recommendation, with assumptions and confidence stated. They are not measurements."),
    ])
