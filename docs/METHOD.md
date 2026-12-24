# 研究方法

> 本文件由 `report/build.py` 根据 `report/content/` 生成。要修改请改内容文件后重新生成。中英双语版本见 PDF 报告。


对应 PDF 报告第 2 章和第 16 章。脚本和数据的清单见 `docs/DATA.md`，来源见 `docs/SOURCES.md`。

## 1. 研究问题

1. 这些广告主网站上装了哪些广告供应商的标签？TikTok 像素的覆盖和 Meta、Google 相比如何？
2. 装了 TikTok 像素的站点，发给 TikTok 的信号质量如何（事件覆盖、参数、用户标识、去重、点击 id、同意与退出信号）？和同一页面上 Meta、Google 收到的相比差在哪里？
3. 基于这些观察，TikTok 在产品、合作伙伴模板和客户支持上应该优先改什么，量级多大？

## 2. 方法思路

- 只观察，不干预。用真实浏览器打开公开页面，记录浏览器发出的请求。不登录，不注册，不提交表单，不下单，不填写真实个人信息。
- 三层证据互相印证。网络层：浏览器实际发给各广告厂商的请求和载荷。调用层：站点代码传给各厂商 SDK 的调用队列。配置层：标签管理器容器里的规则。每条结论都标注证据等级。
- 用对照下判断。同页对照：同一次页面加载里比较 TikTok 和 Meta、Google 等收到的内容。条件对照：同一页面在开启和不开启某个条件时比较。这样排除了站点、页面和网络的差异。
- 用公开数据扩大范围。自己的扫描以首页为主，样本小，所以用 urlscan.io 的公开扫描看首页以外的页面，用 HTTP Archive、W3Techs 等大样本数据核对覆盖率。
- 事实和推断分开。服务端回传等级、投放目标分组、影响区间和机会规模是推断或情景算术，正文里单独标明，不混入观察结果。
- 可复核。原始抓包全部保留；26 组关键数字由一个脚本从原始数据重算。

## 3. 工作步骤

| 步骤 | 做法 | 产出 |
| --- | --- | --- |
| 1 选站 | AdCurrent 估算的美国前 25 大 TikTok 广告主，去掉 Google、Microsoft 和 TikTok 自身，得 22 个；加上 10 个在 TikTok 上投放活跃的零售和 DTC 站点。共 32 个。 | report/sites.py |
| 2 首页扫描 | 本地有头浏览器（上海 IP）打开每个站点的美国首页，记录全部第三方请求和页面上的像素状态。美国数据中心 IP 再扫一遍，分同意前、点击同意后和一个深层页，每步等待 60 秒。 | data/raw/homepage-scans/, data/raw/captures/us-funnel/ |
| 3 公开扫描补充 | 被拦截的站点用 urlscan.io 的公开扫描补充。三个来源由 report/merge.py 合并成站点乘厂商的矩阵。 | data/derived/urlscan_matrix.json |
| 4 容器解读 | 下载 Sephora、Crocs、Gymshark、Fashion Nova、Samsung 的标签管理容器，逐条读 TikTok 和其他厂商的规则：触发条件、事件映射、同意条件。 | data/raw/tag-containers/ |
| 5 漏斗抓包 | 带 utm 参数和测试 ttclid 落地，在同一会话内走首页、搜索、品类、商品页、加购、购物车、结账起点，每步等待 60 秒，同意前后分别记录。 | data/raw/captures/us-funnel/ |
| 6 本地调用层抓包 | 上海 IP 下 TikTok 和 Meta 的 SDK 无法加载，站点传给 SDK 的调用留在队列里，可以完整读出。Sephora、Crocs、Gymshark，共 16 步。 | data/raw/captures/local-calls/ |
| 7 载荷解码与同页对照 | 解码 8 个有像素站点发往 TikTok 的全部请求，整理 SDK 自动发送的事件、诊断标签和监控数据。在同一批抓包中逐条核对 Meta、Google、Microsoft、Pinterest 收到的去重 id、隐私信号和用户标识。 | scripts/analyze/parse_har.py |
| 8 条件测试 | 8 个有像素的站点。A：iPhone 浏览器标识带测试点击 id 落地并跳转一步。B：6 个站点分别开启 GPC、点击拒绝，与不做任何操作的对照比较。C：4 个样本少的站点各做 3 次全新会话。每一步都核对浏览器设置是否生效。 | data/raw/captures/us-conditions/ |
| 9 服务端旁证 | 检索全部抓包，找客户数据平台、服务端标签和第一方采集端点中与 TikTok 有关的字段，据此给每个站点的 Events API 接入可能性分级。 | 服务端回传评估一章 |
| 10 首页以外与大样本 | 用 urlscan.io 过去 365 天的公开扫描检查每个品牌主域名下的所有页面；用 HTTP Archive、W3Techs 等大样本数据核对覆盖率。 | data/derived/urlscan_landing.json |
| 11 投放目标分组 | 用 TikTok 官方案例、站点上的其他广告标签和业务模式，把 22 个头部广告主按可能的主要投放目标分组，只对可能投网页转化的一组计算像素缺口。 | report/content/vendors.json |
| 12 模板审计与产品对标 | 读 GTM、Tealium、Segment、mParticle、Shopify 中 TikTok 和 Meta 模板的公开源码和文档，比较去重 id、隐私设置和自动采集开关；对照 Meta 和 Google 的公开产品文档。 | docs/notes/ |
| 13 影响估算与机会规模 | 以公开基准和一个换算区间推出每条建议的量级，给每个区间背后的公开证据分级。是情景算术，不是测量结果。 | report/content/recommendations.json, sizing.json |
| 14 数字复核 | 一个脚本从原始抓包和采集结果重算报告里的 26 组关键数字，与报告逐项比对。 | scripts/analyze/verify_claims.py → data/derived/evidence_index.json |

