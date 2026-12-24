"""Round-5 additions: top spenders regrouped by likely campaign objective, partner template audit,
public evidence behind each impact range, feasibility of the three asks, claim-to-evidence index,
next US-IP tests. Also corrections to round-4 statements.
build.py applies revise() after content4.revise(). Evidence: data/NOTES-round5.md, data/verify_claims.py."""
import json, os
from content4 import B, S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CORRECTIONS = [
    B("头部广告主的分母：上一版的标题数字是“17 个完整扫描的头部广告主中 3 个有像素”。这个分母包含了以应用、品牌曝光和自有闭环为主的广告主，它们没有网页像素是合理的。按可能的投放目标重新分组后，12 个可能以网页转化为目标的广告主里 6 个见到了像素，真实缺口是 5 个账户。",
      "Top-spender denominator: the previous headline was 3 of 17 completely scanned top spenders with the pixel. That denominator included app-first, brand-led and closed-loop advertisers, for whom no web pixel is to be expected. Regrouped by likely campaign objective, 6 of the 12 advertisers likely to optimise to web conversions show the pixel, and the real gap is five accounts."),
    B("Gymshark 占位邮箱：上一版写“14 个载荷”，重新核对无法复现这个数字。实际是 22 个载荷带“有效”标签，其中 10 个在事件端点上（Pageview 2 个、ViewContent 3 个、AddToCart 1 个、EnrichAM 4 个）。结论不变。",
      "Gymshark placeholder email: the previous version said 14 payloads, a figure the recheck could not reproduce. In fact 22 payloads carry the valid label, 10 of them on the event endpoint (Pageview 2, ViewContent 3, AddToCart 1, EnrichAM 4). The finding stands."),
    B("Sephora 空值哈希的出处：上一版的同页对照表把它和美国抓包的结果放在一起。它来自本地的调用层抓包（商品页、加购、购物车、结账四步）；美国抓包的 8 个事件里没有任何用户标识。表格已注明。",
      "Source of Sephora's empty-value hash: the previous same-page table listed it alongside US-capture results. It comes from the local call-level captures (product page, add-to-cart, cart and checkout steps); the eight events in the US captures carry no identifier at all. The table now says so."),
    B("公开扫描的口径：上一版同时用了两套 urlscan.io 数字，一套是过去 30 天的指定主机，一套是过去 365 天的整个主域名（例如 DoorDash 135/228 和 136/229）。现在全部统一为后者。",
      "Public-scan definition: the previous version mixed two sets of urlscan.io numbers, one for named hosts over 30 days and one for whole domains over 365 days (DoorDash 135/228 and 136/229, for example). Everything now uses the latter."),
    B("合作伙伴模板：上一版要求“模板默认生成去重 id”。读过模板后，去重 id 在 TikTok 和 Meta 的 GTM 网页模板里都是手填项，不是 TikTok 独有的差距。真正的差距是 TikTok 的模板里没有 LDU、同意和自动采集的设置项。第二项请求已改写。",
      "Partner templates: the previous version asked for templates to generate a dedup id by default. Having read the templates, the dedup id is a manual field in both TikTok's and Meta's GTM web templates, so it is not a TikTok-specific gap. The real gap is that TikTok's templates have no setting for LDU, consent or automatic collection. The second ask is rewritten."),
    B("试点的判定指标：上一版以转化成本为判定标准。四周内很难检出 0.5% 到 8% 的差异，主指标改为匹配率和归因转化数，转化成本作为次要指标。",
      "Pilot pass criterion: the previous version judged the pilot on cost per conversion. A 0.5% to 8% difference is hard to detect in four weeks, so the primary metrics are now match rate and attributed conversions, with cost per conversion secondary."),
]

GRP = dict(W=B("网页转化", "Web conversion"), A=B("应用为主", "App-first"), Bd=B("品牌与线下", "Brand and offline"), C=B("自有闭环", "Closed loop"))
SRC = dict(case=B("官方案例", "Official case study"), site=B("站点上的其他标签", "Other tags on the site"), scan=B("第三方扫描", "Third-party scans"), model=B("业务模式推断", "Business-model inference"))


def _src(*ks):
    return ["、".join(SRC[k][0] for k in ks), ", ".join(SRC[k][1] for k in ks)]


HAS = lambda zh, en: S("ok", zh, en)
GAP = lambda zh, en: S("bad", zh, en)
CHK = lambda zh, en: S("warn", zh, en)
NOT = lambda zh, en: S("na", zh, en)

