"""Round-4 additions: SDK self-reporting, cross-vendor parity, product benchmarks, large-sample check,
beyond-homepage check, opportunity sizing, asks and pilot plan. Also corrections to round-3 statements.
build.py applies revise() after content3.revise(). Evidence: data/NOTES-round4.md."""
from content import i


def B(zh, en):
    return [zh, en]


def S(st, zh, en):
    return dict(st=st, t=[zh, en])


CORRECTIONS = [
    B("R13：上一版建议“提供可用于优化的互动类标准事件”。这条写错了。TikTok 已经有以“互动会话”（Engaged Session）为目标的流量优化，像素在 8 个站点上都自动发送 EngagedSession 事件。R13 已改写为用好这个已有能力。",
      "R13: the previous version recommended providing an optimisable standard event for engaged visits. That was wrong. TikTok already offers traffic optimisation toward Engaged Session, and the pixel sends an EngagedSession event automatically on all eight sites. R13 is rewritten to make use of what exists."),
    B("Meta 的 LDU：上一版写“Sephora 和 Crocs 给 Meta 设置了 LDU”。逐条核对请求后，Meta 的请求带 LDU 的是 Sephora（9/9）、Samsung（10/10）、State Farm（2/4）和 AT&T（3/3）。Crocs 只在容器里有 LDU 逻辑，14 个 Meta 请求都没有带。",
      "Meta LDU: the previous version said Sephora and Crocs set LDU for Meta. Checked request by request, Meta requests carry LDU on Sephora (9/9), Samsung (10/10), State Farm (2/4) and AT&T (3/3). Crocs has LDU logic in its container only; none of its 14 Meta requests carried it."),
    B("产品建议：上一版的部分建议没有说明 TikTok 已有的能力。TikTok 已有事件匹配质量评分、诊断页、Events API 网关、像素同意模式和 LDU。相关建议已改为针对真正的差距：评分衡量覆盖率而不判断值是否有效、服务端方案需要自行托管、隐私设置在合作伙伴模板里不是默认项。",
      "Product recommendations: parts of the previous version did not acknowledge what TikTok already has. TikTok has an Event Match Quality score, a diagnostics page, an Events API Gateway, a pixel consent mode and LDU. The recommendations now target the real gaps: the score measures coverage rather than validity, the server path must be self-hosted, and privacy settings are not defaults in partner templates."),
    B("Adobe：上一版把 Adobe 列为“未见像素”。urlscan.io 过去 365 天的 3538 次公开扫描中有 672 次（19%）请求了 TikTok，包括首页。Adobe 的状态改为“仅第三方扫描见到”。我们自己的抓包没有抓到，可能受同意控制。",
      "Adobe: the previous version listed Adobe as having no pixel. Of 3,538 public urlscan.io scans in the last 365 days, 672 (19%) requested TikTok, including on the homepage. Adobe's status is now \"third-party scans only\". Our own capture did not see it, possibly because it is consent-gated."),
]

SDK = dict(
    intro=B("重新解码了 8 个有像素站点发给 TikTok 的全部请求载荷（美国 IP 抓包）。8 个站点的像素版本都是 2.2.1。脚本本体没有保存，以下结论来自请求载荷。",
            "All request payloads sent to TikTok on the eight sites with the pixel were decoded again (US-IP captures). All eight run pixel version 2.2.1. The script body was not saved, so the findings below come from the payloads."),
    cols=[B("SDK 行为", "SDK behaviour"), B("在哪里看到", "Where seen"), B("对 TikTok 的含义", "What it means for TikTok")],
    rows=[
        [B("自动发送落地页浏览和互动会话事件", "Sends LandingPageView and EngagedSession automatically"),
         B("8/8 站点。触发条件字段为停留 10 秒或发生第二次跳转。", "8/8 sites. The trigger field is a 10-second stay or a second navigation."),
         B("TikTok 已有以互动会话为目标的流量优化。浏览器端只有 Pageview 的广告主（State Farm、Ulta、Samsung）其实已经在提供这个信号。", "TikTok already optimises traffic campaigns toward Engaged Session. Advertisers with Pageview only in the browser (State Farm, Ulta, Samsung) are already supplying this signal.")],
        [B("上报页面的结构化数据", "Reports the page's structured data"),
         B("6/8：Sephora、Crocs、Gymshark、Samsung、State Farm、Ulta。包括 Open Graph、JSON-LD、microdata、meta。Fashion Nova、Nike 未见。", "6/8: Sephora, Crocs, Gymshark, Samsung, State Farm, Ulta. Covers Open Graph, JSON-LD, microdata and meta. Not seen on Fashion Nova or Nike."),
         B("用于理解商品和页面内容。受监管行业页面上的结构化数据同样会被读取。", "Used to understand products and page content. Structured data on regulated-sector pages is read in the same way.")],
        [B("自动采集点击和表单", "Captures clicks and forms automatically"),
         B("Sephora、Gymshark 的点击事件带元素的 class、id、文字、目标地址和路径。State Farm 有表单可见检测。", "Click events on Sephora and Gymshark carry the element's class, id, text, destination and path. State Farm shows form-visibility detection."),
         B("Meta 也有同类自动采集（按钮文字、表单特征）。在保险报价这类页面上，这是广告主合规团队会问的问题。", "Meta has similar automatic collection (button text, form features). On pages such as insurance quotes this is a question advertiser compliance teams will ask.")],
        [B("读取站点的 GTM 数据层", "Reads the site's GTM data layer"),
         B("Crocs：7 次加载都上报检测到数据层数据，并定位到其中的 transaction_id 字段。", "Crocs: all 7 loads report data-layer data detected, pointing at its transaction_id field."),
         B("与 Disconnect 和 BBC 在 2026 年 2 月报道的像素更新一致。同页 Meta 的请求里没有见到对应行为。", "Consistent with the pixel update reported by Disconnect and the BBC in February 2026. No equivalent was seen in Meta's requests on the same pages.")],
        [B("在载荷里给每个标识打诊断标签", "Labels every identifier with a diagnostic in the payload"),
         B("7 个站点全部为 missing。Gymshark 的占位邮箱被标为 valid，同时带“域名拼写错误”标记和修正建议；SDK 收到的是明文邮箱，由它自行哈希（14 个载荷）。", "Seven sites: all missing. Gymshark's placeholder email is labelled valid, with a domain-typo flag and suggested corrections; the SDK received the email in plain text and hashed it itself (14 payloads)."),
         B("SDK 已经在判断值的质量，但把占位邮箱判为有效。把占位值和空值哈希加入判断，就是 R1 的落点。", "The SDK already judges value quality but passes a placeholder email as valid. Adding placeholder and empty-hash checks is where R1 lands.")],
        [B("隐私字段", "Privacy fields"),
         B("8/8 站点的 TikTok 载荷里没有同意、LDU 或 GPC 字段。", "No consent, LDU or GPC field in any TikTok payload on 8/8 sites."),
         B("同一批站点上，Meta、Google、Microsoft 或 Pinterest 至少有一家收到了隐私信号，见下表。", "On the same sites at least one of Meta, Google, Microsoft or Pinterest received a privacy signal; see the next table.")],
        [B("SDK 加载时间", "SDK load time"),
         B("Crocs 距导航开始 54.1 秒和 13.2 秒，State Farm 37.7 秒。", "Crocs 54.1 s and 13.2 s after navigation start; State Farm 37.7 s."),
         B("这是机房 IP 下的结果，不代表真实用户。真实环境若同样偏晚，短停留访问的事件会丢。", "Measured on a datacenter IP, so not representative of real users. If real loads are also late, events from short visits are lost.")],
        [B("合作伙伴标记", "Partner marker"),
         B("Crocs、Ulta 为 Tealium；Fashion Nova 为 Blotout。", "Tealium on Crocs and Ulta; Blotout on Fashion Nova."),
         B("TikTok 可以按合作伙伴汇总接入质量，从模板层面修复。", "TikTok can aggregate integration quality by partner and fix it at template level.")],
    ],
)