## 4. 采集批次

| 批次 | 时间与出口 | 浏览器与设置 | 范围 | 数据位置 |
| --- | --- | --- | --- | --- |
| 本地首页扫描 | 2026-12-22，上海 IP | 桌面 Chrome，有头模式 | 32 个站点，36 次页面加载 | data/raw/homepage-scans/ |
| 本地调用层抓包 | 2026-12-22，上海 IP | 桌面 Chrome，有头模式；读取各厂商 SDK 的调用队列 | Sephora、Crocs、Gymshark，16 步 | data/raw/captures/local-calls/ |
| 美国 IP 漏斗抓包 | 2026-12-22 11:39 至 16:55（UTC），洛杉矶数据中心 IP 144.168.61.6（AS25820） | 桌面 Chrome，有头模式；每步等待 60 秒；同意前后分别记录 | 17 个站点，76 次抓包：9 个有像素站点的漏斗和深层页 56 次，9 个头部广告主的首页和深层页 20 次 | data/raw/captures/us-funnel/ |
| 美国 IP 条件测试 | 2026-12-23 14:43 至 16:13（UTC），同一个 IP | A：iPhone 浏览器标识、390 宽视口、测试点击 id。B：GPC 请求头加页面内 GPC 信号，或点击拒绝。C：桌面，全新会话 3 次 | 8 个站点，76 次抓包 | data/raw/captures/us-conditions/ |
| 标签管理容器 | 2026-12-22 | 从站点公开加载的地址直接下载 | Sephora、Crocs、Gymshark、Fashion Nova、Samsung | data/raw/tag-containers/ |
| 公开扫描 | 2026-12-22 和 2026-12-23 | urlscan.io Search API，回看 30 天（按厂商主机）和 365 天（按品牌主域名） | 8 个被拦截站点；32 个品牌 | data/derived/urlscan_matrix.json, urlscan_landing.json |
| 流量数据 | 2026-12-22 | Semrush 免费概览页（2026 年 11 月数据）；Similarweb 返回 403 | 21 个域名 | data/raw/traffic/ |

## 5. 工具