OBJECTIVE = dict(
    intro=B("上一版用“17 个完整扫描的头部广告主中 3 个有像素”作为标题数字。这次按可能的主要投放目标把 22 个头部广告主分成四组，只对可能以网页转化为目标的一组计算像素缺口。分组是推断，依据有三类：TikTok 官方案例里写明的投放目标、站点上是否装了其他社交平台的广告标签、业务模式。TikTok 创意中心能看到每条广告的目标和落地页，但按品牌搜索需要登录，本研究没有做。",
            "The previous headline was 3 of 17 completely scanned top spenders with the pixel. Here the 22 top spenders are split into four groups by likely main campaign objective, and the pixel gap is computed only for the group likely to optimise to web conversions. The grouping is an inference from three kinds of evidence: objectives stated in official TikTok case studies, whether the site runs other social platforms' ad tags, and the business model. TikTok's Creative Center shows each ad's objective and landing page, but searching by brand needs a login and was not done here."),
    scols=[B("分组", "Group"), B("广告主数", "Advertisers"), B("见到像素", "Pixel seen"), B("没有像素", "No pixel"), B("未知", "Unknown"), B("没有网页像素说明什么", "What a missing web pixel means")],
    srows=[
        [GRP["W"], "12", HAS("6（我们抓到 3 个，第三方扫描另见 3 个）", "6 (3 captured by us, 3 more in third-party scans)"), GAP("5", "5"), CHK("1", "1"), B("真实缺口，或纯服务端接入", "A real gap, or a server-only setup")],
        [GRP["A"], "2", "0", "1", "1", B("合理。信号来自应用事件", "Expected. Signal comes from app events")],
        [GRP["Bd"], "5", "0", "4", "1", B("合理。目标是触达、到店或认知", "Expected. The goal is reach, store visits or awareness")],
        [GRP["C"], "3", "0", "3", "0", B("合理。用自有标签和零售媒体归因", "Expected. Attribution runs on own tags and retail media")],
    ],
    cols=[B("广告主", "Advertiser"), B("分组", "Group"), B("分组依据", "Basis for the group"), B("依据来源", "Source of evidence"), B("像素状态", "Pixel status"), B("解读", "Reading")],
    rows=[
        ["Liberty Mutual (#3)", GRP["W"], B("保险报价在网页完成。站点装了 Meta、Snap、TTD、Amazon、Google 的标签。", "Insurance quotes complete on the web. The site runs Meta, Snap, TTD, Amazon and Google tags."), _src("site"),
         B("没有（首页和车险页；公开扫描 0/47）", "None (home and auto page; public scans 0/47)"), GAP("真实缺口", "Real gap")],
        ["AT&T (#10)", GRP["W"], B("套餐和设备在网页下单。站点装了 8 家广告厂商的标签，自有端点里有 ttclid 字段。", "Plans and devices are ordered on the web. The site runs eight ad vendors and its own endpoint has a ttclid field."), _src("site"),
         B("没有（首页和套餐页；公开扫描无数据）", "None (home and plans page; no public-scan data)"), GAP("真实缺口，或纯服务端", "Real gap, or server-only")],
        ["Verizon (#17)", GRP["W"], B("套餐和设备在网页下单。站点装了 10 家广告厂商的标签。", "Plans and devices are ordered on the web. The site runs ten ad vendors."), _src("site"),
         B("没有（公开扫描 0/155）", "None (public scans 0/155)"), GAP("真实缺口", "Real gap")],
        ["Capital One (#18)", GRP["W"], B("信用卡申请在网页完成。站点只有 Google。", "Card applications complete on the web. The site runs Google only."), _src("model", "site"),
         B("没有（公开扫描 0/146）", "None (public scans 0/146)"), GAP("缺口，但它对所有社交平台都一样", "A gap, but the same for every social platform")],
        ["Lego (#15)", GRP["W"], B("官网有电商，但本地只见到标签管理器，没有任何广告标签。也可能以品牌和零售商渠道为主。", "The site sells online, yet only a tag manager and no ad tag was seen locally. It may equally be brand-led and retailer-led."), _src("model"),
         B("没有（公开扫描 0/40；美国 IP 被拦）", "None (public scans 0/40; blocked on the US IP)"), CHK("分组不确定", "Group uncertain")],
        ["Allstate (#6)", GRP["W"], B("保险报价在网页完成。", "Insurance quotes complete on the web."), _src("model"),
         B("未知（扫描被拦；公开扫描 0/119，多为代理人页面）", "Unknown (scan blocked; public scans 0/119, mostly agent pages)"), CHK("待核实", "To verify")],
        ["Ulta Beauty (#12)", GRP["W"], B("电商。官方案例用了竞价的流量目标和触达类产品。", "E-commerce. The official case used an auction traffic objective and reach products."), _src("case", "site"),
         B("有（只见 Pageview）", "Present (Pageview only seen)"), HAS("有像素", "Has the pixel")],
        ["State Farm (#20)", GRP["W"], B("保险报价在网页完成。", "Insurance quotes complete on the web."), _src("site"),
         B("有（只见 Pageview）", "Present (Pageview only seen)"), HAS("有像素", "Has the pixel")],
        ["Samsung (#23)", GRP["W"], B("电商。官方案例包括触达、Smart+ 和 TikTok Shop（德国）。", "E-commerce. Official cases cover reach, Smart+ and TikTok Shop (Germany)."), _src("case", "site"),
         B("有（点击同意后）", "Present (after consent)"), HAS("有像素", "Has the pixel")],
        ["Adobe (#5)", GRP["W"], B("订阅和试用在网页完成。公开扫描中像素出现在首页、帮助中心和作品集站。", "Subscriptions and trials complete on the web. In public scans the pixel appears on the homepage, help centre and portfolio site."), _src("scan"),
         B("仅第三方扫描见到（672/3538）", "Third-party scans only (672/3,538)"), HAS("有像素，待账户内确认", "Has the pixel; confirm in the account")],
        ["Disney+ (#8)", GRP["W"], B("订阅注册可在网页完成，公开扫描中像素在首页和登录页。官方案例（法国）的目标是认知和购买意向，所以也有品牌成分。", "Sign-up can complete on the web, and in public scans the pixel sits on the homepage and login page. The official case (France) aimed at awareness and purchase intent, so part of the spend is brand-led."), _src("scan", "case"),
         B("仅第三方扫描见到（11/78）", "Third-party scans only (11/78)"), HAS("有像素", "Has the pixel")],
        ["DoorDash (#25)", GRP["W"], B("像素集中在商家招募落地页；官方案例是骑手招募的线索目标。消费者业务以应用为主。", "The pixel is concentrated on merchant-acquisition landing pages, and the official case is a lead objective for courier recruitment. The consumer business is app-first."), _src("scan", "case"),
         B("仅第三方扫描见到（136/229）", "Third-party scans only (136/229)"), HAS("有像素，用于招募线索", "Has the pixel, for recruitment leads")],
        ["Vinted (#7)", GRP["A"], B("官方案例的目标是应用下载。", "The official case aimed at app downloads."), _src("case"),
         B("未知（扫描被拦；公开扫描 0/58）", "Unknown (scan blocked; public scans 0/58)"), NOT("不需要网页像素", "No web pixel needed")],
        ["Supercell (#21)", GRP["A"], B("手游。官方案例的目标是用户获取和应用内收入。", "Mobile games. The official cases aimed at user acquisition and in-app revenue."), _src("case"),
         B("没有（公开扫描 0/36）", "None (public scans 0/36)"), NOT("不需要网页像素", "No web pixel needed")],
        ["Keytruda (#9)", GRP["Bd"], B("处方药，不能在线购买。", "A prescription drug that cannot be bought online."), _src("model"),
         B("没有", "None"), NOT("不需要；健康类页面也不宜装", "Not needed, and unsuitable on a health page")],
        ["Dollar Tree (#11)", GRP["Bd"], B("以门店销售为主。", "Sales are mostly in store."), _src("model"),
         B("没有（公开扫描 0/4）", "None (public scans 0/4)"), NOT("不需要网页像素", "No web pixel needed")],
        ["Apple (#19)", GRP["Bd"], B("全站没有任何第三方广告标签。", "No third-party ad tag anywhere on the site."), _src("site"),
         B("没有", "None"), NOT("公司政策", "Company policy")],
        ["H-E-B (#22)", GRP["Bd"], B("区域连锁超市。", "A regional grocery chain."), _src("model"),
         B("未知（扫描被拦；公开扫描 0/9）", "Unknown (scan blocked; public scans 0/9)"), NOT("可能不需要", "Probably not needed")],
        ["McDonald's (#24)", GRP["Bd"], B("官方案例的目标是认知、应用和到店。", "The official cases aimed at awareness, the app and store visits."), _src("case"),
         B("美国站没有（公开扫描 2/44，都在澳大利亚站）", "None on the US site (public scans 2/44, both on the Australian site)"), NOT("不需要网页像素", "No web pixel needed")],
        ["Amazon (#1)", GRP["C"], B("广告落地页用 Amazon 自己的联盟标签归因。", "Ad landing pages are attributed with Amazon's own associate tag."), _src("scan"),
         B("没有（公开扫描 9/6602，在少量商品页）", "None (public scans 9/6,602, on a few product pages)"), NOT("自有闭环", "Closed loop")],
        ["Walmart (#2)", GRP["C"], B("有自己的零售媒体业务。官方案例用的是品牌任务和 TopView。", "Runs its own retail media business. The official case used Branded Mission and TopView."), _src("case", "site"),
         B("没有（公开扫描 0/205）", "None (public scans 0/205)"), NOT("自有闭环", "Closed loop")],
        ["Target (#4)", GRP["C"], B("有自己的零售媒体业务。站点只有 Google。", "Runs its own retail media business. The site runs Google only."), _src("model", "site"),
         B("没有（公开扫描 0/161）", "None (public scans 0/161)"), NOT("自有闭环", "Closed loop")],
    ],
    notes=[
        B("新的标题数字：12 个可能以网页转化为目标的头部广告主里，6 个见到像素，5 个没有，1 个未知。原来的 3/17 把另外 10 个本来就不需要网页像素的广告主也算进了分母，夸大了问题。",
          "The new headline: of 12 top spenders likely to optimise to web conversions, 6 show the pixel, 5 do not and 1 is unknown. The earlier 3 of 17 also counted ten advertisers that have no need for a web pixel, which overstated the problem."),
        B("真实缺口是 5 个账户。Liberty Mutual、AT&T、Verizon 的证据最强：它们给 Meta 等其他社交平台装了标签，唯独没有 TikTok。Capital One 只装了 Google。Lego 的分组不确定。",
          "The real gap is five accounts. The evidence is strongest for Liberty Mutual, AT&T and Verizon, which tag for Meta and other social platforms but not TikTok. Capital One tags for Google only. Lego's group is uncertain."),
        B("6 个见到像素的账户里，3 个只在第三方扫描中见到，事件和匹配情况没有看到；我们抓到的 3 个在浏览器端都只有 Pageview。所以这一组的下一个问题是质量，不是有没有。",
          "Of the six accounts showing the pixel, three were seen only in third-party scans, with no view of events or matching, and the three we captured send Pageview only in the browser. For this group the next question is quality, not presence."),
        B("如何确认（需要登录）：在 TikTok 创意中心的 Top Ads 中按品牌名搜索，地区选美国，时间选近 180 天，记录每条广告详情页的 Objective 和 Landing Page。内部更直接：看这 22 个账户按投放目标的花费占比。",
          "How to confirm (login needed): in Top Ads on TikTok's Creative Center, search by brand, set the region to the United States and the period to the last 180 days, and record the Objective and Landing Page on each ad's detail page. Internally it is simpler: read the spend split by objective for these 22 accounts."),
        B("局限：官方案例说明的是某一次投放的目标，不一定在美国，也不代表全年花费的构成。“自有闭环”和“品牌与线下”两组主要依据业务模式。",
          "Limits: an official case describes one campaign's objective, not necessarily in the US and not the make-up of a year's spend. The closed-loop and brand-and-offline groups rest mainly on the business model."),
    ],
)

OBJECTIVE["groups"] = [
    dict(k="W", t=GRP["W"], note=B("没有像素是真实缺口，或纯服务端接入", "No pixel is a real gap, or a server-only setup"),
         keys=["libertymutual", "att", "verizon", "capitalone", "lego", "allstate", "ulta", "statefarm", "samsung", "adobe", "disneyplus", "doordash"]),
    dict(k="A", t=GRP["A"], note=B("信号来自应用事件，不需要网页像素", "Signal comes from app events; no web pixel needed"), keys=["vinted", "supercell"]),
    dict(k="Bd", t=GRP["Bd"], note=B("目标是触达、到店或认知", "The goal is reach, store visits or awareness"), keys=["keytruda", "dollartree", "apple", "heb", "mcdonalds"]),
    dict(k="C", t=GRP["C"], note=B("用自有标签和零售媒体归因", "Attribution runs on own tags and retail media"), keys=["amazon", "walmart", "target"]),
]
assert [len(g["keys"]) for g in OBJECTIVE["groups"]] == [int(r[1]) for r in OBJECTIVE["srows"]]
assert sum(len(g["keys"]) for g in OBJECTIVE["groups"]) == len(OBJECTIVE["rows"])