PARITY = dict(
    intro=B("同一次页面加载中，各厂商实际收到了什么。只比较请求里能看到的三类信号：去重 id、隐私信号、用户标识。",
            "What each vendor actually received in the same page loads. Only three signals visible in the requests are compared: deduplication id, privacy signal and user identifier."),
    cols=[B("站点", "Site"), B("TikTok 去重 id", "TikTok dedup id"), B("Meta 去重 id", "Meta dedup id"), B("TikTok 隐私字段", "TikTok privacy field"),
          B("其他厂商收到的隐私信号", "Privacy signals other vendors got"), B("TikTok 用户标识", "TikTok identifier"), B("其他厂商收到的标识", "Identifiers other vendors got")],
    rows=[
        ["Sephora", S("warn", "8 个事件中 5 个", "5 of 8 events"), S("ok", "基本齐全", "Near complete"), S("bad", "无", "None"),
         S("ok", "Meta LDU 9/9；Google 同意状态", "Meta LDU 9/9; Google consent state"), S("bad", "空字符串的哈希", "Hash of an empty string"), S("na", "未见", "None seen")],
        ["Crocs", S("ok", "站点事件全部带", "All site events"), S("ok", "基本齐全", "Near complete"), S("bad", "无", "None"),
         S("warn", "Microsoft 同意状态；Meta LDU 0/14（只在容器配置里）", "Microsoft consent state; Meta LDU 0/14 (container config only)"), S("bad", "空对象", "Empty object"), S("ok", "Meta、Reddit 收到哈希的 external_id", "Meta and Reddit get a hashed external_id")],
        ["Gymshark", S("bad", "无", "None"), S("warn", "40 个中 11 个", "11 of 40"), S("bad", "无", "None"),
         S("ok", "Google 同意模式；Microsoft 同意状态", "Google consent mode; Microsoft consent state"), S("bad", "占位邮箱；未哈希的 _ga", "Placeholder email; unhashed _ga"), S("na", "未见", "None seen")],
        ["Fashion Nova", S("ok", "站点事件全部带", "All site events"), S("ok", "基本齐全", "Near complete"), S("bad", "无", "None"),
         S("ok", "Google 同意模式（已同意）", "Google consent mode (granted)"), S("ok", "自有访客 id 作为 external_id", "Own visitor id as external_id"), S("ok", "Meta 收到哈希的 external_id", "Meta gets a hashed external_id")],
        ["Samsung US", S("bad", "无", "None"), S("ok", "10 个中 8 个", "8 of 10"), S("bad", "无", "None"),
         S("ok", "Meta LDU 10/10", "Meta LDU 10/10"), S("warn", "未传", "Not sent"), S("na", "未见", "None seen")],
        ["Nike", S("warn", "只有 ViewContent 带", "ViewContent only"), S("ok", "基本齐全", "Near complete"), S("bad", "无", "None"),
         S("ok", "Google 同意模式（拒绝转为同意）；Microsoft 同意状态", "Google consent mode (denied then granted); Microsoft consent state"), S("warn", "未传", "Not sent"), S("na", "未见", "None seen")],
        ["State Farm", S("bad", "无", "None"), S("warn", "4 个中 2 个", "2 of 4"), S("bad", "无", "None"),
         S("ok", "Meta LDU 2/4", "Meta LDU 2/4"), S("warn", "未传", "Not sent"), S("warn", "Google 增强转化已开启（匿名页面上为空）", "Google Enhanced Conversions switched on (empty on anonymous pages)")],
        ["Ulta Beauty", S("bad", "无", "None"), S("ok", "基本齐全", "Near complete"), S("bad", "无", "None"),
         S("ok", "Pinterest 退出类型字段", "Pinterest opt-out type field"), S("warn", "未传", "Not sent"), S("na", "未见", "None seen")],
    ],
    notes=[
        B("去重 id：8 个站点中，TikTok 在 2 个站点上全部事件都带，4 个站点完全没有；Meta 在 6 个站点上基本齐全。Samsung、State Farm、Ulta 给了 Meta 去重 id，却没有给 TikTok。",
          "Dedup id: of eight sites, TikTok has it on every event at two and on none at four; Meta has it near complete at six. Samsung, State Farm and Ulta give Meta a dedup id but not TikTok."),
        B("隐私信号：8 个站点的 TikTok 载荷都没有隐私字段，而每个站点至少有一家其他厂商收到了。Google 的同意参数在全部 15 个抓包站点上都有。",
          "Privacy signal: no TikTok payload carries a privacy field on any of the eight sites, while at least one other vendor gets one on every site. Google's consent parameters are present on all 15 captured sites."),
        B("没有 TikTok 像素的 AT&T：Meta 的 3 个请求都带 LDU，并收到哈希的 external_id；Google 增强转化已开启。可见它对其他厂商的隐私和标识配置是成熟的。",
          "AT&T, which has no TikTok pixel: all three Meta requests carry LDU and a hashed external_id, and Google Enhanced Conversions is switched on. Its privacy and identity setup for other vendors is mature."),
        B("“未见”指匿名访问的页面上没有看到，不代表登录后也没有。", "\"None seen\" refers to anonymous page views and says nothing about logged-in sessions."),
    ],
)

BENCH = dict(
    intro=B("依据截至 2026-12-23 的公开文档。先列 TikTok 已有的能力，再列差距。没有公开文档可查的写“未确认”。",
            "Based on public documentation as of 2026-12-23. What TikTok already has is listed first, then the gap. Anything without public documentation is marked unconfirmed."),
    cols=[B("能力", "Capability"), B("TikTok 现状", "TikTok today"), B("Meta", "Meta"), B("Google", "Google"), B("差距与建议方向", "Gap and direction")],
    rows=[
        [B("匹配质量评分", "Match quality score"),
         B("事件管理工具中有事件匹配质量评分，是各匹配键覆盖率的加权平均。SDK 载荷里已有逐个标识的诊断标签。", "Events Manager has an Event Match Quality score, a weighted average of match-key coverage. SDK payloads already carry a diagnostic label per identifier."),
         B("同类评分。数据集质量接口在 2026 年 9 月加入占位邮箱、占位手机号、空 IP、中继 IP 等问题类型。", "A comparable score. Its Dataset Quality API added placeholder email, placeholder phone, empty IP and relay IP issue types in September 2026."),
         B("增强转化诊断报告；标签诊断给出质量状态。", "Enhanced Conversions diagnostics report; Tag Diagnostics gives quality statuses."),
         B("评分衡量“有没有”，不判断“对不对”。本研究 3 个站点传的是无效值。方向：把值的有效性计入评分（R1）。", "The score measures presence, not validity. Three sites in this study send invalid values. Direction: count validity in the score (R1).")],
        [B("可批量读取的质量数据", "Quality data readable in bulk"),
         B("未确认。公开资料中没有找到供代理和合作伙伴批量读取质量数据的接口。", "Unconfirmed. No public interface was found that lets agencies and partners read quality data in bulk."),
         B("数据集质量接口：匹配质量、事件延迟、去重、新鲜度、多报告的转化，可按广告组拆分，面向合作伙伴和代理。", "Dataset Quality API: match quality, event delay, deduplication, freshness, additional conversions reported, with ad-set breakdowns, aimed at partners and agencies."),
         B("诊断以界面为主。", "Diagnostics are mostly in the interface."),
         B("代理和合作伙伴无法规模化监控 TikTok 的信号质量。方向：开放按像素、按事件的质量接口（R15）。", "Agencies and partners cannot monitor TikTok signal quality at scale. Direction: open a per-pixel, per-event quality interface (R15).")],
        [B("服务端接入的门槛", "Cost of the server path"),
         B("Events API 网关需要广告主或合作伙伴托管，支持自定义域名，按 event_id 或 _ttp 去重。", "The Events API Gateway must be hosted by the advertiser or a partner; it supports custom domains and deduplicates on event_id or _ttp."),
         B("2026 年 4 月推出免托管的一键转化 API；另有信号网关。", "A one-click Conversions API with no hosting shipped in April 2026; a Signals Gateway also exists."),
         B("广告主标签网关：通过内容分发网络以第一方域名加载标签，2026 年 6 月正式发布。", "Tag gateway for advertisers: serves tags first-party through a CDN, generally available since June 2026."),
         B("TikTok 没有免托管方案，也没有第一方域名加载方案。方向：评估由 TikTok 托管的方案（R15）。", "TikTok has neither a no-hosting option nor first-party serving. Direction: assess a TikTok-hosted option (R15).")],
        [B("隐私信号", "Privacy signals"),
         B("已有像素同意模式和 LDU。", "A pixel consent mode and LDU both exist."),
         B("LDU 在本研究的 3 个有像素站点和 AT&T 的请求中生效。", "LDU is live in requests on three sites with the pixel in this study, and on AT&T."),
         B("同意模式参数在全部 15 个抓包站点上都有。", "Consent-mode parameters are present on all 15 captured sites."),
         B("能力不缺，采用率是 0/8。方向：在合作伙伴模板和同意管理平台的接入指引里设为默认项（R10）。", "The capability exists; adoption is 0/8. Direction: make it the default in partner templates and consent-platform guides (R10).")],
        [B("互动类优化目标", "Engagement optimisation goal"),
         B("已有互动会话优化目标；像素自动发送对应事件。公开报道称不依赖像素的版本只在部分地区提供。", "An Engaged Session goal exists and the pixel sends the event automatically. Press reports say the variant that needs no pixel is available in selected regions only."),
         B("落地页浏览量优化。", "Landing-page-view optimisation."),
         B("分析工具中的互动会话指标。", "Engaged-session metrics in analytics."),
         B("能力不缺。方向：向只有 Pageview 的账户推广，并纠正借用 Download、Lead 的做法（R13）。", "No capability gap. Direction: promote it to Pageview-only accounts and correct the borrowing of Download and Lead (R13).")],
        [B("自动采集", "Automatic collection"),
         B("页面元数据、点击元素、表单状态，并读取 GTM 数据层。帮助中心建议受监管行业使用手动高级匹配。", "Page metadata, clicked elements, form state, and reading the GTM data layer. The help centre recommends manual Advanced Matching for regulated industries."),
         B("自动事件和页面结构化数据。", "Automatic events and page structured data."),
         B("增强型衡量。", "Enhanced measurement."),
         B("读取数据层是 TikTok 特有的，已被媒体点名。方向：受监管行业默认关闭，并在界面里列出开启了什么（R14）。", "Reading the data layer is specific to TikTok and has drawn press attention. Direction: off by default for regulated sectors, with a list of what is on (R14).")],
    ],
    notes=[
        B("Google 称标签网关带来 11% 的信号提升，指的是标签信号，不是转化。Meta 的一键方案被业内指出浏览器会把同一事件发两次。这两个数字和做法都不应直接当作 TikTok 的目标。",
          "Google's stated 11% uplift from the tag gateway refers to tag signals, not conversions. Practitioners note that Meta's one-click option has the browser send each event twice. Neither should be taken as a target for TikTok as is."),
        B("TikTok 是否已有面向合作伙伴的质量接口，需要内部确认。公开的接口文档里只找到衡量类接口。",
          "Whether TikTok already has a partner-facing quality interface needs internal confirmation. Only measurement-type interfaces were found in the public API documentation."),
    ],
)