| 工具 | 版本 | 用途 |
| --- | --- | --- |
| agent-browser | 0.37.1 | 命令行驱动本机 Chrome：打开页面、点击、截图、录制 HAR、在页面内执行脚本。首页扫描、漏斗抓包和条件测试都用它。 |
| Google Chrome | 159，有头模式 | 实际加载页面的浏览器。有头模式比无头模式更少被站点防护拦截。 |
| Playwright (playwright-core) | 1.64.1 | 美国 IP 的首页扫描，以及 Crocs、Fashion Nova 需要脚本化点击的漏斗步骤。 |
| scripts/capture/hook.js | 自写 | 页面加载前注入，记录发往广告厂商端点的请求体，作为 HAR 之外的第二个通道。 |
| scripts/capture/snapshot.js, calldump.js | 自写 | 读取页面状态：浏览器标识、视口、广告 cookie（_ttp、ttclid、_fbp 等）、GPC 状态，以及各厂商 SDK 的调用队列。 |
| scripts/capture/gpc.js | 自写 | 让页面读到 navigator.globalPrivacyControl 为 true。Sec-GPC 请求头由浏览器启动参数另行设置。 |
| scripts/analyze/parse_har.py | 自写，Python 3.13 | 从 HAR 中识别各厂商的事件请求，解码 TikTok 载荷，输出事件表和数据质量标记。 |
| scripts/analyze/gtmlib.py | 自写 | 解析 GTM 容器文件里的标签、触发器和变量。 |
| urlscan.io Search API | 公开接口 | 检索公开扫描中对指定主机的请求。 |
| Semrush 免费概览页 | 2026 年 11 月数据 | 访问量、移动端占比、国家占比。 |
| scripts/analyze/verify_claims.py | 自写 | 从原始数据重算 26 组关键数字并与报告比对。 |
| 运行环境 | Python 3.13.5, Node.js 23.11, macOS | 采集、解析和生成报告。 |

## 6. 判定规则

| 判断 | 规则 | 依据的数据 |
| --- | --- | --- |
| 某厂商的标签“观察到” | 一次完整的页面加载中，浏览器向该厂商的像素或事件端点发出过请求（按主机名匹配）。只展示了该厂商投放的广告素材不算。 | HAR、首页扫描的请求记录 |
| “完整扫描” | 至少有一次页面完整加载（本地或美国 IP）。被 403、验证码或地区限制拦截的记为“扫描被拦”，不计入覆盖率的分母。 | report/sites.py |
| “仅第三方扫描见到” | 自己没有完整加载，但 urlscan.io 至少 3 次公开扫描见到对该厂商的请求。 | data/derived/urlscan_*.json |
| 站点事件与 SDK 自动事件 | 以 TikTok 载荷里的事件名区分。SDK 自己发送的 LandingPageView、EngagedSession、EnrichAM、EnrichIpv6、Metadata、Click、Direct、Pf 不算站点埋点。 | TikTok 请求载荷 |
| 去重 id | TikTok 载荷里的 event_id；Meta 请求里的 eid 参数。站点有浏览器端和服务端两条通道而事件没有 id，记为无法去重。 | 同一次加载的 TikTok 和 Meta 请求 |
| 用户标识与无效值 | 载荷里的 email、phone_number、external_id。空字符串的 SHA-256 值和占位邮箱记为无效值。 | TikTok 请求载荷、调用层抓包 |
| 点击 id 保持 | 落地网址带测试 ttclid。事件的回调参数以该测试 id 开头，且 _ttp 和 ttclid 两个 cookie 在下一页仍在，记为保持。 | TikTok 请求载荷、页面状态快照 |
| 隐私字段 | 在 TikTok 载荷的所有键名里查找 consent、limited_data、ldu、gpc、opt_out、do_not_sell、privacy。Meta 请求查 dpo、dpoco、dpost 参数（LDU）。 | TikTok 和 Meta 请求 |
| GPC 生效 | 前提：请求带 Sec-GPC: 1，页面内 navigator.globalPrivacyControl 为 true，逐步核对。判定：该次加载对 TikTok 的请求为 0，而同一页面不开 GPC 的对照有 TikTok 事件。 | 条件测试的 HAR 和页面状态快照 |
| 服务端回传等级 | 按抓包里见到的旁证强弱分级，定义见“服务端回传评估”一章。全部是推断。 | 全部抓包、容器文件 |
| 首个事件时间 | 从抓包开始到该厂商第一个事件请求的秒数。只统计未开启 GPC、两家都发了事件的整页加载。 | 条件测试的 HAR |

## 7. 证据等级