TEMPLATES = dict(
    intro=B("读了五条集成路径的公开模板源码和文档（2026-12-23），比较同一个合作伙伴给 TikTok 和给 Meta 的模板各提供了哪些设置。结论：去重 id 两家差别不大；差别在隐私设置和自动采集开关，Meta 的模板里有，TikTok 的模板里多数没有。",
            "The public template source and documentation for five integration paths were read (2026-12-23), comparing what the same partner's templates offer for TikTok and for Meta. In short: the dedup id differs little between the two; the difference is in privacy settings and the automatic-collection switch, which Meta's templates have and most of TikTok's do not."),
    cols=[B("集成路径", "Integration path"), B("TikTok 的模板", "TikTok's template"), B("Meta 的模板", "Meta's template"), B("差距", "Gap")],
    rows=[
        [B("GTM 网页模板（两家各自维护）", "GTM web template (each maintained by the platform)"),
         B("去重 id 是可选的手填字段。没有同意字段，没有 LDU 字段，没有关闭自动采集的开关。会提示重复哈希，不检查空值和占位值。", "The dedup id is an optional manual field. No consent field, no LDU field, no switch for automatic collection. It warns about double hashing but does not check empty or placeholder values."),
         B("去重 id 同样是可选的手填字段。有同意字段、LDU 复选框（含国家和州）、关闭自动配置的复选框。“加入 Meta 托管的转化 API”默认勾选。", "The dedup id is likewise an optional manual field. It has a consent field, an LDU checkbox with country and state, and a checkbox to disable automatic configuration. Opting in to the Meta-hosted Conversions API is ticked by default."),
         S("bad", "隐私设置和自动采集开关都没有", "No privacy setting and no automatic-collection switch")],
        [B("GTM 服务端模板（两家各自维护）", "GTM server template (each maintained by the platform)"),
         B("自动从事件数据读取去重 id。自动读取并回写 ttclid，读取 _ttp，自动哈希。没有 LDU 字段。", "Reads the dedup id from the event data automatically. Reads and rewrites ttclid, reads _ttp and hashes automatically. No LDU field."),
         B("自动读取去重 id。事件里的数据处理选项（LDU）自动透传。可延长 Meta 的 cookie。", "Reads the dedup id automatically. Data processing options (LDU) on the event pass through automatically. Can extend Meta's cookies."),
         S("warn", "LDU 不能透传", "LDU cannot pass through")],
        [B("Tealium 网页标签", "Tealium web tag"),
         B("有“生成去重 id”选项和 LDU 选项。有用户数据时默认自动调用 identify。没有同意授予和撤回的映射。", "Has a Generate Event ID option and an LDU option. Calls identify automatically by default when user data is present. No mapping for granting or revoking consent."),
         B("有“生成去重 id”选项、同意授予和撤回的映射、LDU（可按地理位置判断）和自动配置开关。", "Has a Generate Event ID option, mappings to grant and revoke consent, LDU (with geolocation) and an automatic-configuration switch."),
         S("warn", "缺同意映射", "Consent mapping missing")],
        [B("Tealium 服务端连接器", "Tealium server connector"),
         B("去重 id 需要按事件逐个映射。ttclid 和浏览器标识自动映射。有 LDU 参数。", "The dedup id must be mapped event by event. ttclid and user agent are mapped automatically. An LDU parameter exists."),
         B("有“自动去重”设置，自动找到对应事件的 id。有数据处理选项参数。", "An Automatic Deduplication setting finds the matching event id by itself. A data-processing-options parameter exists."),
         S("warn", "去重要逐个事件手动映射", "Dedup needs manual mapping per event")],
        [B("Segment", "Segment"),
         B("去重 id、LDU、ttclid、_ttp 都是可选字段。文档对如何与网页像素去重的说明是“联系 TikTok 代表”。", "Dedup id, LDU, ttclid and _ttp are all optional fields. On deduplicating against the web pixel the documentation says to contact a TikTok representative."),
         B("去重 id 是可选字段。每个动作都有数据处理选项，含国家和州。", "The dedup id is an optional field. Every action has data processing options with country and state."),
         S("warn", "缺去重指引", "No dedup guidance")],
        [B("mParticle", "mParticle"),
         B("去重 id 默认取消息 id。文档里没有 LDU、同意或加州隐私法的设置。", "The dedup id defaults to the message id. The documentation has no setting for LDU, consent or the California privacy law."),
         B("有“发送 LDU”设置和退出状态的映射。内置事件匹配质量看板，数据来自 Meta 的质量接口，目前只支持 Meta。", "Has a Send Limited Data Use setting and maps the opt-out status. A built-in Event Match Quality dashboard reads Meta's quality interface and supports Meta only at present."),
         S("bad", "没有 LDU 设置；质量看板只有 Meta", "No LDU setting; quality dashboard is Meta only")],
        [B("Shopify 应用", "Shopify app"),
         B("数据共享分标准、增强、最大三档，增强和最大档才使用 Events API。", "Data sharing has Standard, Enhanced and Maximum levels; the Events API is used only at Enhanced and Maximum."),
         B("2026 年 11 月 11 日起取消三档。连接像素即默认开启数据共享，同时使用像素和转化 API。", "The three levels were removed on 11 November 2026. Connecting a pixel now turns data sharing on by default, using both the pixel and the Conversions API."),
         S("warn", "服务端通道取决于商家选的档位", "The server path depends on the level the merchant picks")],
    ],
    notes=[
        B("这解释了“8 个站点的 TikTok 载荷都没有隐私字段”的一部分原因。在 GTM 网页模板、GTM 服务端模板和 mParticle 里，TikTok 没有 LDU 设置项，广告主只能自己写代码。同样的位置上，Meta 是一个复选框或一个下拉选项。Sephora、Samsung、State Farm 给 Meta 设了 LDU 而没有给 TikTok，与此一致。",
          "This explains part of why no TikTok payload on the eight sites carries a privacy field. In the GTM web template, the GTM server template and mParticle there is no LDU setting for TikTok, so an advertiser has to write code. In the same places Meta has a checkbox or a drop-down. That Sephora, Samsung and State Farm set LDU for Meta but not for TikTok is consistent with this."),
        B("去重 id 的结论要修正。两家的 GTM 网页模板都把它留给广告主手填，服务端模板都会自动读取。Samsung、State Farm、Ulta 给了 Meta 而没有给 TikTok，是广告主配置的差别，不是模板的差别。TikTok 如果让网页模板在广告主没填时自动生成，是领先而不是追平。",
          "The dedup-id conclusion needs revising. Both GTM web templates leave it to the advertiser and both server templates read it automatically. That Samsung, State Farm and Ulta give Meta a dedup id but not TikTok is a difference in advertiser configuration, not in the templates. If TikTok's web template generated one whenever the advertiser left it blank, that would be a lead rather than catching up."),
        B("两个 GTM 模板在 TikTok 自己的代码仓库里，改动不依赖合作伙伴。其余三家的 Meta 模板里已有同样的设置项，是照着补，不是新设计。",
          "The two GTM templates live in TikTok's own repositories, so changing them does not depend on a partner. The other three partners already have the same settings in their Meta templates, so this is filling in, not new design."),
        B("Crocs 用的是 Tealium 的 TikTok 模板，它调用 identify 时传了空对象。Tealium 文档说有用户数据时才自动调用，所以原因需要和 Tealium 一起核对，这里不下结论。",
          "Crocs uses Tealium's TikTok template and calls identify with an empty object. Tealium's documentation says the call is made only when user data is present, so the cause needs checking with Tealium; no conclusion is drawn here."),
        B("局限：只读了公开源码和文档，没有在各平台的界面里实际配置。GTM 自带的同意设置对任何标签都可用，不在比较之内。结论对应 2026-12-23 的版本。Shopify 上 TikTok 应用的档位说明来自 TikTok 帮助中心的摘要，页面正文没有读到。",
          "Limits: only public source and documentation were read; nothing was configured in the platforms' interfaces. GTM's built-in consent settings work for any tag and are outside the comparison. The findings reflect the versions of 2026-12-23. The levels of the TikTok app on Shopify come from a summary of TikTok's help page; the page body could not be read."),
    ],
)

GA = lambda: S("ok", "A", "A")
GB = lambda: S("warn", "B", "B")
GC = lambda: S("warn", "C", "C")
GD = lambda: S("bad", "D", "D")