SAMPLE = dict(
    intro=B("用公开的大样本数据检查本研究的覆盖率结论。方向一致：TikTok 像素的铺设面明显小于 Meta，差距在大广告主中收窄但没有消失。",
            "Public large-sample data was used to check this study's coverage finding. The direction agrees: the TikTok pixel is far less widely deployed than Meta's, and the gap narrows among large advertisers without closing."),
    bars=[dict(label=B("Meta 像素", "Meta Pixel"), v=2390000, hot=False), dict(label=B("TikTok 像素", "TikTok Pixel"), v=255413, hot=True),
          dict(label=B("X 广告像素", "X ads pixel"), v=253066, hot=False), dict(label=B("Reddit 像素", "Reddit Pixel"), v=38737, hot=False)],
    barcap=B("加载各家像素的网站首页数（HTTP Archive，2026 年 9 月，共 1547 万个首页）", "Homepages loading each pixel (HTTP Archive, September 2026, 15.47 million homepages)"),
    cols=[B("来源与范围", "Source and scope"), B("TikTok", "TikTok"), B("Meta", "Meta"), B("Google", "Google"), B("Meta 与 TikTok 之比", "Meta to TikTok ratio")],
    rows=[
        [B("HTTP Archive，Suff Digital 整理。2026 年 9 月，1547 万个移动端首页", "HTTP Archive via Suff Digital. September 2026, 15.47 million mobile homepages"), B("1.65%（255,413 个）", "1.65% (255,413)"), B("约 239 万个", "About 2.39 million"), "—", "9.4"],
        [B("W3Techs，全部网站，2026 年 12 月", "W3Techs, all websites, December 2026"), "0.7%", "8.2%", "—", "11.7"],
        [B("W3Techs，前 100 万且已识别分析工具的网站", "W3Techs, top 1 million sites with a known analytics tool"), "3.0%", "19.1%", "—", "6.4"],
        [B("DuckDuckGo，头部网站（BBC 2026 年 2 月引用）", "DuckDuckGo, top websites (cited by the BBC, February 2026)"), "5%", B("约 21%", "About 21%"), B("约 72%", "About 72%"), "4.2"],
        [B("Web Almanac 2025，全网页面", "Web Almanac 2025, all pages"), "—", B("Facebook 像素 16%", "Facebook Pixel 16%"), B("Google Analytics 53%", "Google Analytics 53%"), "—"],
        [B("本研究：24 个完整扫描的头部广告主站点", "This study: 24 completely scanned top-advertiser sites"), B("38%（9 个）", "38% (9)"), B("54%（13 个）", "54% (13)"), B("62%（15 个）", "62% (15)"), "1.4"],
    ],
    notes=[
        B("TikTok 像素一年增长 15.5%（从 221,176 到 255,413 个首页），增长从 2025 年 8 月开始，2026 年 9 月首次超过 X。",
          "The TikTok pixel grew 15.5% in a year (221,176 to 255,413 homepages); growth began in August 2025 and it passed X for the first time in September 2026."),
        B("各来源的口径不同（首页、全部页面、头部网站），不能相互加总，只用来比较方向和量级。",
          "The sources use different bases (homepages, all pages, top sites); they cannot be combined and are used only for direction and magnitude."),
        B("Web Almanac 指出，服务端追踪和域名伪装让浏览器端的统计成为下限。这与本研究的局限相同。",
          "The Web Almanac notes that server-side tracking and CNAME cloaking make client-side counts a lower bound. The same limit applies to this study."),
    ],
)

LANDING = dict(
    intro=B("上一版以首页为主。这次用 urlscan.io 的公开扫描，把范围扩大到每个品牌主域名下过去 365 天被扫描过的所有子域名和页面，看其中有多少次请求了 TikTok。",
            "The previous version was homepage-led. This time public urlscan.io scans were used to cover every subdomain and page scanned under each brand's domain in the last 365 days, counting how many requested TikTok."),
    cols=[B("品牌", "Brand"), B("扫描次数", "Scans"), B("请求了 TikTok", "Requested TikTok"), B("出现在哪些页面，或扫描覆盖了哪些页面", "Where it appears, or which pages the scans covered")],
    rows=[
        ["DoorDash (#25)", "229", S("ok", "136（59%）", "136 (59%)"), B("前 100 条中 97 条是商家招募落地页（merchants 子域名），带投放参数。消费者首页不是像素所在的位置。", "97 of the first 100 are the merchant-acquisition landing page (merchants subdomain) with campaign parameters. The consumer homepage is not where the pixel sits.")],
        ["Ulta Beauty (#12)", "10", S("ok", "6（60%）", "6 (60%)"), B("首页。", "Homepage.")],
        ["Adobe (#5)", "3,538", S("ok", "672（19%）", "672 (19%)"), B("主站首页、帮助中心、作品集、开发者站、企业站都有。我们自己的首页抓包没有抓到。", "Main homepage, help centre, portfolio, developer and business sites. Our own homepage capture did not see it.")],
        ["Disney+ (#8)", "78", S("ok", "11（14%）", "11 (14%)"), B("首页 9 次，登录页 2 次。", "Homepage 9, login page 2.")],
        ["Samsung (#23)", "715", S("ok", "90（13%）", "90 (13%)"), B("美国企业业务页 33 次，美国站 11 次，加拿大站 8 次，在线商店子域名 10 次。", "US business pages 33, US site 11, Canada site 8, shop subdomain 10.")],
        ["McDonald's (#24)", "44", S("warn", "2（5%）", "2 (5%)"), B("只在澳大利亚站。", "Australian site only.")],
        ["Uber", "505", S("warn", "6（1%）", "6 (1%)"), B("Uber Eats 登录流程 3 次，叫车页 1 次，代购业务页 1 次，巴西企业页 1 次。美国首页没有。", "Uber Eats sign-in flow 3, ride pickup page 1, shop-and-pay page 1, Brazil business page 1. Not on the US homepage.")],
        ["Amazon (#1)", "6,602", S("warn", "9（0.1%）", "9 (0.1%)"), B("带达人联盟标签的商品页 7 次，验证页 2 次。", "Product pages with creator affiliate tags 7, a checkpoint page 2.")],
        ["Walmart (#2)", "205", S("bad", "0", "0"), B("前 100 条：首页 44，被拦截页 15，商品和品类页约 20，账户页 7。", "First 100: homepage 44, blocked page 15, product and category pages about 20, account pages 7.")],
        ["Target (#4)", "161", S("bad", "0", "0"), B("前 100 条：首页 27，商品页 24，品类页 10，帮助页 9，登录页 6。", "First 100: homepage 27, product pages 24, category pages 10, help 9, login 6.")],
        ["Verizon (#17)", "155", S("bad", "0", "0"), B("首页和登录页为主，企业业务页 8。", "Mostly homepage and login; business pages 8.")],
        ["Capital One (#18)", "146", S("bad", "0", "0"), B("首页 66，信用卡页 5。", "Homepage 66, credit-card pages 5.")],
        ["Allstate (#6)", "119", S("bad", "0", "0"), B("多数是代理人页面（agents 子域名），主站只有 7 条。", "Mostly agent pages (agents subdomain); only 7 on the main site.")],
        [B("Vinted、Liberty Mutual、Lego、Supercell、H-E-B、Dollar Tree", "Vinted, Liberty Mutual, Lego, Supercell, H-E-B, Dollar Tree"), "58, 47, 40, 36, 9, 4", S("bad", "0", "0"), B("以首页为主，样本少。", "Mostly homepages; small samples.")],
        [B("AT&T、Apple、State Farm、Keytruda", "AT&T, Apple, State Farm, Keytruda"), "—", S("na", "无数据", "No data"), B("urlscan 的公开搜索不返回这些域名的扫描。这是没有数据，不是没有 TikTok。", "urlscan's public search returns no scans for these domains. This is missing data, not absence of TikTok.")],
    ],
    notes=[
        B("Target 和 Walmart 的结论因此更稳：不只首页，被扫描到的商品页和品类页上也没有 TikTok。", "This firms up the Target and Walmart finding: no TikTok on the scanned product and category pages either, not just the homepage."),
        B("DoorDash、Uber、Amazon 说明“首页没有像素”不等于“全站没有”。像素放在商家招募、注册登录或带联盟标签的商品页上，只看首页会漏掉。", "DoorDash, Uber and Amazon show that no pixel on the homepage does not mean none on the site. The pixel sits on merchant acquisition, sign-in or affiliate-tagged product pages, which a homepage check misses."),
        B("真实的 TikTok 广告落地页（网址里带 ttclid）：过去 365 天有 106 次扫描，其中 24 次（23%）请求了 TikTok，82 次没有。这批样本以长尾和可疑域名为主（urlscan 是安全工具，被提交的多是可疑链接），不能代表头部广告主，只说明有相当比例的落地页完全没有像素。", "Real TikTok ad landing pages (ttclid in the address): 106 scans in the last 365 days, of which 24 (23%) requested TikTok and 82 did not. The sample is dominated by long-tail and suspicious domains (urlscan is a security tool and people submit suspicious links), so it does not represent top advertisers; it only shows that a sizeable share of landing pages have no pixel at all."),
        B("其中一条是 Amazon 的商品页，网址带 Amazon 自己的 TikTok 联盟标签和购物广告来源参数。Amazon 用自有的标签和网址参数归因 TikTok 广告。", "One of them is an Amazon product page whose address carries Amazon's own TikTok associate tag and a shopping-ads source parameter. Amazon attributes TikTok ads with its own tags and URL parameters."),
        B("局限：urlscan 是便利样本，扫描来自多个国家，不与同意弹窗交互，单次扫描的事件明细需要登录才能读取，所以这里只有“是否请求过 TikTok”。", "Limits: urlscan is a convenience sample, scans come from many countries and do not interact with consent banners, and per-scan event detail needs a login, so only whether TikTok was requested is known."),
    ],
)

