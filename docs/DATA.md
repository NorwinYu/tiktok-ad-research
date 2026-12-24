# 数据字典

路径相对于项目根目录。各文件夹的规模见 PDF 附录 A。

## 1. 原始数据 `data/raw/`

### 1.1 `captures/us-funnel/`：美国 IP 漏斗抓包

2026-12-22，洛杉矶数据中心 IP（144.168.61.6，AS25820），桌面 Chrome 有头模式。17 个站点，76 个 HAR。

- 子文件夹用短名的（`sephora`、`crocs`、`gymshark`、`fashionnova`、`samsung`、`nike`、`statefarm`、`ulta`、`hellofresh`）是有像素的站点的漏斗和深层页。
- 子文件夹用域名的（`apple.com`、`att.com`、`capitalone.com`、`dollartree.com`、`libertymutual.com`、`target.com`、`uber.com`、`ulta.com`、`verizon.com`）是头部广告主的首页和深层页。`ulta` 和 `ulta.com` 是同一个站点。
- `proxy-b1/` 是同一 IP 下首页扫描的截图和记录（每个站点一个 `.json` 和若干 `.png`），没有 HAR。
- 每个站点文件夹里的 `.ttclid` 是该站点使用的测试点击 id。

文件名：`[r2-]s<步骤号>[后缀]-<步骤名>.<类型>`

| 部分 | 含义 |
| --- | --- |
| `r2-` 前缀 | 当天第二遍抓包（63 个 HAR）。没有前缀的是第一遍（13 个 HAR）。两遍都计入 76 次。 |
| `s0` 到 `s8` | 漏斗步骤：s0 落地、s1 同意后、s2 品类、s3 搜索、s4 商品页、s5 加购、s6 购物车、s7 结账起点、s8 填写联系信息页。各站点实际走到哪一步不同。`x` 是单独的点击同意一步（Gymshark）。 |
| 后缀 `b`、`c` | 同一步的再次抓包，或点击同意之后的同一页。 |

| 类型 | 内容 |
| --- | --- |
| `.har` | 这一步的全部网络请求（含请求体）。 |
| `.state.json` | 抓包结束时的页面状态：网址、cookie、同意平台状态、浏览器标识、视口、GPC。 |
| `.events.json`、`.events.txt` | `parse_har.py` 从 HAR 解析出的 TikTok 事件和数据质量标记。 |
| `.open.txt` | 打开页面时的命令输出。 |
| `.png` | 页面截图。 |

Crocs 和 Fashion Nova 文件夹里还有不带 HAR 的文件：`pw-events*.json`、`events-checkout*.json` 是 `scripts/capture/runs/` 里几次 Playwright 运行记录下的事件，`fn_s*.png`、`t*.png`、`u*.png`、`*-pw.png` 是这些运行的截图。

### 1.2 `captures/us-conditions/`：美国 IP 条件测试

2026-12-23，同一个 IP。8 个站点，76 个 HAR。文件类型同上。

文件名：`r3-<条件>-<序号>[后缀]-<页面>.<类型>`

| 条件代码 | 含义 | HAR 数 |
| --- | --- | --- |
| `m` | iPhone 浏览器标识、390 宽视口，网址带测试点击 id | 18 |
| `gpc` | 开启 GPC（请求头加页面内信号） | 12 |
| `rej` | 点击拒绝，或在页面的隐私选项里退出；`2a-open`、`2b-confirm` 是打开选项和确认两步 | 19 |
| `rep1`、`rep2`、`rep3` | 桌面，全新会话，重复 3 次 | 27 |

页面：`land` 或 `home` 是落地页，`deep` 是第二个页面，`after` 是点击之后的同一页，`accept` 是点击同意之后。

根目录下另有四个文件：`summary.json` 和 `summary.md` 是 `summarize_us_conditions.py` 的输出；`NOTES.md` 和 `REPORT.md` 是执行方的操作记录和报告，按交回时的原样保留，里面的路径是整理前的旧路径（见第 4 节）。

### 1.3 `captures/local-calls/`：本地调用层抓包

2026-12-22，上海 IP。Sephora、Crocs、Gymshark，共 16 步。文件名 `s<步骤号>-<步骤名>.calls.json` 和 `.calls.txt`，内容是站点代码传给各厂商 SDK 的调用和参数。

### 1.4 `homepage-scans/`：本地首页扫描

2026-12-22，上海 IP，32 个站点。文件名 `<站点>.<页面>.<类型>`，页面是 `home` 或 `pdp`（商品页，4 个站点）。`.requests.json` 是全部请求的列表，`.state.txt` 是页面状态，`.open.txt` 是命令输出。

### 1.5 `tag-containers/`：标签管理容器