EVIDENCE = dict(
    intro=B("上一版的影响区间没有逐项说明依据有多强。这里把每个区间背后的公开证据列出来并分级。A：对照实验，方法公开。B：平台公布的平均值或中位数，观察性对比，方法未公开。C：供应商、代理或单个案例。D：没有公开证据，是本研究的假设。",
            "The previous version did not say how strong the basis for each impact range is. Here the public evidence behind each range is listed and graded. A: controlled experiment with a published method. B: a platform-published average or median from an observational comparison with no published method. C: a vendor, an agency or a single case. D: no public evidence; an assumption of this study."),
    cols=[B("报告中的区间", "Range in this report"), B("最接近的公开证据", "Closest public evidence"), B("等级", "Grade"), B("证据和我们的假设差在哪里", "How the evidence differs from our assumption"), B("幅度的依据", "Basis for the magnitude")],
    rows=[
        [B("R1 标识值有效性：转化成本改善 0.5% 到 8%", "R1 identifier validity: cost per conversion 0.5% to 8% better"),
         B("TikTok 官方博客：开启高级匹配的广告主，转化成本比未开启的低 37%，转化率高 103%。Google：增强转化使转化率的中位数提高 5%（搜索）和 17%（YouTube）。", "TikTok's official blog: advertisers with Advanced Matching on have a 37% lower cost per action and a 103% higher conversion rate than those without. Google: enhanced conversions raise the median conversion rate by 5% on Search and 17% on YouTube."),
         GB(), B("公开数字比较的是有标识和没有标识。我们的情况更窄：字段有但值无效，而且点击 id 和 cookie 还能匹配一部分。所以只取公开数字的一小部分。", "The public figures compare having identifiers with having none. Our case is narrower: the field is present but the value is invalid, and the click id and cookie still match part of the traffic. So only a small part of the public figure is taken."),
         GD()],
        [B("R15 从只用像素到双通道：转化成本改善 15%", "R15 pixel-only to both paths: cost per conversion 15% better"),
         B("TikTok 官方博客：事件多 19%，转化成本改善 15%（2022 年 11 月到 2023 年 2 月的分析）。Meta 官方：13%。公开论文：转化数据首次进入预估模型，在线对照实验中成本下降超过 10%。", "TikTok's official blog: 19% more events and 15% better cost per action (analysis of November 2022 to February 2023). Meta, official: 13%. A public paper: when conversion data first enters the prediction model, cost falls by more than 10% in online controlled experiments."),
         GB(), B("两个平台数字是跨广告主的观察平均值，含自选择。论文是对照实验，但对象是原来没有转化数据的广告主。头部广告主早已越过学习期，增益应低于平均值。", "The two platform figures are observational cross-advertiser averages with self-selection. The paper is a controlled experiment, but on advertisers that had no conversion data before. Top spenders are long past the learning phase, so their gain should be below average."),
         GB()],
        [B("R4、R11 去重和服务端事件质量：改善 0 到 4%", "R4, R11 dedup and server event quality: 0 to 4% better"),
         B("没有平台公布的数字。只有代理和工具厂商的文章：重复计数会让报表上的转化成本最多低一半。", "No platform-published figure. Only agency and tool-vendor articles: double counting can make the reported cost per conversion up to half too low."),
         GC(), B("这些文章说的是报表失真，是算术，不是投放效果的变化。对出价模型的影响没有公开测量。", "Those articles describe distorted reporting, which is arithmetic, not a change in delivery. The effect on the bidding model has not been measured publicly."),
         GD()],
        [B("R5 事件缺口：改善 0 到 2%", "R5 event gaps: 0 to 2% better"),
         B("只有机制文档：学习期需要的转化量、价值优化的门槛。没有量化的公开证据。", "Mechanism documentation only: conversions needed for the learning phase and the threshold for value optimisation. No quantified public evidence."),
         GD(), B("区间来自推理：头部广告主的购买量充足，上层事件多少不改变按购买优化的成本。", "The range is reasoning: top spenders have ample purchase volume, so more upper-funnel events do not move the cost of purchase-optimised ad groups."),
         GD()],
        [B("R10 隐私信号：短期持平或略有负面", "R10 privacy signals: flat to slightly negative in the short term"),
         B("Didomi：美国站点的退出率 5.8%，加州 8.7%。Google：同意模式的建模平均能找回 70% 以上因同意而丢失的点击到转化路径。", "Didomi: a 5.8% opt-out rate on US sites, 8.7% in California. Google: consent-mode modelling recovers on average more than 70% of click-to-conversion journeys lost to consent."),
         GC(), B("Didomi 的数字来自它自己的客户。Google 的数字说明建模可以抵消大部分损失，但 TikTok 没有公布对应的数字。", "Didomi's figure comes from its own customers. Google's figure shows that modelling can offset most of the loss, but TikTok has published no equivalent."),
         GD()],
        [B("换算系数：优化事件每多 1%，成本低 0.3% 到 0.8%", "Conversion factor: 0.3% to 0.8% lower cost per 1% more optimisation events"),
         B("上限 0.8 由 TikTok 的 19% 和 15% 相除得到。", "The upper bound of 0.8 is TikTok's 15% divided by its 19%."),
         GB(), B("下限 0.3 是为自选择和头部广告主的边际递减所做的折扣，没有公开依据。", "The lower bound of 0.3 is a discount for self-selection and for diminishing returns among top spenders, with no public basis."),
         GD()],
        [B("全市场情景：三个比例和 170 亿美元的基数", "Market-wide scenario: three ratios and the $17 billion base"),
         B("基数是 eMarketer 的预测。三个比例没有任何公开数据。", "The base is an eMarketer forecast. There is no public data for any of the three ratios."),
         GC(), B("比例完全是假设，所以高低情景相差 160 倍。", "The ratios are pure assumption, hence the 160-fold spread between low and high."),
         GD()],
    ],
    notes=[
        B("没有一个区间有 A 级证据直接支持。方向多数有 B 级证据，幅度几乎都是 D 级。这不影响建议的排序，但意味着任何金额都不能对外引用。",
          "No range is directly supported by grade-A evidence. The direction mostly has grade-B support; the magnitude is almost always grade D. That does not change the order of the recommendations, but it means no dollar figure here should be quoted externally."),
        B("TikTok 的 37% 是本轮新找到的。它是最接近 R1 的公开数字，但比较的是有和没有高级匹配的两群广告主，两群在规模和成熟度上本来就不同。把它当作 R1 的上限参照，不当作预期值。",
          "TikTok's 37% figure is new this round. It is the closest public number to R1, but it compares two populations of advertisers, with and without Advanced Matching, that differ in size and maturity anyway. It serves as an upper reference for R1, not as an expected value."),
        B("把 D 变成 A 的唯一办法是试点：在同一个账户上修复前后对比匹配率和归因转化数。第三项请求就是为此。",
          "The only way to turn a D into an A is the pilot: compare match rate and attributed conversions before and after a fix on the same account. That is what the third ask is for."),
    ],
)