SIZING = dict(
    intro=B("没有任何账户的花费或投放数据，AdCurrent 的榜单只给排名不给金额。所以这里不给出单个账户的金额，只给三样东西：每 1000 万美元受影响花费对应的量级、一个需要相信什么才成立的情景表、按顺序排列的账户清单。所有数字是情景算术，不是预测。",
            "There is no spend or delivery data for any account, and AdCurrent's list gives ranks without amounts. So no per-account dollar figure is given here. Three things are: the magnitude per $10 million of affected spend, a what-you-need-to-believe scenario table, and an ordered account list. Every number is scenario arithmetic, not a forecast."),
    pcols=[B("问题类型", "Problem type"), B("样本中的账户", "Accounts in the sample"), B("转化成本的情景区间", "Scenario range for cost per conversion"),
           B("每 1000 万美元受影响花费", "Per $10M of affected spend"), B("用哪个内部数字替换假设", "Internal number that replaces the assumption")],
    prows=[
        [B("标识值无效（R1）", "Invalid identifier values (R1)"), "Sephora, Gymshark, Crocs", B("改善 0.5% 到 8%", "0.5% to 8% better"), B("5 万到 80 万美元", "$50K to $800K"),
         B("各匹配键的有效率；修复前后的匹配率", "Validity rate per match key; match rate before and after the fix")],
        [B("两条通道无法去重、服务端事件质量（R4、R11）", "No dedup across paths; server event quality (R4, R11)"), "Gymshark, Samsung, State Farm, Ulta", B("改善 0 到 4%", "0 to 4% better"), B("0 到 40 万美元", "$0 to $400K"),
         B("按来源拆分的事件数、去重率、服务端事件带 ttclid 或 _ttp 的比例", "Events by source, dedup rate, share of server events with ttclid or _ttp")],
        [B("事件比 Meta 少（R5）", "Fewer events than Meta (R5)"), "Sephora, Samsung, State Farm, Ulta", B("改善 0 到 2%", "0 to 2% better"), B("0 到 20 万美元", "$0 to $200K"),
         B("各标准事件的日均量，与 Meta 同名事件对比", "Daily volume per standard event against Meta's equivalents")],
        [B("只有像素，没有服务端通道（R15）", "Pixel only, no server path (R15)"), B("Ulta；Sephora、Nike、State Farm 待核实", "Ulta; Sephora, Nike, State Farm to verify"), B("平台公布的平均值：改善 15%", "Platform-published average: 15% better"), B("约 150 万美元", "About $1.5M"),
         B("只用像素的账户占比和花费占比", "Share of accounts and of spend that is pixel-only")],
        [B("完全没有网页信号（R7、R12）", "No web signal at all (R7, R12)"), "AT&T, Verizon, Liberty Mutual, Capital One, Target, Walmart", B("不适用。先要确认是否已有服务端回传", "Not applicable until server-side reporting is confirmed or ruled out"), B("无法估算", "Cannot be estimated"),
         B("这些账户的花费中转化目标的占比；是否已有 Events API 事件", "Share of these accounts' spend on conversion objectives; whether Events API events exist")],
        [B("隐私信号没有给 TikTok（R10、R14）", "Privacy signals not sent to TikTok (R10, R14)"), "Sephora, Samsung, State Farm, AT&T", B("不作用于转化成本。价值在于不被移除", "No effect on cost per conversion. The value is not being removed"), B("对应这些账户的全部网页信号", "All web signal from these accounts"),
         B("带 LDU 的事件占比；因合规要求下线像素的账户数", "Share of events with LDU; accounts that removed the pixel for compliance reasons")],
    ],
    assump=[
        B("换算方式：转化成本改善 x%，等于同样的转化量少花 x% 的预算，所以量级等于受影响花费乘以 x%。这是广告主一侧的效率价值，不是 TikTok 的收入。",
          "Conversion: a cost per conversion x% better means the same conversions for x% less budget, so the magnitude is affected spend times x%. This is efficiency value on the advertiser's side, not TikTok revenue."),
        B("单个账户的参照：MediaRadar 称 2024 年美国前 10 大 TikTok 广告主每家至少花费 4500 万美元。假设其中 30% 是以网页转化为目标的花费（1350 万美元），标识修复对应约 7 万到 108 万美元一年，从只用像素转为双通道对应约 200 万美元。30% 是假设。",
          "Per-account reference: MediaRadar reports each of the top 10 US TikTok advertisers spent at least $45 million in 2024. If 30% of that optimises to web conversions ($13.5 million), the identifier fix corresponds to about $70K to $1.08M a year, and moving from pixel-only to both paths to about $2M. The 30% is an assumption."),
    ],
    gcols=[B("情景", "Scenario"), B("以网页转化为目标的花费占比", "Share of spend optimising to web conversions"), B("其中标识有问题的占比", "Of which with identifier defects"),
           B("转化成本改善", "Cost-per-conversion gain"), B("对应的效率价值", "Efficiency value")],
    grows=[
        [B("低", "Low"), "20%", "10%", "0.5%", B("约 170 万美元", "About $1.7M")],
        [B("中", "Base"), "30%", "25%", "3%", B("约 3800 万美元", "About $38M")],
        [B("高", "High"), "40%", "50%", "8%", B("约 2.7 亿美元", "About $272M")],
    ],
    gnote=B("基数为 eMarketer 预测的 2026 年 TikTok 美国广告收入 170 亿美元。三列比例全部是假设，没有公开数据支持。高低相差 160 倍，说明在拿到内部数据之前这个数字不能用来做决策。能把区间收窄的两个内部数字是：网页转化目标的花费占比，以及标识有效率低于某个阈值的账户的花费占比。",
            "The base is eMarketer's forecast of $17 billion in TikTok US ad revenue for 2026. All three ratios are assumptions with no public data behind them. Low and high differ by a factor of 160, which means the figure cannot support a decision before internal data is available. Two internal numbers would narrow it: the share of spend optimising to web conversions, and the share of spend on accounts whose identifier validity is below a set threshold."),
    acols=[B("顺序", "Order"), B("账户", "Account"), B("现状", "Status"), B("主要问题", "Main problem"), B("为什么排在这里", "Why here"), B("第一步", "First step")],
    arows=[
        ["1", "Gymshark", B("像素加服务端（强）", "Pixel plus server path (strong)"), B("占位邮箱、去重 id 为空、同意时序丢事件", "Placeholder email, empty dedup id, events lost to consent timing"),
         B("缺陷已测到，修复量小，最适合做对照实验", "Defects measured, fixes small, best suited to a controlled test"), B("导出两条通道的事件数和去重率；去掉占位邮箱，补去重 id", "Export events and dedup rate by path; drop the placeholder email and add a dedup id")],
        ["2", "Sephora", B("像素", "Pixel"), B("空值哈希、搜索和购物车没有事件、没有 LDU", "Empty-value hash, no search or cart events, no LDU"),
         B("缺陷已测到；2022 年有过 GPC 处罚，合规动机强", "Defects measured; a 2022 GPC penalty gives a strong compliance motive"), B("修正 identify 调用；补事件；LDU 与 Meta 对齐", "Fix the identify call; add events; align LDU with Meta")],
        ["3", "Crocs", B("像素加 Tealium（较可能）", "Pixel plus Tealium (likely)"), B("标识为空对象；SDK 读取数据层", "Identifier is an empty object; SDK reads the data layer"),
         B("TikTok Shop 头部卖家；修复可复制到其他 Tealium 客户", "A top TikTok Shop seller; the fix carries over to other Tealium customers"), B("把已给 Meta 的 uuid 传给 TikTok；核对 Tealium 连接器", "Pass TikTok the uuid already given to Meta; check the Tealium connector")],
        ["4", "Samsung (#23)", B("同意后才有像素，加 Tealium", "Pixel after consent, plus Tealium"), B("浏览器端只有 Pageview，没有去重 id；规则 12 月 31 日到期", "Pageview only in the browser, no dedup id; rule expires on 31 December"),
         B("前 25 名中已有像素的账户", "A top-25 account that already has the pixel"), B("确认规则续期；核对服务端事件和去重", "Confirm the rule is renewed; check server events and dedup")],
        ["5", "State Farm (#20)", B("像素", "Pixel"), B("只有 Pageview；LDU 只给了 Meta", "Pageview only; LDU sent to Meta only"),
         B("金融保险类唯一有像素的头部账户，可做受监管行业的样板", "The only top finance and insurance account with the pixel; a template for regulated sectors"), B("报价流程事件、手动匹配、LDU", "Quote-flow events, manual matching, LDU")],
        ["6", "Ulta Beauty (#12)", B("像素", "Pixel"), B("只见 Pageview，没有去重 id", "Pageview only seen, no dedup id"), B("漏斗没有测过", "Funnel not tested"), B("补测商品页到结账", "Test product page through checkout")],
        ["7", "Adobe (#5)", B("仅第三方扫描见到", "Third-party scans only"), B("状态待核实", "Status to verify"), B("前 5 名；19% 的公开扫描有 TikTok", "Top 5; 19% of public scans show TikTok"), B("在账户内确认像素和事件", "Confirm pixel and events in the account")],
        ["8", "AT&T (#10)", B("无像素；自有端点有 ttclid 字段", "No pixel; own endpoint has a ttclid field"), B("没有网页信号，或纯服务端", "No web signal, or server-only"),
         B("对 Meta 的隐私和标识配置成熟，说明不是能力问题", "Its privacy and identity setup for Meta is mature, so capability is not the issue"), B("确认是否有 Events API；提供受监管行业方案", "Confirm whether the Events API is used; offer the regulated-sector setup")],
        ["9", B("Liberty Mutual (#3)、Verizon (#17)、Capital One (#18)", "Liberty Mutual (#3), Verizon (#17), Capital One (#18)"), B("无像素，所有被扫描页面都是 0", "No pixel; zero on every scanned page"), B("没有网页信号", "No web signal"),
         B("行业合规顾虑，周期长", "Sector compliance concerns; a long cycle"), B("给法务的书面说明；以 State Farm 为参照", "A written brief for legal; State Farm as the reference")],
        ["10", B("DoorDash (#25)、Uber", "DoorDash (#25), Uber"), B("像素在商家招募页和登录流程", "Pixel on merchant-acquisition and sign-in pages"), B("以应用为主", "App-first"),
         B("网页像素只覆盖一小部分业务", "The web pixel covers a small part of the business"), B("核对应用事件即可", "Check app events only")],
        ["11", B("Amazon (#1)、Walmart (#2)、Target (#4)", "Amazon (#1), Walmart (#2), Target (#4)"), B("无像素；Amazon 用自有标签归因", "No pixel; Amazon attributes with its own tags"), B("自有闭环", "Closed loop"),
         B("不会装第三方像素", "Will not install a third-party pixel"), B("不作为像素工作的对象", "Not a target for pixel work")],
    ],
    notes=[
        B("排序依据是证据强度和修复难度，不是花费。前三个账户不在前 25 名，但缺陷已经测到，最快能拿到对照结果。", "The order reflects strength of evidence and ease of fix, not spend. The first three accounts are outside the top 25, but their defects are measured and they give the fastest controlled result."),
    ],
)