| 代码 | 名称 | 含义 |
| --- | --- | --- |
| N | 网络层 | 美国数据中心 IP（洛杉矶）有头浏览器抓到的真实请求载荷 |
| C | 调用层 | 本地（上海 IP）读取各厂商 SDK 队列，得到站点代码传给 SDK 的调用和参数 |
| F | 容器配置 | 从公开 CDN 下载的标签管理容器代码（GTM、Adobe Launch、Tealium） |
| T | 第三方 | urlscan.io、Semrush、AdCurrent、MediaRadar、Sensor Tower 的公开数据或估算 |
| I | 推断 | 由以上证据推断，未直接观察到 |

## 8. 测试环境

- 美国出口：数据中心 IP 144.168.61.6（洛杉矶，AS25820），桌面 Chrome，有头模式。该出口下 TikTok 和 Meta 的首个事件常在 40 秒左右才发出，所以每步等待 60 秒。
- 本地：上海 IP。TikTok 和 Meta 的 SDK 无法加载，因此可以完整读到站点传给 SDK 的调用队列。
- 移动端测试是桌面 Chrome 加 iPhone 浏览器标识和 390 宽视口，不是真实的 Safari 或应用内浏览器。GPC 测试同时发送 GPC 请求头并在页面内暴露该信号。

## 9. 复核方式

- 数字：scripts/analyze/verify_claims.py 从原始 HAR、调用层抓包和 urlscan 汇总重算 26 组数字（E01 到 E26），与报告里的写法逐项比对，全部一致。生成报告时会再检查这 26 项，并核对覆盖率等汇总数字。
- 条件测试的设置：每一步的页面状态快照都核对过。18 个移动端步骤都是 iPhone 浏览器标识和 390 宽视口；12 个 GPC 步骤的请求都带 GPC 请求头，页面内也能读到这个信号。
- 独立重算：美国 IP 的抓包由部署在美国机器上的执行方按运行手册操作，原始抓包全量交回。报告里的数字都由本研究从原始抓包重算，与执行方的统计一致；没有原始证据的结论不采用。
- 不能用脚本重算的内容：标签管理器的配置、合规与法律内容、公开资料。它们的出处在研究笔记和公开资料索引里。服务端回传等级、影响区间和机会规模是推断和假设，没有可核对的原始数据。

## 10. 没有做的测试

下表列出每项条件测试的完成情况，以及本研究没有做的测试。没有做的部分不在任何结论里当作证据。

| 测试 | 状态 | 结果，或还要做什么 | 涉及的结论 |
| --- | --- | --- | --- |
| 移动端浏览器标识加广告点击参数 | 已完成，8 个站点 | 落地页 27 / 27、下一页 25 / 25 的事件带测试点击 id；cookie 8 / 8 写入并保持。 | R2, R9, R11 |
| 开启 GPC | 已完成，6 个站点 | TikTok 请求为 0。Sephora 的第二页被站点拒绝访问。 | 发现 7、R10 |
| 点击拒绝或在页面上退出 | 完成 3 / 6 | Gymshark、Samsung、Ulta 已测。Sephora 和 State Farm 需要提交表单，Crocs 横幅上的拒绝没有点成，都还要做。 | 发现 7、R10 |
| 样本少的站点重复抓包 | 已完成，4 个站点各 3 次 | 事件列表 3 次一致。 | 发现 5、同页对照表 |
| Ulta 的页面退出重复一次，并补商品页 | 未做 | 退出后仍加载标签的结果只有一次。重复时在退出后等待更久，并刷新当前页。 | R10 |
| Samsung 1 月重测 | 未做，1 月 2 日之后 | 规则 12 月 31 日到期。脚本和步骤名已备好。 | R8 |
| 真实的 Safari 和应用内浏览器 | 未做 | 需要真机。当前的移动端结果不包含 Safari 的 cookie 限制。 | R9 |
| Shopify 结账页、购买事件、State Farm 报价流程 | 未做 | 需要人工操作或下单，本研究没有做。 | R3, R12 |
| 住宅 IP 和其他州的出口 | 未做 | 全部美国 IP 抓包来自同一个加州数据中心 IP。同意横幅和防护在住宅 IP、其他州可能不同。 | 供应商分布、发现 7 |
| 8 个被拦截的站点 | 未做 | Allstate、Vinted、Disney+、H-E-B、DoorDash、Shein、Temu、Wayfair 没有完整加载，只有公开扫描的旁证。 | 供应商分布 |
| 用 TikTok 内部数据核对 | 未做，需要内部权限 | 服务端回传是否送达、事件匹配质量、去重是否成功，只有 Events Manager 能确认。约 12 个账户的内部数据是对本研究最强的验证。 | 发现 6、服务端回传评估、影响估算 |
| 在 TikTok 创意中心逐品牌核对投放目标 | 未做，需要登录 | 头部广告主的投放目标分组是推断。 | 头部广告主分组 |
| 在合作伙伴平台界面里实际配置模板 | 未做 | 模板审计只读了公开源码和文档。 | R6 |
| Similarweb 流量来源 | 未取得 | 11 个站点返回 403。流量数据只用 Semrush 的免费概览页。 | 流量与花费背景 |