Sephora、Crocs、Gymshark、Fashion Nova、Samsung 五个文件夹，内容是从站点公开加载的地址下载的容器文件（GTM 的 `gtm.js`、Tealium 的 `utag.*.js`、Adobe Launch 的规则文件等）和整理出的标签清单。

### 1.6 `traffic/`

`semrush/` 是 21 个域名的 Semrush 免费概览页（`<域名>.html`，数据月份为 2026 年 11 月）。`similarweb/` 是抓取 Similarweb 时返回的页面，11 个站点都是 403。

## 2. 汇总数据 `data/derived/`

| 文件 | 内容 | 由谁生成 |
| --- | --- | --- |
| `local_scan_matrix.json` | 本地首页扫描的站点乘厂商矩阵 | 首页扫描的运行脚本 |
| `urlscan_matrix.json` | urlscan.io 过去 30 天里各厂商主机在被拦截站点上的出现次数 | `scripts/collect/collect_urlscan.py` |
| `urlscan_landing.json` | 过去 365 天按品牌主域名的全部公开扫描，以及其中请求 TikTok 的次数 | `scripts/collect/collect_urlscan_landing.py` |
| `us-agent/vendor_matrix.json`、`funnel_matrix.json`、`traffic.json`、`RESULTS.md` | 美国 IP 漏斗抓包批次的厂商矩阵、漏斗和假设验证汇总、流量数据，以及执行方的结果说明（原样保留） | 执行方交回 |
| `evidence_index.json` | 26 组关键数字的重算结果：`id`、`stated`（报告里的写法）、`got`（重算值）、`ok`、`src`（数据位置）、`how`（算法） | `scripts/analyze/verify_claims.py` |
| `logs/` | 采集脚本的运行日志 | 采集脚本 |

## 3. 报告内容 `report/content/`

12 个 JSON 文件，是三份交付物的内容源。每段文字是 `[中文, 英文]` 一对。

| 文件 | 内容 |
| --- | --- |
| `meta.json` | 标题、时间、证据等级和状态的名称 |
| `summary.json` | 范围说明、结论、主要发现 |
| `method.json` | 研究问题、方法、工作步骤、批次、工具、判定规则、脚本和数据清单、复核方式 |
| `vendors.json` | 供应商分布的解读、按投放目标分组、大样本和首页以外的校验 |
| `quality.json` | 埋点评分、漏斗对照、SDK 行为、同页对照、各项测试结果 |
| `signals.json` | 信号如何进入投放模型、服务端回传评估 |
| `compliance.json` | 适用规则、各站点的同意与退出处理 |
| `benchmarks.json` | 产品对标、合作伙伴模板审计 |
| `cases.json` | 站点案例 |
| `recommendations.json` | 15 条建议、影响估算、证据分级 |
| `sizing.json` | 机会规模、三项请求、可行性、试点计划 |
| `appendix.json` | 数字复核索引、没有做的测试、局限、数据来源、公开资料索引 |

站点清单和合并规则在 `report/sites.py` 和 `report/merge.py`。

## 4. 旧路径对照

研究笔记（`docs/notes/`）、执行方的记录和 `archive/` 里的文件写于整理之前，使用旧路径。

| 旧路径或旧名称 | 现在的位置 |
| --- | --- |
| `toolkit/out/` | `data/raw/captures/us-funnel/` |
| `toolkit/out-r3/` | `data/raw/captures/us-conditions/` |
| `toolkit/out-local/` | `data/raw/captures/local-calls/` |
| `data/browser/` | `data/raw/homepage-scans/` |
| `data/tags/` | `data/raw/tag-containers/` |
| `proxy-run/` | `data/derived/us-agent/`（更早的一版在 `archive/us-agent-results-v2/`） |
| `toolkit/r2.sh` | `scripts/capture/funnel_helpers.sh` |
| `toolkit/r3.sh` | `scripts/capture/condition_helpers.sh` |
| `toolkit/README-r3.md` | `scripts/capture/RUNBOOK.md` |
| `toolkit/verify_r2.py`、`verify_r3.py` | `scripts/analyze/summarize_us_funnel.py`、`summarize_us_conditions.py` |
| `data/verify_claims.py`、`data/evidence_index.json` | `scripts/analyze/verify_claims.py`、`data/derived/evidence_index.json` |
| `report/content.py` 到 `content6.py` | 合并为 `report/content/*.json`；旧文件在 `archive/report-content-layers/` |
| `NOTES-tag-deep-dive.md`、`NOTES-public-research.md`、`NOTES-round4.md`、`NOTES-round5.md`、`NOTES-round6.md` | `docs/notes/01-` 到 `05-`，见 `docs/notes/README.md` |
| “r2”“第 2 轮” | 美国 IP 漏斗抓包 |
| “r3”“第 3 轮”“复测”“retest” | 美国 IP 条件测试 |