ASKS = [
    dict(t=B("产品与诊断：让匹配质量评分判断值是否有效，并向合作伙伴开放", "Product and diagnostics: make the match-quality score judge validity, and open it to partners"),
         d=B("把占位邮箱、空值哈希、未哈希的 cookie 计入评分；提供可批量读取的质量接口；评估免托管的服务端方案。", "Count placeholder emails, empty-value hashes and unhashed cookies in the score; provide a quality interface readable in bulk; assess a server path that needs no hosting."),
         recs="R1, R4, R11, R15"),
    dict(t=B("合作伙伴默认值：把去重 id 和隐私设置做成模板默认项", "Partner defaults: make the dedup id and privacy settings template defaults"),
         d=B("GTM、Tealium、mParticle、Shopify 模板默认生成去重 id；同意模式和 LDU 与 Meta 的设置并排；受监管行业默认关闭自动采集。", "GTM, Tealium, mParticle and Shopify templates generate a dedup id by default; consent mode and LDU sit beside Meta's settings; automatic collection is off by default for regulated sectors."),
         recs="R2, R4, R10, R12, R14"),
    dict(t=B("内部数据与试点：批准调取 12 个账户的数据并做 3 个对照试点", "Internal data and pilots: approve a data pull for 12 accounts and three controlled pilots"),
         d=B("本报告的服务端判断、影响估算和规模测算都是推断。事件管理工具里的数据可以在两周内把它们变成事实。", "The server-path levels, impact estimates and sizing in this report are all inferences. Events Manager data can turn them into facts within two weeks."),
         recs="R3, R7, R11"),
]

PILOT = [
    dict(t=B("第 0 到 2 周：核对内部数据", "Weeks 0 to 2: check internal data"),
         d=B("12 个账户：按来源拆分的事件数、去重率、各匹配键的覆盖率和有效率、匹配质量评分、带 LDU 的事件占比。", "Twelve accounts: events by source, dedup rate, coverage and validity per match key, match-quality score, share of events with LDU.")),
    dict(t=B("第 2 到 4 周：3 个试点账户完成修复", "Weeks 2 to 4: fixes on three pilot accounts"),
         d=B("候选：Gymshark、Sephora、Crocs。修标识、补去重 id、加隐私字段。", "Candidates: Gymshark, Sephora, Crocs. Fix identifiers, add the dedup id, add privacy fields.")),
    dict(t=B("第 4 到 8 周：拆分对照测试", "Weeks 4 to 8: split test"),
         d=B("指标：匹配率、去重率、归因转化数、转化成本。先定判定标准：转化成本的改善达到情景区间的下限。", "Metrics: match rate, dedup rate, attributed conversions, cost per conversion. Set the pass criterion first: the gain reaches the lower bound of the scenario range.")),
    dict(t=B("第 8 到 10 周：复盘并决定是否产品化", "Weeks 8 to 10: readout and product decision"),
         d=B("决定是否把修复做进合作伙伴模板和诊断规则，并用实测值替换本报告的情景区间。", "Decide whether to build the fixes into partner templates and diagnostic rules, and replace this report's scenario ranges with measured values.")),
]

DEEP = dict(corrections=CORRECTIONS, sdk=SDK, parity=PARITY, bench=BENCH, sample=SAMPLE, landing=LANDING, sizing=SIZING, asks=ASKS, pilot=PILOT)

R13 = dict(id="R13", pri="P3", owners=["account", "diag"],
           t=B("用好已有的互动会话信号", "Put the existing Engaged Session signal to work"),
           problem=B("浏览器端只有 Pageview 的广告主没有深层网页事件可供优化。TikTok 已有互动会话优化目标，像素也自动发送对应事件，但仍有广告主借用 Download、Lead 来表示互动。",
                     "Advertisers with Pageview only in the browser have no deeper web event to optimise for. TikTok already has an Engaged Session goal and the pixel sends the event automatically, yet some advertisers still borrow Download or Lead to stand for engagement."),
           evidence=B("8 个站点的像素都自动发送 EngagedSession 和 LandingPageView。Crocs 把停留信号映射为 Download；Sephora 把品类浏览映射为 Lead（原因是推断）。State Farm、Ulta、Samsung 浏览器端只有 Pageview。",
                      "The pixel sends EngagedSession and LandingPageView automatically on all eight sites. Crocs maps an engagement signal to Download; Sephora maps category views to Lead (the reason is an inference). State Farm, Ulta and Samsung send Pageview only in the browser."),
           ev=["N", "F", "T", "I"],
           actions=[B("客户：向只有 Pageview 的账户介绍互动会话目标，作为深层事件接入之前的过渡。", "Accounts: introduce the Engaged Session goal to Pageview-only accounts as a bridge until deeper events are connected."),
                    B("诊断：标出发生在没有下载、没有表单的页面上的 Download 和 Lead，并提示改用互动会话。", "Diagnostics: flag Download and Lead fired on pages with no download or form, and suggest Engaged Session instead."),
                    B("核实不依赖像素的互动会话版本在美国是否可用。公开报道称它只在部分地区提供。", "Verify whether the Engaged Session variant that needs no pixel is available in the US. Press reports say it is offered in selected regions only.")])
R14 = dict(id="R14", pri="P2", owners=["sdk", "partner", "account"],
           t=B("对受监管行业收紧自动采集的默认范围，并说明采集了什么", "Narrow default automatic collection for regulated sectors, and disclose what is collected"),
           problem=B("像素默认自动采集页面元数据、点击元素的文字和表单状态，并读取站点的 GTM 数据层。多数广告主不清楚这个范围。媒体和研究机构已就此点名报道，这会加重金融、医药、电信广告主的顾虑。",
                     "By default the pixel collects page metadata, the text of clicked elements and form state, and reads the site's GTM data layer. Most advertisers are unaware of this scope. Press and researchers have reported on it by name, which adds to the concerns of finance, pharma and telecom advertisers."),
           evidence=B("Crocs 7 次加载都上报读到了数据层里的 transaction_id。Sephora、Gymshark 的点击事件带元素文字和路径。State Farm（保险）有表单检测。Disconnect 和 BBC 在 2026 年 2 月做了报道。TikTok 帮助中心建议受监管行业使用手动高级匹配。",
                      "All 7 Crocs loads report reading transaction_id from the data layer. Click events on Sephora and Gymshark carry element text and path. State Farm (insurance) shows form detection. Disconnect and the BBC reported on this in February 2026. TikTok's help centre recommends manual Advanced Matching for regulated industries."),
           ev=["N", "T"],
           actions=[B("产品：按行业设默认值。金融、医药、电信类账户默认关闭数据层读取、点击文字采集和自动高级匹配。", "Product: set defaults by sector. For finance, pharma and telecom accounts, data-layer reading, click-text capture and automatic Advanced Matching are off by default."),
                    B("产品：在事件管理工具里列出每个像素当前开启的自动采集项，可以逐项关闭。", "Product: list in Events Manager which automatic collection items are on for each pixel, each with its own switch."),
                    B("客户：把这份清单放进给广告主法务的说明材料（见 R12）。", "Accounts: include that list in the brief for advertiser legal teams (see R12).")])
