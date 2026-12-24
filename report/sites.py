# Hand-curated site metadata. Evidence for every field is in docs/notes/01-tag-deep-dive.md.
# scan: full = at least one complete live page load by us (local or US proxy); blocked = no complete live load.
# tiktok: present / inconsistent / thirdparty (not captured by us, seen in public urlscan scans) / absent / unknown
RETAIL = ["零售电商", "Retail & e-commerce"]
DTC = ["服饰美妆 DTC", "Apparel & beauty DTC"]
FIN = ["金融保险", "Finance & insurance"]
TEL = ["电信", "Telecom"]
TECH = ["科技软件", "Tech & software"]
ENT = ["媒体游戏", "Media & gaming"]
PHA = ["医药", "Pharma"]
FOOD = ["餐饮外卖", "Food & delivery"]
MOB = ["出行", "Mobility"]

# key, name, domain, category, AdCurrent rank (None = not in top 25), scan, tiktok, pixel id, tag manager
SITES = [
    ("amazon", "Amazon", "amazon.com", RETAIL, 1, "full", "absent", None, "—"),
    ("walmart", "Walmart", "walmart.com", RETAIL, 2, "full", "absent", None, "—"),
    ("libertymutual", "Liberty Mutual", "libertymutual.com", FIN, 3, "full", "absent", None, "GTM + Tealium"),
    ("target", "Target", "target.com", RETAIL, 4, "full", "absent", None, "GTM + Adobe Launch"),
    ("adobe", "Adobe", "adobe.com", TECH, 5, "full", "thirdparty", None, "—"),
    ("allstate", "Allstate", "allstate.com", FIN, 6, "blocked", "unknown", None, "GTM + Adobe Launch"),
    ("vinted", "Vinted", "vinted.com", RETAIL, 7, "blocked", "unknown", None, "—"),
    ("disneyplus", "Disney+", "disneyplus.com", ENT, 8, "blocked", "unknown", None, "—"),
    ("keytruda", "Keytruda", "keytruda.com", PHA, 9, "full", "absent", None, "GTM"),
    ("att", "AT&T", "att.com", TEL, 10, "full", "absent", None, "GTM + Adobe Launch"),
    ("dollartree", "Dollar Tree", "dollartree.com", RETAIL, 11, "full", "absent", None, "Tealium"),
    ("ulta", "Ulta Beauty", "ulta.com", RETAIL, 12, "full", "present", "CQ2N213C77U8BDE394M0", "GTM + Tealium"),
    ("lego", "Lego", "lego.com", RETAIL, 15, "full", "absent", None, "Adobe Launch"),
    ("verizon", "Verizon", "verizon.com", TEL, 17, "full", "absent", None, "GTM + Adobe Launch"),
    ("capitalone", "Capital One", "capitalone.com", FIN, 18, "full", "absent", None, "GTM + Tealium"),
    ("apple", "Apple", "apple.com", TECH, 19, "full", "absent", None, "—"),
    ("statefarm", "State Farm", "statefarm.com", FIN, 20, "full", "present", "D71VDJJC77U0RAFV66Q0", "GTM"),
    ("supercell", "Supercell", "supercell.com", ENT, 21, "full", "absent", None, "—"),
    ("heb", "H-E-B", "heb.com", RETAIL, 22, "blocked", "unknown", None, "GTM"),
    ("samsung", "Samsung US", "samsung.com/us", RETAIL, 23, "full", "present", "CG3RMEJC77UENQEJPDQ0", "Adobe Launch + Tealium"),
    ("mcdonalds", "McDonald's", "mcdonalds.com", FOOD, 24, "full", "absent", None, "GTM + Adobe Launch"),
    ("doordash", "DoorDash", "doordash.com", FOOD, 25, "blocked", "unknown", None, "—"),
    ("sephora", "Sephora", "sephora.com", DTC, None, "full", "present", "C4E2IGE9UAPKMTRVH0H0", "Adobe Launch + GTM"),
    ("crocs", "Crocs", "crocs.com", DTC, None, "full", "present", "C0UJFC6F998V43B9CQH0", "Tealium + GTM"),
    ("gymshark", "Gymshark", "gymshark.com", DTC, None, "full", "present", "C8PM4U59481U83L7JFP0", "GTM"),
    ("fashionnova", "Fashion Nova", "fashionnova.com", DTC, None, "full", "present", "CNAIAVBC77U398K7PQ10", "GTM + EdgeTag"),
    ("nike", "Nike", "nike.com", DTC, None, "full", "present", "CCUOCJ3C77UDPV42FEH0", "GTM"),
    ("hellofresh", "HelloFresh", "hellofresh.com", FOOD, None, "full", "inconsistent", "C5DGLHNGE0M3SF4IE89G", "GTM"),
    ("uber", "Uber", "uber.com", MOB, None, "full", "absent", None, "GTM + Tealium"),
    ("shein", "Shein", "shein.com", RETAIL, None, "blocked", "unknown", None, "—"),
    ("temu", "Temu", "temu.com", RETAIL, None, "blocked", "unknown", None, "—"),
    ("wayfair", "Wayfair", "wayfair.com", RETAIL, None, "blocked", "unknown", None, "—"),
]