FEASIBILITY = [
    dict(t=B("第一项：让匹配质量评分判断值是否有效，并向合作伙伴开放", "Ask 1: make the match-quality score judge validity, and open it to partners"),
         how=[B("在服务端维护一张已知无效值的哈希表（空字符串、undefined、null、常见占位邮箱的哈希），命中即标为无效。", "Keep a server-side table of hashes of known invalid values (empty string, undefined, null, common placeholder emails) and flag any hit as invalid."),
              B("SDK 在哈希之前检查明文。它已经在做域名拼写检查，加上占位值判断是同一处代码。", "Have the SDK check plain text before hashing. It already checks for domain typos; a placeholder check belongs in the same code."),
              B("先用这张表在现有日志上做一次离线统计，得到无效值涉及的花费占比，再决定是否开发。", "First run the table over existing logs offline to get the share of spend with invalid values, then decide whether to build.")],
         qa=[dict(q=B("哈希后的值没法验证。", "Hashed values cannot be validated."),
                  a=B("不需要还原。常量哈希查表即可识别；同一个哈希值出现在大量不同的 cookie 上，也能判断为占位值。本研究的三个缺陷里，Sephora 的空值哈希查表即可，Gymshark 的占位邮箱 SDK 拿到的是明文，Crocs 的空对象现有评分已能反映。", "No reversal is needed. A constant hash is found by lookup, and one hash value appearing across a large number of different cookies also marks a placeholder. Of the three defects in this study, Sephora's empty-value hash is a lookup, Gymshark's placeholder email reaches the SDK in plain text, and Crocs's empty object already shows in the current score.")),
             dict(q=B("评分下降会引来广告主投诉。", "Scores will drop and advertisers will complain."),
                  a=B("先作为诊断项上线，不计入评分；观察一个季度后再计入。Meta 在 2026 年 9 月就是以新增问题类型的方式上线的。", "Ship it as a diagnostic first without counting it in the score, and count it after a quarter. Meta shipped its version in September 2026 as new issue types.")),
             dict(q=B("开放质量数据涉及权限和合规。", "Opening quality data raises permission and compliance questions."),
                  a=B("由广告主的访问令牌授权，合作伙伴只能读到自己代管的像素。mParticle 读取 Meta 质量数据就是这种方式。", "Authorise through the advertiser's access token so that a partner reads only the pixels it manages. That is how mParticle reads Meta's quality data.")),
             dict(q=B("免托管的服务端方案成本高，Meta 的一键方案也被指出有重复发送的问题。", "A server path with no hosting is costly, and Meta's one-click option is criticised for sending events twice."),
                  a=B("这一条只请求评估，不请求承诺。可以先从合作伙伴托管做起。", "This part asks only for an assessment, not a commitment. Partner hosting can come first."))],
         stop=B("如果离线统计显示无效值涉及的花费占比低于 1%，有效性校验降为低优先级。如果内部已有未公开的质量接口，请求改为公开文档。", "If the offline count shows invalid values on under 1% of spend, validity checking drops to low priority. If an unpublished quality interface already exists, the ask becomes publishing its documentation.")),
    dict(t=B("第二项：把隐私设置和自动采集开关补进 TikTok 的模板", "Ask 2: add privacy settings and an automatic-collection switch to TikTok's templates"),
         how=[B("GTM 网页模板：加 LDU 字段、同意字段、关闭自动采集的开关；广告主没填去重 id 时自动生成并写入数据层。", "GTM web template: add an LDU field, a consent field and a switch for automatic collection; generate a dedup id when the advertiser leaves it blank and write it to the data layer."),
              B("GTM 服务端模板：透传事件里的 LDU。", "GTM server template: pass through LDU from the event."),
              B("合作伙伴：mParticle 加 LDU 设置，Tealium 加同意映射，Segment 的文档补上与网页像素去重的做法。", "Partners: an LDU setting in mParticle, a consent mapping in Tealium, and dedup guidance against the web pixel in Segment's documentation.")],
         qa=[dict(q=B("模板是合作伙伴维护的，我们改不了。", "Partners maintain the templates; we cannot change them."),
                  a=B("两个 GTM 模板在 TikTok 自己的代码仓库里。其余三家的 Meta 模板已有同样的设置项，对方的改动量小。", "The two GTM templates are in TikTok's own repositories. The other three partners already have the same settings in their Meta templates, so the change on their side is small.")),
             dict(q=B("LDU 会减少可用信号，影响投放效果。", "LDU reduces usable signal and hurts delivery."),
                  a=B("请求的是把设置项放进模板，是否开启仍由广告主决定。现在是广告主想设也没有地方设。Sephora、Samsung、State Farm 已经给 Meta 设了。合规风险在广告主一侧累积，最坏的结果是像素被整个下线。", "The ask is to put the setting in the template; whether to switch it on stays with the advertiser. Today an advertiser who wants to set it has nowhere to do so. Sephora, Samsung and State Farm already set it for Meta. Compliance risk builds up on the advertiser's side, and the worst outcome is the pixel being removed altogether.")),
             dict(q=B("自动生成的去重 id 可能和服务端的 id 不一致，反而去重失败。", "An auto-generated dedup id may not match the server-side id, and deduplication fails."),
                  a=B("这个担心成立。所以只在广告主没填时生成，并把生成的 id 写入数据层供服务端读取。Tealium 的模板就是这样做的，Crocs 两条通道的 id 因此一致。", "The concern is valid. So generate only when the advertiser left it blank, and write the generated id to the data layer for the server side to read. Tealium's template works this way, which is why Crocs's ids match on both paths.")),
             dict(q=B("受监管行业默认关闭自动采集会降低匹配率。", "Switching automatic collection off by default for regulated sectors lowers match rates."),
                  a=B("TikTok 帮助中心已经建议这些行业使用手动匹配。默认值和自己的建议保持一致。", "TikTok's help centre already recommends manual matching for these sectors. The default would simply agree with that advice."))],
         stop=B("如果内部数据显示经这些模板接入的花费占比很低（大客户多为自定义代码），这一项改为文档和诊断提示，不改模板。", "If internal data shows that little spend comes through these templates (large accounts mostly use custom code), this becomes documentation and diagnostic prompts rather than template changes.")),
    dict(t=B("第三项：调取 12 个账户的数据，并做 3 个对照试点", "Ask 3: a data pull for 12 accounts and three controlled pilots"),
         how=[B("12 个账户，5 个聚合指标：按来源拆分的事件数、去重率、各匹配键的覆盖率和有效率、匹配质量评分、带 LDU 的事件占比。", "Twelve accounts, five aggregate metrics: events by source, dedup rate, coverage and validity per match key, match-quality score, share of events with LDU."),
              B("3 个试点账户完成修复后，比较修复前后的匹配率和归因转化数。", "On three pilot accounts, compare match rate and attributed conversions before and after the fix.")],
         qa=[dict(q=B("账户数据敏感，研究用途调取需要审批。", "Account data is sensitive and a pull for research needs approval."),
                  a=B("只要聚合指标，不要事件明细和用户级数据。也可以由各账户的客户团队自己查，回填一张表。", "Only aggregates are needed, no event detail and no user-level data. Alternatively each account team looks the figures up and fills in one sheet.")),
             dict(q=B("Gymshark、Sephora、Crocs 不是头部花费客户。", "Gymshark, Sephora and Crocs are not top spenders."),
                  a=B("选它们是因为缺陷已经测到、修复量小。头部账户里 Samsung、State Farm、Ulta 可以作为第二批。只做内部数据核对、不需要广告主配合的版本也可以先做。", "They were chosen because their defects are measured and the fixes are small. Among top spenders Samsung, State Farm and Ulta can form a second batch. A version that only checks internal data and needs no advertiser cooperation can go first.")),
             dict(q=B("四周的拆分测试看不出 0.5% 到 8% 的成本差异。", "A four-week split test cannot detect a cost difference of 0.5% to 8%."),
                  a=B("这个意见成立。主指标改为匹配率和归因转化数，它们在修复后几天内就能看到。转化成本作为次要指标；日均转化量不够时延长到八周，或合并三个账户。", "The objection is valid. The primary metrics become match rate and attributed conversions, which show within days of a fix. Cost per conversion is secondary; where daily conversions are too few, run eight weeks or pool the three accounts."))],
         stop=B("如果第 0 到 2 周的数据显示这些账户的服务端事件已经带齐了标识和去重 id，本报告的多数建议不成立，应当停止并说明。", "If the data from weeks 0 to 2 shows that server events on these accounts already carry full identifiers and dedup ids, most recommendations in this report do not hold; stop and say so.")),
]

INDEX_TEXT = {
    "E01": (B("8 个站点的像素版本都是 2.2.1", "All eight sites run pixel version 2.2.1"), B("每个 TikTok 载荷里的版本字段", "The version field in every TikTok payload")),
    "E02": (B("互动会话和落地页浏览事件在 8 个站点上都自动发送", "EngagedSession and LandingPageView are sent automatically on all eight sites"), B("载荷里出现这两个事件的站点数", "Sites whose payloads contain the two events")),
    "E03": (B("6 个站点上报页面结构化数据", "Six sites report page structured data"), B("自动采集端点上出现 Metadata 的站点", "Sites with Metadata on the automatic-collection endpoint")),
    "E04": (B("TikTok 载荷带隐私字段的站点数", "Sites whose TikTok payloads carry a privacy field"), B("在载荷的所有键名里查找同意、LDU、GPC、退出等字样", "Search of every key name in the payloads for consent, LDU, GPC, opt-out and similar")),
    "E05": (B("Meta 事件带 LDU 的数量", "Meta events carrying LDU"), B("Meta 事件请求里数据处理选项含 LDU 的数量。Crocs 另有 1 个不带事件名的请求，所以上一版写的是 14 个请求", "Meta event requests whose data processing option contains LDU. Crocs has one more request with no event name, hence 14 requests in the previous version")),
    "E06": (B("Meta 事件带去重 id 的数量", "Meta events carrying a dedup id"), B("Meta 事件请求里带事件 id 参数的数量", "Meta event requests with an event-id parameter")),
    "E07": (B("TikTok 站点事件带去重 id 的数量", "TikTok site events carrying a dedup id"), B("站点配置的事件（不含 SDK 自动发送的）中带 event_id 的数量", "Site-configured events (SDK-generated ones excluded) with an event_id")),
    "E08": (B("Gymshark 占位邮箱被 SDK 标为有效的载荷数", "Gymshark payloads where the SDK labels the placeholder email valid"), B("邮箱诊断标签为有效且带域名拼写错误标记的载荷", "Payloads whose email diagnostic label is valid with a domain-typo flag")),
    "E09": (B("Sephora 传空字符串哈希的步骤", "Steps where Sephora passes the hash of an empty string"), B("本地调用层抓包中，identify 调用的 external_id 等于空字符串的 SHA-256", "In the local call-level captures, identify calls whose external_id equals the SHA-256 of an empty string")),
    "E10": (B("Sephora 美国抓包中带用户标识的事件", "Sephora events with an identifier in the US captures"), B("站点事件的用户字段里的邮箱、手机号、external_id", "Email, phone and external_id in the user field of site events")),
    "E11": (B("Crocs 上 SDK 读到数据层的加载次数", "Crocs loads where the SDK read the data layer"), B("带数据层检测消息的抓包数，除以带 TikTok Pageview 的抓包数", "Captures with a data-layer detection message, over captures with a TikTok Pageview")),
    "E12": (B("载荷里的合作伙伴标记", "Partner marker in the payloads"), B("TikTok 载荷的合作伙伴字段", "The partner field of TikTok payloads")),
    "E13": (B("Meta 收到哈希的 external_id 的事件数", "Meta events with a hashed external_id"), B("Meta 事件请求里 64 位十六进制的 external_id", "A 64-hex external_id in Meta event requests")),
    "E14": (B("SDK 加载时间（秒）", "SDK load time in seconds"), B("监控端点上报的距导航开始的时间，每个抓包一个值。上一版只写了 Crocs 的最大值和最小值", "Time since navigation start reported to the monitoring endpoint, one value per capture. The previous version quoted only Crocs's maximum and minimum")),
    "E15": (B("广告厂商覆盖率", "Ad-vendor coverage"), B("完整扫描的站点中装了该厂商标签的站点数", "Sites with the vendor's tag among completely scanned sites")),
    "E16": (B("头部广告主中我们抓到像素的数量", "Top spenders where we captured the pixel"), B("完整扫描的头部站点中抓到 TikTok 像素的站点数", "Completely scanned top-25 sites with a captured TikTok pixel")),
    "E17": (B("公开扫描中请求 TikTok 的次数", "Public scans requesting TikTok"), B("urlscan.io 搜索接口，过去 365 天，按主域名", "urlscan.io search API, last 365 days, by registered domain")),
    "E18": (B("带 ttclid 的落地页中请求 TikTok 的次数", "Landing pages with ttclid that requested TikTok"), B("urlscan.io，过去 365 天，网址含 ttclid 的页面", "urlscan.io, last 365 days, pages with ttclid in the address")),
}
SITE_NAMES = {"sephora": "Sephora", "crocs": "Crocs", "gymshark": "Gymshark", "fashionnova": "Fashion Nova", "samsung": "Samsung", "nike": "Nike",
              "statefarm": "State Farm", "ulta": "Ulta", "att": "AT&T", "verizon": "Verizon", "adobe": "Adobe", "doordash": "DoorDash",
              "disneyplus": "Disney+", "walmart": "Walmart", "target": "Target", "capitalone": "Capital One", "tiktok": "TikTok", "meta": "Meta", "google": "Google"}