R15 = dict(id="R15", pri="P2", owners=["sdk", "partner", "diag"],
           t=B("降低服务端接入的成本，并把质量数据开放给合作伙伴", "Lower the cost of the server path and open quality data to partners"),
           problem=B("Events API 网关需要广告主或合作伙伴自己托管。匹配质量评分只能在界面里按账户查看，没有确认到可供代理和合作伙伴批量读取的接口。Meta 在 2026 年推出了免托管的一键方案和可批量读取的质量接口，Google 提供以第一方域名加载标签的方案。",
                     "The Events API Gateway must be hosted by the advertiser or a partner. The match-quality score is viewed per account in the interface, and no interface for agencies and partners to read it in bulk was confirmed. In 2026 Meta shipped a one-click option with no hosting and a quality interface readable in bulk, and Google offers first-party tag serving."),
           evidence=B("Samsung 在自有子域名上部署了 Meta 的转化 API 网关，没有看到 TikTok 的对应部署。Crocs、Ulta（Tealium）和 Fashion Nova（Blotout）的像素载荷带合作伙伴标记，说明可以按合作伙伴汇总质量。",
                      "Samsung runs Meta's Conversions API Gateway on its own subdomain; no TikTok equivalent was seen. Pixel payloads on Crocs and Ulta (Tealium) and Fashion Nova (Blotout) carry a partner marker, so quality can be aggregated by partner."),
           ev=["N", "T", "I"],
           actions=[B("产品：评估由 TikTok 托管、广告主只做授权的服务端方案。", "Product: assess a server path hosted by TikTok that the advertiser only authorises."),
                    B("产品：提供按像素、按事件的质量接口（匹配键有效率、去重率、事件延迟），供代理和合作伙伴批量监控。", "Product: provide a per-pixel, per-event quality interface (match-key validity, dedup rate, event delay) for agencies and partners to monitor in bulk."),
                    B("集成：按合作伙伴标记统计接入质量，从 Tealium、Blotout、mParticle 的模板入手修复。", "Integrations: aggregate integration quality by partner marker and fix it in the Tealium, Blotout and mParticle templates first.")])

IMPACT_NEW = {
    "R13": dict(conf="low", mech=B("优化目标。让没有转化事件的广告主从点击优化升级到访问质量优化。", "Optimisation goal. Moves advertisers with no conversion event from click optimisation to visit-quality optimisation."),
                exposure=B("State Farm、Ulta、Samsung（浏览器端只有 Pageview）；没有像素的头部广告主。", "State Farm, Ulta, Samsung (Pageview only in the browser); top spenders with no pixel."),
                est=B("无法量化。它改善的是流量质量，不是转化成本。", "Cannot be quantified. It improves traffic quality, not cost per conversion."),
                validate=B("在一个只有 Pageview 的账户上，对流量目标和互动会话目标做拆分测试，比较停留和跳出。", "On one Pageview-only account, split-test the traffic goal against the Engaged Session goal and compare dwell and bounce.")),
    "R14": dict(conf="medium", mech=B("不作用于出价。降低广告主移除像素或拒绝安装的风险。", "No effect on bidding. Lowers the risk that advertisers remove the pixel or decline to install it."),
                exposure=B("State Farm；没有像素的 AT&T、Verizon、Liberty Mutual、Capital One。", "State Farm; AT&T, Verizon, Liberty Mutual and Capital One, which have no pixel."),
                est=B("无法用转化成本量化。价值在于保住并争取受监管行业的网页信号。", "Cannot be expressed as cost per conversion. The value is keeping and winning web signal from regulated sectors."),
                validate=B("访谈 3 到 5 家受监管行业广告主的法务和营销技术负责人，确认自动采集是否是不装像素的原因之一。", "Interview legal and marketing-technology leads at three to five regulated-sector advertisers to confirm whether automatic collection is one reason for having no pixel.")),
    "R15": dict(conf="medium", mech=B("采集与匹配。让更多广告主从只用像素变成像素加 Events API。", "Capture and matching. Moves more advertisers from pixel-only to pixel plus Events API."),
                exposure=B("只见浏览器像素、没有服务端旁证的站点：Ulta；Sephora、Nike、State Farm 的判断为“可能”。", "Sites with a browser pixel and no server-path evidence: Ulta; Sephora, Nike and State Farm are rated possible."),
                est=B("对从只用像素转为双通道的广告主，可参照平台公布的平均值：事件多 19%，转化成本改善 15%。这是跨广告主的平均值，不是对任何一个站点的预测。", "For advertisers moving from pixel-only to both paths, the platform-published average applies: 19% more events and 15% better cost per conversion. It is a cross-advertiser average, not a forecast for any one site."),
                validate=B("统计只用像素的账户占比和花费占比；选一个合作伙伴模板做前后对比。", "Measure the share of accounts and of spend that is pixel-only; run a before-and-after comparison on one partner template.")),
}

FINDING_APPEND = {
    0: B(" 全网口径也是同一方向：HTTP Archive 在 2026 年 9 月抓取的 1547 万个首页中，TikTok 像素占 1.65%，Meta 像素是它的 9.4 倍。Adobe 在我们的抓包中未见像素，但 19% 的第三方扫描见到了。",
         " Web-wide data points the same way: of 15.47 million homepages crawled by HTTP Archive in September 2026, 1.65% load the TikTok pixel and Meta's pixel is on 9.4 times as many. Adobe showed no pixel in our capture, but 19% of third-party scans did."),
    1: B(" 把范围从首页扩大到过去一年被公开扫描的所有页面后，Walmart（205 次）、Target（161 次）、Verizon（155 次）、Capital One（146 次）仍然是 0 次。DoorDash 的像素在商家招募页，Uber 的在登录流程，Amazon 的在少量商品页。",
         " Widening from the homepage to every page publicly scanned in the last year, Walmart (205 scans), Target (161), Verizon (155) and Capital One (146) still show zero. DoorDash's pixel sits on merchant-acquisition pages, Uber's in the sign-in flow and Amazon's on a few product pages."),
    2: B(" TikTok 的 SDK 在载荷里给每个标识打了诊断标签，Gymshark 的占位邮箱被标为有效。",
         " TikTok's SDK labels every identifier in the payload, and it labels Gymshark's placeholder email as valid."),
}
FINDING_REPLACE = {
    6: B("逐条核对请求后，Meta 在 Sephora（9/9）、Samsung（10/10）、State Farm（2/4）以及没有 TikTok 像素的 AT&T（3/3）收到了有限数据使用（LDU）标记；Crocs 只在容器里有 LDU 逻辑，请求里没有带。8 个有像素的站点上，TikTok 的载荷都没有任何隐私字段，而每个站点至少有一家其他厂商收到了隐私信号。5 个深度站点没有一个使用像素的同意模式；Gymshark 和 Samsung 用整体拦截的方式处理同意，Gymshark 对 TikTok 比对 Meta 更严。加州监管机构在 2026 年 11 月明确，退出请求也必须阻止服务端传输；2027 年起浏览器必须提供退出信号的设置。",
         "Checked request by request, Meta receives the Limited Data Use (LDU) flag on Sephora (9/9), Samsung (10/10), State Farm (2/4) and on AT&T (3/3), which has no TikTok pixel; Crocs has LDU logic in its container only and none on the wire. On the eight sites with the pixel no TikTok payload carries any privacy field, while at least one other vendor receives a privacy signal on every site. None of the five deep-dive sites uses the pixel's consent mode; Gymshark and Samsung handle consent by blocking the tag outright, and Gymshark is stricter for TikTok than for Meta. In November 2026 California's regulator made clear that an opt-out must also stop server-side transfers, and from 2027 browsers must offer an opt-out signal setting."),
}
FINDINGS_NEW = [
    dict(t=B("像素自动采集的范围比多数广告主以为的大", "The pixel collects more automatically than most advertisers assume"),
         d=B("8 个站点的像素都自动发送落地页浏览和互动会话事件；6 个站点上报页面的结构化数据；Sephora 和 Gymshark 的点击事件带元素文字和路径；在 Crocs 上 SDK 读取了站点的 GTM 数据层。Meta 也有自动采集，读取数据层是 TikTok 特有的。Disconnect 和 BBC 在 2026 年 2 月就此做了报道。对受监管行业的广告主，这是一个具体的顾虑。",
             "On all eight sites the pixel sends landing-page-view and engaged-session events automatically; on six it reports the page's structured data; click events on Sephora and Gymshark carry element text and path; on Crocs the SDK read the site's GTM data layer. Meta collects automatically too, but reading the data layer is specific to TikTok. Disconnect and the BBC reported on it in February 2026. For regulated-sector advertisers this is a concrete concern."),
         ev=["N", "T"]),
    dict(t=B("TikTok 的工具基本齐全，差距在有效性校验、默认值和采用率", "TikTok's toolset is largely complete; the gaps are validity checks, defaults and adoption"),
         d=B("TikTok 已有事件匹配质量评分、诊断页、Events API 网关、像素同意模式、LDU 和互动会话优化目标。对照 Meta 和 Google，差距有三处：评分衡量字段覆盖率，不判断值是否有效；服务端方案需要自行托管，而 Meta 已有免托管方案；隐私设置在合作伙伴模板里不是默认项，8 个站点没有一个启用，Meta 的 LDU 却在其中 3 个站点上生效。",
             "TikTok already has an Event Match Quality score, a diagnostics page, an Events API Gateway, a pixel consent mode, LDU and an Engaged Session goal. Against Meta and Google there are three gaps: the score measures field coverage, not whether values are valid; the server path must be self-hosted, while Meta has a no-hosting option; and privacy settings are not defaults in partner templates, so none of the eight sites uses them while Meta's LDU is live on three of those sites."),
         ev=["T", "N"]),
]