# urlscan.io public scans, last 365 days before 2026-12-23, by registered domain (every subdomain, page and
# scanner country): (scans, scans with a TikTok request). Collected by scripts/collect/collect_urlscan_landing.py.
def _urlscan():
    import json, os
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "derived", "urlscan_landing.json")
    return {k: (v["scans"], v["with_tt"]) for k, v in json.load(open(p, encoding="utf-8"))["brands"].items()}


URLSCAN_TT = _urlscan()
SITE_NOTES = {
    "amazon": ["首页只有自家广告系统请求。过去一年 6602 次公开扫描中 9 次请求了 TikTok，在带联盟标签的商品页上。", "Homepage shows only Amazon's own ad system. Nine of 6,602 public scans in the last year requested TikTok, on affiliate-tagged product pages."],
    "walmart": ["HTML、241 个脚本包、CSP、347 个请求中都没有 TikTok；只有 Criteo 和自有标签。过去一年 205 次公开扫描（含商品页）也是 0 次。", "No TikTok in HTML, 241 bundles, CSP or 347 requests; only Criteo and first-party tags. Also zero in 205 public scans in the last year, product pages included."],
    "libertymutual": ["Meta、Google、Snap、TTD、Amazon 齐全，没有 TikTok（首页 + 车险页，60 秒）。", "Meta, Google, Snap, TTD and Amazon present; no TikTok (home + auto page, 60 s)."],
    "target": ["只有 Google。首页 + 促销页 60 秒内无 TikTok。过去一年 161 次公开扫描（含 24 个商品页）也是 0 次。", "Google only. No TikTok on home + deals page in 60 s. Also zero in 161 public scans in the last year, 24 product pages included."],
    "adobe": ["我们的首页抓包未见任何广告标签（可能受同意控制）。urlscan.io 过去 365 天的 3538 次公开扫描中 672 次请求了 TikTok，包括首页、帮助中心和作品集站。", "No ad tags in our homepage capture (possibly consent-gated). Of 3,538 public urlscan.io scans in the last 365 days, 672 requested TikTok, on the homepage, help centre and portfolio site among others."],
    "allstate": ["页面未完整加载，只看到 GTM 和 Adobe Launch。", "Page did not load completely; only GTM and Adobe Launch seen."],
    "vinted": ["页面未完整加载。", "Page did not load completely."],
    "disneyplus": ["本地被地区限制；过去一年 78 次公开扫描中 11 次有 TikTok 请求，在首页和登录页。", "Region-blocked locally; 11 of 78 public scans in the last year show a TikTok request, on the homepage and login page."],
    "keytruda": ["只有 GTM，未见广告标签。", "GTM only; no ad tags seen."],
    "att": ["8 家广告厂商的标签，没有 TikTok（首页 + 套餐页，60 秒，含点击同意）。", "Eight ad vendors present; no TikTok (home + plans page, 60 s, consent clicked)."],
    "dollartree": ["只有 Tealium，未见广告标签。", "Tealium only; no ad tags seen."],
    "ulta": ["不点同意即加载 TikTok；首页和品类页只有 Pageview。未测漏斗。", "TikTok loads without a consent click; only Pageview on home and category. Funnel not tested."],
    "lego": ["本地只见 Adobe Launch；美国代理被拦。", "Only Adobe Launch seen locally; blocked through the US proxy."],
    "verizon": ["10 家广告厂商的标签，没有 TikTok（首页 + 手机页，60 秒）。", "Ten ad vendors present; no TikTok (home + smartphones page, 60 s)."],
    "capitalone": ["只有 Google 和 Tealium。", "Google and Tealium only."],
    "apple": ["首页和 MacBook Air 页没有任何第三方广告标签。", "No third-party ad tags on the homepage or MacBook Air page."],
    "statefarm": ["首页和车险页只有 Pageview；有自有服务端端点 sst.statefarm.com。", "Only Pageview on home and auto page; first-party endpoint sst.statefarm.com present."],
    "supercell": ["首页未见广告标签。", "No ad tags on the homepage."],
    "heb": ["页面未完整加载。", "Page did not load completely."],
    "samsung": ["点 Accept All 后才加载 TikTok；浏览器端只有 Pageview，电商事件走 Tealium EventStream。", "TikTok loads only after Accept All; browser sends Pageview only, commerce events go through Tealium EventStream."],
    "mcdonalds": ["只有 Google Ads、CM360。", "Google Ads and CM360 only."],
    "doordash": ["两个 IP 都被 403 拦截；过去一年 229 次公开扫描中 136 次有 TikTok 请求，几乎都在商家招募落地页。", "Blocked (403) on both IPs; 136 of 229 public scans in the last year show a TikTok request, almost all on the merchant-acquisition landing page."],
    "sephora": ["深度分析站点。Adobe Launch 中 179 条规则，9 条为 TikTok。", "Deep-dive site. 179 Adobe Launch rules, 9 for TikTok."],
    "crocs": ["深度分析站点。Tealium 官方 TikTok 模板，13 个事件映射。", "Deep-dive site. Tealium's official TikTok template with 13 event mappings."],
    "gymshark": ["深度分析站点。GTM 中 6 个自定义 HTML TikTok 标签，受 OneTrust C0004 控制。", "Deep-dive site. Six custom-HTML TikTok tags in GTM, gated on OneTrust group C0004."],
    "fashionnova": ["深度分析站点。像素由自有服务端端点（EdgeTag 模式）驱动。", "Deep-dive site. Pixel driven by a first-party server-side endpoint (EdgeTag pattern)."],
    "nike": ["首页 Pageview，商品页 ViewContent（带 uuid event_id）。", "Pageview on home, ViewContent with a uuid event_id on the product page."],
    "hellofresh": ["第一次扫描见到像素，第二次整页只加载了 GTM，结果不一致。", "Pixel seen in the first scan; in the second the page loaded GTM only. Inconsistent."],
    "uber": ["点击同意后有 Meta、Google、Microsoft、TTD，没有 TikTok；页面上有一个空的 ttq 对象。过去一年 505 次公开扫描中 6 次请求了 TikTok，主要在 Uber Eats 登录流程。", "After consent: Meta, Google, Microsoft, TTD, no TikTok; an empty ttq object exists on the page. Six of 505 public scans in the last year requested TikTok, mainly in the Uber Eats sign-in flow."],
    "shein": ["两个 IP 都被拦；过去一年 310 次公开扫描中 0 次有 TikTok。", "Blocked on both IPs; 0 of 310 public scans in the last year show TikTok."],
    "temu": ["两个 IP 都被拦；过去一年 814 次公开扫描中 0 次有 TikTok。", "Blocked on both IPs; 0 of 814 public scans in the last year show TikTok."],
    "wayfair": ["两个 IP 都被拦；过去一年 64 次公开扫描中 5 次有 TikTok。", "Blocked on both IPs; 5 of 64 public scans in the last year show TikTok."],
}