INDEX_VALUE = {
    "E01": B("8 个站点均为 2.2.1", "2.2.1 on all eight"), "E02": B("8/8 和 8/8", "8/8 and 8/8"), "E04": B("0/8", "0/8"),
    "E08": B("22 个，其中事件端点 10 个", "22, of which 10 on the event endpoint"), "E09": B("商品页、加购、购物车、结账 4 步", "Four steps: product page, add-to-cart, cart, checkout"),
    "E10": B("8 个事件中 0 个", "0 of 8 events"), "E11": B("7/7", "7/7"), "E14": B("Crocs 7 次加载为 13.2 到 54.1，中位 42.3；State Farm 37.7", "Crocs 13.2 to 54.1 over 7 loads, median 42.3; State Farm 37.7"),
    "E16": B("17 个中 3 个（共扫描 22 个）", "3 of 17 (22 scanned)"), "E18": B("106 个中 24 个", "24 of 106"),
}
INDEX_SRC = {"toolkit/out/<site>/*.har": B("美国 IP 抓包", "US-IP captures"), "toolkit/out/gymshark/*.har": B("美国 IP 抓包（Gymshark）", "US-IP captures (Gymshark)"),
             "toolkit/out/sephora/*.har": B("美国 IP 抓包（Sephora）", "US-IP captures (Sephora)"), "toolkit/out/crocs/*.har": B("美国 IP 抓包（Crocs）", "US-IP captures (Crocs)"),
             "toolkit/out-local/sephora/*.calls.json": B("本地调用层抓包（Sephora）", "Local call-level captures (Sephora)"), "report/merge.py": B("合并后的站点矩阵", "Merged site matrix"),
             "data/urlscan_landing.json": B("urlscan.io 采集结果", "urlscan.io collection")}


def _pretty(v):
    import re
    return re.sub(r"\b(%s)\b" % "|".join(SITE_NAMES), lambda m: SITE_NAMES[m.group(1)], v)


def build_index():
    rows = json.load(open(os.path.join(ROOT, "data", "evidence_index.json"), encoding="utf-8"))
    assert all(r["ok"] for r in rows), [r["id"] for r in rows if not r["ok"]]
    assert [r["id"] for r in rows] == sorted(INDEX_TEXT), "index text and verification output differ"
    out = []
    for r in rows:
        claim, how = INDEX_TEXT[r["id"]]
        val = INDEX_VALUE.get(r["id"]) or _pretty(r["got"])
        out.append([r["id"], claim, val, INDEX_SRC[r["src"]], how, S("ok", "已复现", "Reproduced")])
    return out


INDEX = dict(
    intro=B("报告里可以从原始数据重算的 18 组数字，都用一个脚本重新算了一遍，并与报告里的写法逐项比对。18 组全部复现。核对过程中发现并更正了两处：Gymshark 的载荷数，以及 Sephora 空值哈希的出处。",
            "Eighteen sets of numbers in this report that can be recomputed from the raw data were recomputed by one script and compared with what the report states. All eighteen reproduce. The check found and corrected two items: Gymshark's payload count and the source of Sephora's empty-value hash."),
    cols=[B("编号", "No."), B("报告中的说法", "Statement in the report"), B("重算结果", "Recomputed value"), B("数据来源", "Data source"), B("核对方法", "How it is checked"), B("状态", "Status")],
    notes=[
        B("不在索引里的结论：标签管理器的配置（规则数、映射、同意条件）、合规与法律内容、公开资料。它们的出处在研究笔记和公开资料索引里，不能用脚本重算。",
          "Not in the index: tag-manager configuration (rule counts, mappings, consent conditions), compliance and legal content, and public sources. Their sources are in the research notes and the public reference list; a script cannot recompute them."),
        B("服务端回传等级、影响区间和机会规模是推断和假设，没有可核对的原始数据，也不在索引里。",
          "Server-path levels, impact ranges and the opportunity sizing are inferences and assumptions with no raw data to check, so they are not in the index either."),
    ],
)

NEXT_TESTS = dict(
    intro=B("以下三项美国 IP 测试的脚本和操作说明已经写好，本轮没有运行。每一项都写明了结果会改变报告里的哪一条结论。",
            "The script and instructions for the three US-IP tests below are written; none was run this round. Each states which conclusion in this report its result would change."),
    cols=[B("测试", "Test"), B("做什么", "What it does"), B("会改变哪条结论", "Which conclusion it would change")],
    rows=[
        [B("移动端加广告点击参数", "Mobile with ad-click parameters"), B("用 iPhone 的浏览器标识，带 ttclid 进入 8 个有像素的站点，再走一步站内跳转。记录首个事件是否带点击 id、_ttp 和 ttclid 是否写入、跳转后是否还在。", "Enter the eight sites with the pixel using an iPhone user agent and a ttclid, then take one in-site step. Record whether the first event carries the click id, whether _ttp and ttclid are stored, and whether they survive the step."),
         B("R2、R9、R11。如果点击 id 在跳转后丢失，归因损失比桌面端测到的更大。", "R2, R9, R11. If the click id is lost after the step, the attribution loss is larger than measured on desktop.")],
        [B("点击拒绝，以及开启 GPC", "Reject click, and GPC on"), B("在 Sephora、Gymshark、Samsung、Crocs、State Farm、Ulta 上分别点击拒绝，以及带 GPC 信号访问。记录 TikTok 和 Meta 各自还发了什么，是否带 LDU。", "On Sephora, Gymshark, Samsung, Crocs, State Farm and Ulta, click reject, and separately visit with the GPC signal. Record what TikTok and Meta each still send, and whether LDU is set."),
         B("发现 7、R10。现在只知道同意前后的行为，不知道退出用户的数据是否仍然发给了 TikTok。", "Finding 7, R10. Today only before-and-after-consent behaviour is known, not whether an opted-out user's data still reaches TikTok.")],
        [B("样本少的站点重复抓包", "Repeat captures for thin sites"), B("Nike、State Farm、Ulta、Samsung 各做三次完整加载，并补商品页或报价页。Samsung 的规则 12 月 31 日到期，1 月再测一次。", "Three complete loads each for Nike, State Farm, Ulta and Samsung, plus a product or quote page. Samsung's rule expires on 31 December, so test once more in January."),
         B("同页对照表里这四个站点的结论目前各基于 2 到 3 个事件。R8 取决于 Samsung 的规则是否续期。", "The same-page findings for these four sites currently rest on two or three events each. R8 depends on whether Samsung's rule is renewed.")],
    ],
)

ASK2 = dict(t=B("合作伙伴模板：把隐私设置和自动采集开关补进 TikTok 的模板", "Partner templates: add privacy settings and an automatic-collection switch to TikTok's templates"),
            d=B("TikTok 自己维护的两个 GTM 模板加 LDU 和同意字段，服务端模板透传 LDU；mParticle 加 LDU 设置，Tealium 加同意映射；广告主没填去重 id 时由模板生成；受监管行业默认关闭自动采集。", "Add LDU and consent fields to the two GTM templates TikTok maintains, and pass LDU through the server template; an LDU setting in mParticle and a consent mapping in Tealium; have the template generate a dedup id when the advertiser leaves it blank; automatic collection off by default for regulated sectors."),
            recs="R2, R4, R10, R12, R14")
PILOT3 = dict(t=B("第 4 到 8 周：前后对比和拆分测试", "Weeks 4 to 8: before-and-after comparison and split test"),
              d=B("主指标：匹配率、去重率、归因转化数，修复后几天内可见。次要指标：转化成本；日均转化量不够时合并三个账户或延长。", "Primary metrics: match rate, dedup rate and attributed conversions, visible within days of a fix. Secondary: cost per conversion; pool the three accounts or extend where daily conversions are too few."))