CASE_ISSUES = {
    "gymshark": [i("SDK 的诊断标签把占位邮箱判为 valid，同时标出域名拼写错误并给出修正建议。SDK 收到的是明文邮箱，由它自行哈希（14 个载荷）。", "The SDK's diagnostic label rates the placeholder email valid while flagging a domain typo and suggesting corrections. The SDK received the email in plain text and hashed it itself (14 payloads).", "N")],
    "crocs": [i("SDK 读取了站点的 GTM 数据层：7 次加载都上报检测到数据层里的 transaction_id。", "The SDK read the site's GTM data layer: all 7 loads report detecting transaction_id in it.", "N"),
              i("容器里有 Meta 的 LDU 逻辑，但 14 个 Meta 请求都没有带 LDU。上一版写“已设置”不准确。", "The container has LDU logic for Meta, but none of the 14 Meta requests carried LDU. The previous version's \"set\" was inaccurate.", "N")],
    "sephora": [i("Meta 的 9 个请求都带 LDU，TikTok 的载荷没有任何隐私字段。", "All 9 Meta requests carry LDU; TikTok payloads carry no privacy field.", "N"),
                i("SDK 自动采集点击，带元素的文字、目标地址和路径。", "The SDK captures clicks automatically, with element text, destination and path.", "N")],
    "samsung": [i("Meta 的 10 个请求都带 LDU，其中 8 个带去重 id。TikTok 既没有隐私字段也没有去重 id。", "All 10 Meta requests carry LDU and 8 carry a dedup id. TikTok gets neither a privacy field nor a dedup id.", "N")],
    "statefarm": [i("Meta 的 4 个请求中 2 个带 LDU 和去重 id，TikTok 都没有。Google 增强转化已开启。SDK 有表单可见检测。", "Two of 4 Meta requests carry LDU and a dedup id; TikTok gets neither. Google Enhanced Conversions is switched on. The SDK shows form-visibility detection.", "N")],
    "ulta": [i("Meta 的去重 id 基本齐全，TikTok 没有。Pinterest 收到退出类型字段，TikTok 没有隐私字段。", "Meta's dedup id is near complete; TikTok has none. Pinterest receives an opt-out type field; TikTok gets no privacy field.", "N")],
    "att": [i("Meta 的 3 个请求都带 LDU 和哈希的 external_id；Google 增强转化已开启。它对其他厂商的隐私和标识配置是成熟的。", "All 3 Meta requests carry LDU and a hashed external_id; Google Enhanced Conversions is switched on. Its privacy and identity setup for other vendors is mature.", "N")],
    "uber": [i("过去一年 505 次公开扫描中 6 次请求了 TikTok：Uber Eats 登录流程 3 次，叫车页、代购业务页、巴西企业页各 1 次。", "Six of 505 public scans in the last year requested TikTok: the Uber Eats sign-in flow 3, and a ride pickup page, a shop-and-pay page and a Brazil business page once each.", "T")],
    "amazon": [i("过去一年 6602 次公开扫描中 9 次请求了 TikTok，在带达人联盟标签的商品页和验证页上。一个 TikTok 广告落地页用 Amazon 自己的联盟标签归因。", "Nine of 6,602 public scans in the last year requested TikTok, on product pages with creator affiliate tags and a checkpoint page. One TikTok ad landing page is attributed with Amazon's own associate tag.", "T")],
    "walmart": [i("过去一年 205 次公开扫描（含商品页和品类页）都没有 TikTok 请求。", "None of 205 public scans in the last year (product and category pages included) requested TikTok.", "T")],
}
CASE_GOOD = {
    "crocs": [i("站点事件全部带去重 id；像素载荷带 Tealium 的合作伙伴标记。", "Every site event carries a dedup id; the pixel payload carries Tealium's partner marker.", "N")],
}

POSTURE_APPEND = {
    "sephora": B(" 抓包中 Meta 的 9 个请求都带 LDU。", " In the captures all 9 Meta requests carry LDU."),
    "crocs": B(" 抓包中 14 个 Meta 请求都没有带 LDU，Microsoft 收到了同意状态。", " In the captures none of the 14 Meta requests carries LDU; Microsoft receives a consent state."),
    "gymshark": B(" Google 和 Microsoft 的请求带同意状态。", " Google and Microsoft requests carry a consent state."),
    "samsung": B(" Meta 的 10 个请求都带 LDU。", " All 10 Meta requests carry LDU."),
}
POSTURE_REPLACE = {
    "statefarm": B("Meta 的 4 个请求中 2 个带 LDU，TikTok 没有隐私字段。", "Two of 4 Meta requests carry LDU; TikTok gets no privacy field."),
    "nike": B("Google 同意模式从拒绝变为同意，Microsoft 也收到同意状态；TikTok 没有隐私字段。", "Google consent mode moves from denied to granted and Microsoft receives a consent state too; TikTok gets no privacy field."),
    "ulta": B("Pinterest 收到退出类型字段；TikTok 没有隐私字段。", "Pinterest receives an opt-out type field; TikTok gets no privacy field."),
}

LIMITS_NEW = [
    B("本轮没有做新的美国 IP 抓包。点击拒绝和开启 GPC 后的行为、Shopify 结账页的网页像素、广告落地页、移动端和应用内浏览器、购买事件仍然没有测。",
      "No new US-IP captures were made this round. Behaviour after a reject click or with GPC on, the web pixels on Shopify checkout, ad landing pages, mobile and in-app browsers, and purchase events all remain untested."),
    B("SDK 行为的结论来自请求载荷，脚本本体没有保存。SDK 是否在其他站点也读取数据层，只能说本次没有看到。",
      "Findings on SDK behaviour come from request payloads; the script body was not saved. Whether the SDK reads the data layer on other sites can only be stated as not seen here."),
    B("urlscan.io 是便利样本，只能知道某次扫描是否请求过 TikTok，读不到事件明细。AT&T、Apple、State Farm、Keytruda 没有数据。",
      "urlscan.io is a convenience sample that shows only whether a scan requested TikTok, with no event detail. There is no data for AT&T, Apple, State Farm or Keytruda."),
    B("产品对标依据截至 2026-12-23 的公开文档。TikTok 是否已有面向合作伙伴的质量接口没有确认，可能已有而未公开。",
      "The product comparison rests on public documentation as of 2026-12-23. Whether TikTok already has a partner-facing quality interface is unconfirmed; one may exist unpublished."),
    B("机会规模是在假设之上的算术。没有任何账户的花费数据；三个比例都是假设，高低相差 160 倍。",
      "The opportunity sizing is arithmetic on assumptions. There is no spend data for any account; all three ratios are assumed and low and high differ by a factor of 160."),
]
METHOD_NEW = [
    B("SDK 载荷解码：重新读取 8 个站点发往 TikTok 的全部请求，整理 SDK 自动发送的事件、诊断标签和监控数据。", "SDK payload decoding: every request sent to TikTok on the eight sites was read again to list the events, diagnostic labels and monitoring data the SDK sends by itself."),
    B("同页对照：在同一批抓包中逐条核对 Meta、Google、Microsoft、Pinterest 收到的去重 id、隐私信号和用户标识。", "Same-page comparison: in the same captures, the dedup ids, privacy signals and identifiers received by Meta, Google, Microsoft and Pinterest were checked request by request."),
    B("范围扩展与对标：用 urlscan.io 过去 365 天的公开扫描检查首页以外的页面；用 HTTP Archive、W3Techs 等大样本数据核对覆盖率；对照 Meta 和 Google 的公开产品文档；用公开基准做机会规模的情景算术。", "Wider scope and benchmarks: public urlscan.io scans from the last 365 days were used to look beyond homepages; large-sample data from HTTP Archive, W3Techs and others to check coverage; Meta's and Google's public product documentation for comparison; and public benchmarks for the sizing arithmetic."),
]
REFS_NEW = dict(cat=B("本轮新增：SDK 行为、产品对标与大样本", "Added this round: SDK behaviour, product benchmarks and large samples"), items=[
    ("TikTok help: About Engaged Session", "https://ads.tiktok.com/help/article/about-engaged-session"),
    ("TikTok help: How to set up Engaged Session", "https://ads.tiktok.com/help/article/how-to-set-up-engaged-session"),
    ("TikTok help: Events Manager, monitor and diagnose", "https://ads.tiktok.com/help/article/tiktok-events-manager-monitor-and-diagnose"),
    ("TikTok help: About Events API Gateway", "https://ads.tiktok.com/help/article/about-events-api-gateway"),
    ("TikTok help: Advanced Matching for web", "https://ads.tiktok.com/help/article/advanced-matching-web"),
    ("TikTok: Pixel cookie consent mode", "https://business-api.tiktok.com/portal/docs/pixel-cookie-consent-mode/v1.3"),
    ("Meta: Dataset Quality API", "https://developers.facebook.com/docs/marketing-api/conversions-api/dataset-quality-api"),
    ("Meta: Signals Gateway", "https://developers.facebook.com/docs/marketing-api/gateway-products/signals-gateway"),
    ("Meta: Conversions API Gateway", "https://developers.facebook.com/docs/marketing-api/gateway-products/conversions-api-gateway"),
    ("Google: tag gateway for advertisers", "https://developers.google.com/tag-platform/tag-manager/gateway"),
    ("Google Ads help: tag gateway", "https://support.google.com/google-ads/answer/16214371"),
    ("Google Ads help: Tag Diagnostics", "https://support.google.com/google-ads/answer/14681508"),
    ("Triple Whale: Event Match Quality explained", "https://www.triplewhale.com/blog/event-match-quality"),
    ("Disconnect: TikTok pixel tracking and health data", "https://disconnect.me/research/tiktok-pixel-tracking-health-data"),
    ("BBC Future (Feb 2026): TikTok is tracking you even if you don't use the app", "https://www.bbc.com/future/article/20260210-tiktok-is-tracking-you-even-if-you-dont-use-the-app-heres-how-to-stop-it"),
    ("Suff Digital: TikTok Pixel adoption growth (HTTP Archive)", "https://www.suffdigital.com/resources/data-studies/tiktok-pixel-adoption-growth"),
    ("W3Techs: Meta Pixel vs TikTok Pixel", "https://w3techs.com/technologies/comparison/ta-facebookpixel,ta-tiktokpixel"),
    ("Web Almanac 2025: Privacy", "https://almanac.httparchive.org/en/2025/privacy"),
    ("Web Almanac 2025: Third Parties", "https://almanac.httparchive.org/en/2025/third-parties"),
    ("urlscan.io search API", "https://urlscan.io/docs/api/"),
])