## 11. 局限

1. 只能看到浏览器端。Events API、应用内事件、TikTok Shop 都不可见，所以“没有网页像素”不等于“没有测量”。
2. 扫描以首页为主。24 个完整扫描的站点中多数只看了首页和一个深层页，广告落地页上可能另有标签。
3. 美国出口只有一个加州数据中心 IP。同意行为只代表加州；该 IP 下 TikTok 和 Meta 的首个事件常在 40 秒左右才发出，不代表真实用户；DoorDash、Lego、Temu、Shein、Wayfair 等被拦截。
4. 移动端只用桌面 Chrome 加 iPhone 浏览器标识和窄视口测过落地和一步跳转。真实的 Safari（包括它对 cookie 的限制）和应用内浏览器没有测。
5. 结账和支付阶段没有任何站点的 TikTok 事件证据。未下单，Purchase 事件全部未测。
6. Sephora 商品页、加购、购物车的结论只有调用层证据（本地，上海 IP），没有美国 IP 的网络层证据。
7. 样本量小。时序丢失比例（1/3、3/3）来自 6 次加载；HelloFresh 两次扫描结果不一致；Crocs 加购需要人工在普通浏览器中测试。
8. 广告主排名、花费、访问量都是第三方模型估算。
9. TikTok 的一份合作伙伴指南写明 Events API 的 external_id 需要 SHA-256 哈希；像素端是否自动处理没有确认。因此“未哈希”只作为事实记录，不判定为错误。
10. 服务端通道的判断全部是推断。看到的是站点把数据发给了 mParticle、Tealium、EdgeTag，以及其中带有 TikTok 相关字段；没有看到这些平台是否真的转发给 TikTok、转发了哪些事件。
11. 影响估算是情景区间。没有任何账户的投放数据，没有测到购买事件，换算区间（0.3 到 0.8）来自 TikTok 公布的一个跨广告主平均值。数字只用于判断量级和排序。
12. 合规部分不是法律意见。部分案例和金额来自律所、媒体的二手报道，未逐一核对原始文书。法规在快速变化，内容截至 2026-12-23。
13. 退出行为的每个条件只测了一次、两个页面。点击拒绝只在 Gymshark、Samsung、Ulta 上完成；Sephora 和 State Farm 的退出需要提交表单，Crocs 横幅上的拒绝没有点成，这三个站点没有证据。Ulta 退出后仍加载标签是单次观察。
14. Shopify 结账页加载的网页像素（Gymshark 8 个、Fashion Nova 18 个）内容没有抓到，无法确认其中是否包含 TikTok。
15. SDK 行为的结论来自请求载荷，脚本本体没有保存。SDK 是否在其他站点也读取数据层，只能说本次没有看到。
16. urlscan.io 是便利样本，只能知道某次扫描是否请求过 TikTok，读不到事件明细。AT&T、Apple、State Farm、Keytruda 没有数据。
17. 产品对标依据截至 2026-12-23 的公开文档。TikTok 是否已有面向合作伙伴的质量接口没有确认，可能已有而未公开。
18. 机会规模是在假设之上的算术。没有任何账户的花费数据；三个比例都是假设，高低相差 160 倍。
19. 头部广告主按投放目标的分组是推断。没有登录 TikTok 创意中心逐个品牌核对，官方案例也不代表全年花费的构成。
20. 模板审计只读了公开源码和文档，没有在各平台的界面里实际配置，结论对应 2026-12-23 的版本。
21. 影响区间的幅度几乎都是没有公开证据的假设（见公开证据分级表）。