FINDING1 = dict(
    t=B("头部广告主的像素缺口集中在 5 个账户，不是普遍现象", "The pixel gap among top spenders is concentrated in five accounts, not general"),
    d=B("AdCurrent 估算的美国前 25 大 TikTok 广告主中扫描了 22 个。按可能的主要投放目标分组后，12 个可能以网页转化为目标，其中 6 个见到像素（我们抓到 Ulta、State Farm、Samsung；第三方扫描另见 Adobe、Disney+、DoorDash），5 个没有（Liberty Mutual、AT&T、Verizon、Capital One、Lego），Allstate 未知。其余 10 个以应用、品牌曝光或自有闭环为主，没有网页像素是合理的。Liberty Mutual、AT&T、Verizon 的证据最强：它们装了 5 到 10 家其他广告厂商的标签，包括 Meta，唯独没有 TikTok。AT&T 的自有采集端点里有 ttclid 和 _ttp 字段，但本次都是空的。分组是推断，浏览器也看不到 Events API，所以这 5 个账户是测量缺口、纯服务端接入，还是出于合规的有意回避，需要客户团队确认。过去一年的公开扫描中，Walmart（205 次）、Target（161 次）、Verizon（155 次）、Capital One（146 次）都是 0 次。",
        "Twenty-two of AdCurrent's modeled top 25 US TikTok advertisers were scanned. Grouped by likely main campaign objective, 12 probably optimise to web conversions; 6 of them show the pixel (Ulta, State Farm and Samsung in our captures; Adobe, Disney+ and DoorDash in third-party scans), 5 do not (Liberty Mutual, AT&T, Verizon, Capital One, Lego) and Allstate is unknown. The other 10 are app-first, brand-led or closed-loop, where no web pixel is to be expected. The evidence is strongest for Liberty Mutual, AT&T and Verizon, which run 5 to 10 other ad vendors, Meta included, but not TikTok. AT&T's first-party collection endpoint has ttclid and _ttp fields, both empty in this capture. The grouping is an inference and the browser cannot see the Events API, so account teams need to confirm whether these five are a measurement gap, a server-only setup or deliberate avoidance for compliance reasons. In public scans from the last year, Walmart (205 scans), Target (161), Verizon (155) and Capital One (146) all show zero."),
    ev=["N", "C", "T", "I"])

LIMITS_NEW = [
    B("头部广告主按投放目标的分组是推断。没有登录 TikTok 创意中心逐个品牌核对，官方案例也不代表全年花费的构成。",
      "The grouping of top spenders by campaign objective is an inference. TikTok's Creative Center was not checked brand by brand with a login, and an official case does not describe a year's spend."),
    B("模板审计只读了公开源码和文档，没有在各平台的界面里实际配置，结论对应 2026-12-23 的版本。",
      "The template audit read public source and documentation only; nothing was configured in the platforms' interfaces, and the findings reflect the versions of 2026-12-23."),
    B("影响区间的幅度几乎都是没有公开证据的假设（见公开证据分级表）。",
      "The magnitude of almost every impact range is an assumption with no public evidence behind it (see the graded evidence table)."),
]
LIMIT_US = B("本轮没有做新的美国 IP 抓包。点击拒绝和开启 GPC 后的行为、移动端和带点击参数的落地页、样本少的站点的重复抓包，测试脚本已经写好但没有运行。Shopify 结账页的网页像素、应用内浏览器、购买事件仍然没有测。",
             "No new US-IP captures were made this round. For behaviour after a reject click or with GPC on, mobile landings with click parameters and repeat captures on thin sites, the test script is written but was not run. The web pixels on Shopify checkout, in-app browsers and purchase events remain untested.")
METHOD_NEW = [
    B("投放目标分组：用 TikTok 官方案例、站点上的其他广告标签和业务模式，把 22 个头部广告主按可能的主要投放目标分组，只对可能投网页转化的一组计算像素缺口。", "Objective grouping: official TikTok case studies, other ad tags on the site and the business model were used to group the 22 top spenders by likely main objective, and the pixel gap was computed only for the group likely to optimise to web conversions."),
    B("模板审计：读 GTM、Tealium、Segment、mParticle、Shopify 中 TikTok 和 Meta 模板的公开源码和文档，比较去重 id、隐私设置和自动采集开关。", "Template audit: the public source and documentation of the TikTok and Meta templates in GTM, Tealium, Segment, mParticle and Shopify were read to compare dedup id, privacy settings and the automatic-collection switch."),
    B("复核：用一个脚本从原始抓包和采集结果重算报告里的 18 组关键数字，并给每个影响区间背后的公开证据分级。", "Recheck: one script recomputes 18 sets of key numbers in the report from the raw captures and collections, and the public evidence behind each impact range is graded."),
]
REFS_NEW = dict(cat=B("本轮新增：投放目标、合作伙伴模板与证据分级", "Added this round: campaign objectives, partner templates and evidence grades"), items=[
    ("TikTok GTM web template (source)", "https://github.com/tiktok/gtm-template-pixel"),
    ("TikTok GTM Events API server template (source)", "https://github.com/tiktok/gtm-template-eapi"),
    ("Meta Pixel GTM web template (source)", "https://github.com/facebookarchive/GoogleTagManager-WebTemplate-For-FacebookPixel"),
    ("Meta Conversions API GTM server tag (source)", "https://github.com/facebookincubator/ConversionsAPI-Tag-for-GoogleTagManager"),
    ("Tealium: TikTok Pixel tag", "https://docs.tealium.com/client-side-tags/tiktok-pixel-tag/"),
    ("Tealium: TikTok Events connector", "https://docs.tealium.com/server-side-connectors/tiktok-events-connector/"),
    ("Tealium: Facebook Pixel tag", "https://docs.tealium.com/client-side-tags/facebook-pixel-tag/"),
    ("Tealium: Facebook Conversions connector", "https://docs.tealium.com/server-side-connectors/facebook-conversions-connector/"),
    ("Segment: TikTok Conversions destination", "https://segment.com/docs/connections/destinations/catalog/tiktok-conversions/"),
    ("Segment: Facebook Conversions API (Actions)", "https://segment.com/docs/connections/destinations/catalog/actions-facebook-conversions-api/"),
    ("mParticle: TikTok event integration", "https://docs.mparticle.com/integrations/tiktok/event/"),
    ("mParticle: Facebook event integration", "https://docs.mparticle.com/integrations/facebook/event/"),
    ("mParticle: Event Match Quality dashboard", "https://docs.mparticle.com/guides/data-platform/event-match-quality/"),
    ("Shopify help: Meta customer data sharing", "https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-data-sharing"),
    ("TikTok help: Data sharing on the TikTok app on Shopify", "https://ads.tiktok.com/help/article/data-sharing-tiktok-app-shopify"),
    ("TikTok for Business blog: adapting to an evolving ads ecosystem (Advanced Matching, Events API figures)", "https://ads.tiktok.com/business/en-US/blog/evolving-ads-ecosystem-privacy-enhancing-technologies"),
    ("Google: enhanced conversions overview", "https://services.google.com/fh/files/misc/enhanced_conversions_overview.pdf"),
    ("Google: conversion modelling through consent mode", "https://blog.google/products/marketingplatform/360/conversion-modeling-through-consent-mode-google-ads/"),
    ("TikTok Events API: Limited Data Use", "https://business-api.tiktok.com/portal/docs/events-api-v2-limited-data-use/v1.3"),
    ("TikTok case: Walmart Branded Mission", "https://ads.tiktok.com/business/en-US/inspiration/walmart-tiktok-branded-mission"),
    ("TikTok case: Vinted", "https://ads.tiktok.com/business/en-GB/inspiration/vinted-creators-case-study"),
    ("TikTok case: Disney+ France", "https://ads.tiktok.com/business/en/inspiration/disney-france"),
    ("TikTok case: Ulta Beauty", "https://ads.tiktok.com/business/en-US/inspiration/ulta-beauty-tiktok-beauty-month"),
    ("TikTok case: Supercell", "https://ads.tiktok.com/business/en-US/inspiration/supercell-clash-royale-tiktok-one"),
    ("TikTok case: Samsung", "https://ads.tiktok.com/business/en/inspiration/samsung-tiktok-case-study"),
    ("TikTok case: McDonald's", "https://ads.tiktok.com/business/en/inspiration/mcdonalds-genz"),
    ("TikTok case: DoorDash conversion lift", "https://ads.tiktok.com/business/en-US/inspiration/doordash-conversion-lift-case-study"),
    ("TikTok Creative Center: Top Ads", "https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en"),
])


def _append(pair, add):
    return [pair[0] + add[0], pair[1] + add[1]]


def _sub(pair, old, new):
    assert old[0] in pair[0] and old[1] in pair[1], (old, pair)
    return [pair[0].replace(old[0], new[0]), pair[1].replace(old[1], new[1])]