def _append(pair, add):
    return [pair[0] + add[0], pair[1] + add[1]]


def revise(C, C2):
    for k, add in FINDING_APPEND.items():
        C.FINDINGS[k]["d"] = _append(C.FINDINGS[k]["d"], add)
    for k, d in FINDING_REPLACE.items():
        C.FINDINGS[k]["d"] = d
    C.FINDINGS.extend(FINDINGS_NEW)

    recs = {r["id"]: r for r in C.RECS}
    C.RECS[C.RECS.index(recs["R13"])] = R13
    C.RECS.extend([R14, R15])
    C2.IMPACT["recs"].update(IMPACT_NEW)
    r1 = recs["R1"]
    r1["evidence"] = _append(r1["evidence"], B(" TikTok SDK 自身的诊断标签把 Gymshark 的占位邮箱判为有效。", " TikTok's own SDK diagnostic label rates Gymshark's placeholder email valid."))
    r1["actions"].insert(1, B("诊断：SDK 已经在载荷里给每个标识打标签。把占位值和空值哈希加入判断，并把值的有效性计入事件匹配质量评分。Meta 的质量接口在 2026 年 9 月加入了占位邮箱和占位手机号检测。",
                              "Diagnostics: the SDK already labels each identifier in the payload. Add placeholder and empty-hash checks, and count validity in the Event Match Quality score. Meta's quality interface added placeholder email and phone detection in September 2026."))
    r10 = recs["R10"]
    r10["evidence"] = _append(r10["evidence"], B(" 逐条核对请求：Meta 在 Sephora（9/9）、Samsung（10/10）、State Farm（2/4）收到 LDU，Crocs 为 0/14。8 个站点的 TikTok 载荷都没有隐私字段。TikTok 已有同意模式和 LDU，问题在采用率。",
                                                 " Checked request by request: Meta receives LDU on Sephora (9/9), Samsung (10/10) and State Farm (2/4), and 0/14 on Crocs. No TikTok payload on the eight sites carries a privacy field. TikTok already has a consent mode and LDU; the problem is adoption."))

    cases = {c["key"]: c for c in C.CASES}
    for k, items in CASE_ISSUES.items():
        cases[k]["issues"].extend(items)
    for k, items in CASE_GOOD.items():
        cases[k]["good"].extend(items)

    C.VENDOR_NOTES[0] = B("我们抓到 TikTok 像素的 9 个站点全部同时有 Meta。反过来，AT&T、Verizon、Liberty Mutual、Uber 有 Meta 而没有 TikTok。",
                          "All nine sites where we captured the TikTok pixel also run Meta. Conversely AT&T, Verizon, Liberty Mutual and Uber run Meta without TikTok.")
    C.VENDOR_NOTES[3] = B("Amazon、Walmart、Apple、Lego、Dollar Tree、Supercell、Keytruda 的首页没有第三方社交广告像素。这类广告主可能只用服务端回传，或以应用和站外渠道为主。",
                          "The homepages of Amazon, Walmart, Apple, Lego, Dollar Tree, Supercell and Keytruda carry no third-party social ad pixel. Such advertisers may rely on server-side reporting only, or on apps and off-site channels.")
    C.VENDOR_NOTES.append(B("Adobe 在我们的首页抓包中没有任何广告标签，但 urlscan.io 过去 365 天的 3538 次公开扫描中有 672 次请求了 TikTok。矩阵中标为“仅第三方扫描见到”，不计入 9 个。",
                            "Adobe showed no ad tag in our homepage capture, but 672 of 3,538 public urlscan.io scans in the last 365 days requested TikTok. The matrix marks it as third-party scans only, and it is not counted among the nine."))

    L = C2.LEGAL
    L["common"][0] = B("5 个深度站点的容器中，没有一个调用像素的同意模式（holdConsent、grantConsent、revokeConsent），也没有一个给 TikTok 设置 LDU。Meta 的请求在 Sephora、Samsung、State Farm 带 LDU；Crocs 的容器有 Meta 的 LDU 逻辑，但请求里没有带。",
                       "None of the five deep-dive containers calls the pixel's consent mode (holdConsent, grantConsent, revokeConsent), and none sets LDU for TikTok. Meta requests carry LDU on Sephora, Samsung and State Farm; Crocs's container has LDU logic for Meta, but its requests do not carry it.")
    L["common"].append(B("像素的自动采集范围本身是一个合规话题。SDK 自动上报页面结构化数据、点击元素的文字和表单状态，并在 Crocs 上读取了 GTM 数据层。Disconnect 和 BBC 在 2026 年 2 月报道了这次像素更新，并点名了开启自动高级匹配的健康类网站。TikTok 的回应是：像素是行业通行做法，网站对配置负责，禁止传输敏感数据。TikTok 帮助中心建议金融、医疗等受监管行业使用手动高级匹配。",
                         "The pixel's automatic collection is a compliance topic in its own right. The SDK reports page structured data, the text of clicked elements and form state by itself, and on Crocs it read the GTM data layer. Disconnect and the BBC reported on this pixel update in February 2026 and named health sites with automatic Advanced Matching on. TikTok's response was that pixels are industry standard, sites are responsible for configuration, and sending sensitive data is prohibited. TikTok's help centre recommends manual Advanced Matching for regulated industries such as financial services and healthcare."))
    for r in L["posture"]:
        if r["site"] in POSTURE_APPEND:
            r["optout"] = _append(r["optout"], POSTURE_APPEND[r["site"]])
        if r["site"] in POSTURE_REPLACE:
            r["optout"] = POSTURE_REPLACE[r["site"]]
    for g in L["absent"]:
        if "adobe" in g["sites"]:
            g["seen"] = B("Apple、Dollar Tree 没有广告标签；McDonald's 只有 Google。Adobe 在我们的抓包中没有广告标签，但过去一年 19% 的第三方扫描（672/3538）见到了 TikTok，包括首页。",
                          "Apple and Dollar Tree have no ad tags; McDonald's has Google only. Adobe showed no ad tags in our capture, but 19% of third-party scans in the last year (672/3,538) show TikTok, the homepage included.")
        if "uber" in g["sites"]:
            g["seen"] = _append(g["seen"], B(" 扩大到所有被扫描的页面后，DoorDash 的像素集中在商家招募页，Uber 的在登录流程和个别业务页。",
                                             " Across all scanned pages, DoorDash's pixel is concentrated on merchant-acquisition pages and Uber's in the sign-in flow and a few business pages."))
        if "walmart" in g["sites"]:
            g["seen"] = _append(g["seen"], B(" 过去一年 Walmart 205 次、Target 161 次公开扫描（含商品页）都没有 TikTok；Amazon 6602 次中 9 次，在商品页。",
                                             " In the last year none of 205 Walmart and 161 Target public scans (product pages included) show TikTok; Amazon shows it in 9 of 6,602, on product pages."))

    for r in C2.SERVER["rows"]:
        if r["site"] == "nike":
            r["infra"] = B("服务端 GTM 格式的自有端点 collect.nike.com", "First-party endpoint collect.nike.com in server-side GTM format")
            r["evidence"] = _append(r["evidence"], B(" 自有端点的请求走 Google 的采集格式，没有核对到 TikTok 专用字段。", " Requests to the first-party endpoint use Google's collection format; no TikTok-specific field was identified."))

    C.LIMITS.extend(LIMITS_NEW)
    C.METHOD["steps"].extend(METHOD_NEW)
    C2.REFS.append(REFS_NEW)
    C.SUBTITLE = B("广告供应商分布、信号质量、合规环境、产品对标与 TikTok 优化建议", "Ad-vendor distribution, signal quality, compliance context, product benchmarks and TikTok optimisation priorities")
    C.BOTTOM_LINE = _append(C.BOTTOM_LINE, B(" TikTok 的产品能力基本齐全，要补的是值的有效性校验、合作伙伴模板的默认值和采用率。",
                                             " TikTok's product toolset is largely complete; what needs work is validity checking, defaults in partner templates and adoption."))