def revise(C, C2, C4):
    D = C4.DEEP
    D["corrections_prev"] = D["corrections"]
    D["corrections"] = CORRECTIONS
    D.update(objective=OBJECTIVE, templates=TEMPLATES, evidence=EVIDENCE, feasibility=FEASIBILITY, nexttests=NEXT_TESTS,
             index=dict(INDEX, rows=build_index()))
    D["asks"][1] = ASK2
    D["pilot"][2] = PILOT3

    C.FINDINGS[1] = FINDING1
    recs = {r["id"]: r for r in C.RECS}
    r7 = recs["R7"]
    r7["problem"] = B("12 个可能以网页转化为目标的头部广告主里，5 个看不到 TikTok 像素，其中 3 个给 Meta 等其他社交平台装了标签。", "Of 12 top spenders likely to optimise to web conversions, five show no TikTok pixel, and three of those tag for Meta and other social platforms.")
    r7["actions"].append(B("客户：确认分组。看这 22 个账户按投放目标的花费占比；或在创意中心按品牌查广告的目标和落地页（需登录）。", "Accounts: confirm the grouping. Read the spend split by objective for these 22 accounts, or look up each brand's ad objectives and landing pages in the Creative Center (login needed)."))
    r4 = recs["R4"]
    r4["evidence"] = _append(r4["evidence"], B(" 模板核对：去重 id 在 TikTok 和 Meta 的 GTM 网页模板里都是可选的手填字段，两家的服务端模板都会自动读取。Tealium 的 TikTok 模板有“生成去重 id”选项，mParticle 默认用消息 id。", " Template check: the dedup id is an optional manual field in both TikTok's and Meta's GTM web templates, and both server templates read it automatically. Tealium's TikTok template has a Generate Event ID option and mParticle defaults to its message id."))
    r10 = recs["R10"]
    r10["evidence"] = _append(r10["evidence"], B(" 模板核对：TikTok 的 GTM 网页模板、GTM 服务端模板和 mParticle 集成里没有 LDU 设置项；Meta 在同样的位置有。", " Template check: TikTok's GTM web template, GTM server template and mParticle integration have no LDU setting; Meta has one in each of those places."))
    r10["actions"].append(B("集成：在 TikTok 自己维护的两个 GTM 模板里加 LDU 和同意字段；请 mParticle 加 LDU 设置，请 Tealium 加同意映射。", "Integrations: add LDU and consent fields to the two GTM templates TikTok maintains; ask mParticle for an LDU setting and Tealium for a consent mapping."))
    r10["evidence"] = _sub(r10["evidence"], B("Crocs 为 0/14。", "0/14 on Crocs."), B("Crocs 的 13 个事件都没有。", "none of 13 events on Crocs."))
    C2.IMPACT["recs"]["R7"]["exposure"] = B("12 个可能以网页转化为目标的头部广告主中，5 个没有像素，1 个未知。", "Of 12 top spenders likely to optimise to web conversions, 5 show no pixel and 1 is unknown.")
    n77 = 0
    for g in C2.LEGAL["absent"]:
        if "公开扫描 77 次中 11 次" in g["seen"][0]:
            g["seen"] = _sub(g["seen"], B("公开扫描 77 次中 11 次", "11 of 77 public scans"), B("公开扫描 78 次中 11 次", "11 of 78 public scans"))
            n77 += 1
    assert n77 == 1
    r15 = recs["R15"]
    r15["evidence"] = _append(r15["evidence"], B(" mParticle 的质量看板读的就是 Meta 的这个接口。", " mParticle's quality dashboard reads exactly this Meta interface."))
    r1 = recs["R1"]
    r1["actions"].append(B("诊断：先用已知无效值的哈希表在现有日志上做一次离线统计，得到涉及的花费占比，再决定开发优先级。", "Diagnostics: first run a table of known invalid hashes over existing logs offline to get the share of spend affected, then set the build priority."))
    C2.IMPACT["anchors"].insert(1, dict(m=B("开启高级匹配与未开启", "Advanced Matching on versus off"), v=B("转化成本低 37%，转化率高 103%", "37% lower cost per action, 103% higher conversion rate"),
                                        src=B("TikTok 官方博客。两群广告主的观察性对比", "TikTok official blog. Observational comparison of two advertiser populations")))
    C2.IMPACT["anchors"].insert(4, dict(m=B("Google 增强转化", "Google enhanced conversions"), v=B("转化率中位数提高 5%（搜索）、17%（YouTube）", "Median conversion rate up 5% on Search, 17% on YouTube"), src=B("Google 官方", "Google, official")))

    # SDK table, parity table and cases: corrected counts and sources
    sdk = D["sdk"]["rows"]
    sdk[4][1] = _sub(sdk[4][1], B("（14 个载荷）", "(14 payloads)"), B("（22 个载荷，其中事件端点 10 个）", "(22 payloads, 10 of them on the event endpoint)"))
    sdk[6][1] = B("Crocs 的 7 次加载距导航开始 13.2 到 54.1 秒，中位 42.3 秒；State Farm 37.7 秒。", "Crocs 13.2 to 54.1 s after navigation start over 7 loads, median 42.3 s; State Farm 37.7 s.")
    par = D["parity"]["rows"]
    assert par[0][0] == "Sephora"
    par[0][5] = S("bad", "美国抓包中未传；本地调用层抓包中是空字符串的哈希", "Not sent in the US captures; hash of an empty string in the local call-level captures")
    par[1][4] = S("warn", "Microsoft 同意状态；Meta 的 13 个事件都不带 LDU（只在容器配置里）", "Microsoft consent state; none of 13 Meta events carries LDU (container config only)")
    cases = {c["key"]: c for c in C.CASES}
    for it in cases["gymshark"]["issues"]:
        if "14 个载荷" in it["t"][0]:
            it["t"] = _sub(it["t"], B("（14 个载荷）", "(14 payloads)"), B("（22 个载荷，其中事件端点 10 个）", "(22 payloads, 10 of them on the event endpoint)"))

    # urlscan: one definition everywhere
    C.VENDOR_NOTES[2] = B("8 个站点两个 IP 都没能完整加载。urlscan.io 过去 365 天的公开扫描显示 DoorDash 229 次中 136 次、Disney+ 78 次中 11 次、Wayfair 64 次中 5 次有 TikTok 请求；Shein 310 次、Temu 814 次、Allstate 119 次、Vinted 58 次、H-E-B 9 次都是 0 次。",
                          "Eight sites could not be loaded completely from either IP. Public urlscan.io scans from the last 365 days show a TikTok request in 136 of 229 DoorDash scans, 11 of 78 Disney+ scans and 5 of 64 Wayfair scans, and in none of 310 Shein, 814 Temu, 119 Allstate, 58 Vinted and 9 H-E-B scans.")
    C.VENDOR_NOTES.append(B("按投放目标重新分组后，头部广告主中可能投网页转化的 12 个里有 6 个见到像素。缺口集中在 Liberty Mutual、AT&T、Verizon、Capital One 和 Lego。",
                            "Regrouped by campaign objective, 6 of the 12 top spenders likely to optimise to web conversions show the pixel. The gap is concentrated in Liberty Mutual, AT&T, Verizon, Capital One and Lego."))
    for g in C2.LEGAL["absent"]:
        if "uber" in g["sites"]:
            g["seen"] = _sub(g["seen"], B("DoorDash 228 次有 135 次", "135 of 228 DoorDash scans"), B("DoorDash 229 次有 136 次", "136 of 229 DoorDash scans"))
    L = D["landing"]
    L["rows"].insert(-1, [B("未进前 25 的站点：Sephora、Crocs、Gymshark、Fashion Nova、Nike、HelloFresh、Wayfair", "Sites outside the top 25: Sephora, Crocs, Gymshark, Fashion Nova, Nike, HelloFresh, Wayfair"), "24, 4, 8, 15, 83, 7, 64",
                          S("ok", "17, 4, 5, 8, 12, 5, 5", "17, 4, 5, 8, 12, 5, 5"), B("与我们的抓包一致。Wayfair 两个 IP 都被拦，只有这里的数据。", "Consistent with our captures. Wayfair was blocked on both IPs, so this is the only data for it.")])
    L["rows"].insert(-1, ["Shein, Temu", "310, 814", S("bad", "0", "0"), B("两个 IP 都被拦。两家以应用为主。", "Blocked on both IPs. Both are app-first.")])
    L["notes"].append(B("本报告所有的 urlscan 数字现在用同一个口径：过去 365 天，按主域名，包含所有子域名和页面。网址里带 tiktok 字样（例如来源参数）的被扫描页面，在这 32 个品牌下一个也没有。",
                        "Every urlscan figure in this report now uses one definition: the last 365 days, by registered domain, all subdomains and pages included. Not one scanned page under these 32 brands has the word tiktok in its address, as a source parameter for instance."))

    Z = D["sizing"]
    for r in Z["prows"]:
        if r[1] == "AT&T, Verizon, Liberty Mutual, Capital One, Target, Walmart":
            r[1] = B("AT&T、Verizon、Liberty Mutual、Capital One；Lego 待核实", "AT&T, Verizon, Liberty Mutual, Capital One; Lego to verify")
            break
    else:
        raise AssertionError("sizing row not found")

    i14 = next(n for n, l in enumerate(C.LIMITS) if l[0].startswith("本轮没有做新的美国 IP 抓包"))
    C.LIMITS[i14] = LIMIT_US
    C.LIMITS.extend(LIMITS_NEW)
    C.METHOD["steps"].extend(METHOD_NEW)
    C2.REFS.append(REFS_NEW)
    C.SUBTITLE = B("广告供应商分布、信号质量、合规环境、产品对标、证据分级与 TikTok 优化建议", "Ad-vendor distribution, signal quality, compliance context, product benchmarks, evidence grades and TikTok optimisation priorities")
    C.BOTTOM_LINE = _sub(C.BOTTOM_LINE, B("头部广告主不装像素的原因，一部分是自有闭环或以应用为主，一部分与行业监管和对 TikTok 的数据顾虑有关。", "Top spenders without a pixel are partly closed-loop or app-first businesses, and partly held back by sector regulation and data concerns specific to TikTok."),
                         B("头部广告主里，没有网页像素的多数是以应用、品牌或自有闭环为主的广告主；真正的缺口是 5 个可能投网页转化的账户，以金融和电信为主。", "Among top spenders, most of those without a web pixel are app-first, brand-led or closed-loop; the real gap is five accounts likely to optimise to web conversions, mainly in finance and telecom."))
    C.BOTTOM_LINE = _sub(C.BOTTOM_LINE, B("合作伙伴模板的默认值和采用率。", "defaults in partner templates and adoption."), B("合作伙伴模板里缺少的隐私设置项和采用率。", "the privacy settings missing from partner templates, and adoption."))
