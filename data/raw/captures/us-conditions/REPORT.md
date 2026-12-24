# 第三轮测试结果（美国 IP，2026-12-23）

> 出口：144.168.61.6 / Los Angeles, California / AS25820 IT7 Networks（机房 IP）。preflight OK。
> 原始证据：`toolkit/out-r3/<site>/r3-*.{har,state.json,png,events.txt,events.json}`；汇总：`out-r3/summary.json`、`summary.md`；操作记录：`out-r3/NOTES.md`。
> 规则遵守：不登录、不注册、未提交任何表单/个人信息、未下单；每站最多重试一次；被拦截如实记 blocked。

## 0. 工具修正（必须先说）

**问题**：`r3.sh start` 用 `--user-agent` / `--init-script` / `set viewport` / `set headers` 设定移动端或 GPC 模式，但随后 `capture.sh` 每次调用都带 `--headed`，agent-browser 会因此**重新启动浏览器并回退到桌面默认**（首轮 sephora mobile 抓到的 `state` 显示 `mobileUA=False width=1200`）。

**修正**：在 `capture.sh` 的 `MODE=...` 设置后加了一行：

```bash
if [ -n "${KEEP_BROWSER_FLAGS:-}" ]; then MODE=""; fi
```

所有 r3 命令都 `export KEEP_BROWSER_FLAGS=1`。修正后 `sum3` 每个 r3-m-* 步骤都是 `mobileUA=True width=390`，r3-gpc-* 是 `gpc(js)=True` 且 `with Sec-GPC header` > 0（例：sephora GPC 首页 288 请求中 256 个带 Sec-GPC）。被作废的第一次 sephora mobile 抓包已删除重做。未修改 `r3.sh` / `verify_r3.py`。

**其它**：
- Sephora 移动端第二步：直连 `/shop/skincare`、`/shop/skin-care-gift-sets` 都是一发请求就被拦（Access Denied）。最终用页面内一个可见的 `/shop/makeup-cosmetics` 链接（JS `element.click()` 触发）进入，完成 `r3-m-2-deep`。首次错误的 `reject()` 无输出行被截断的细节见 NOTES.md。
- `sum3 <site>` 会把同一站点不同 session（如 r3-m-* 与 r3-rej-*）放一起比较 `_ttp` 并提示 distinct values；这是预期（每次 `start` 新会话），不是会话断裂。每个测试内用同一个 session 的步骤 `_ttp` 相同。
- `.ttclid` 标记文件按站点存放，后续不带 ttclid 的 B 轮步骤里 `--ttclid-expected` 仍可能被启用；判断"是否携带 test click id"以 `carrying the test click id n/n` 与 `ttclid` cookie 为准（B 轮应全为 0/-）。

## 1. 测试 A：移动端 + 广告点击参数（8 站，每站 2 步，60s/步）

模式：`start mobile` → iPhone UA、390×844 视口、hook init-script；UA/viewport 已在每个 `r3-m-*` state 中核对为 `mobileUA=True width=390`。

| 站点 | r3-m-1-land TikTok 事件（携带 test click id） | 第一步后 `_ttp` / `ttclid` cookie | r3-m-2-deep TikTok 事件（携带） | 两步 `_ttp` 相同 |
|---|---|---|---|---|
| **sephora** | LandingPageView, Pageview, Metadata, EngagedSession（**4/4**） | 有 / 有 | Click, Pageview, Metadata, Pageview, Lead（**5/5**） | 是 |
| **crocs** | LandingPageView, Pageview, Metadata（**3/3**） | 有 / 有 | EngagedSession, ViewContent, Pageview, Metadata, Download（**5/5**） | 是 |
| **gymshark** | m-1（未同意）**0 事件**；点同意后 `r3-m-1b-accept`：LandingPageView, Pageview, Metadata, EngagedSession（**4/4**） | 同意后出现（m-1 时无） | Pageview, Metadata（**2/2**） | 是（m-1b → m-2） |
| **fashionnova** | **0 事件**（TikTok SDK 已加载、3 个请求，但无事件；`_ttp`/`ttclid` 已写） | 有 / 有 | LandingPageView, ViewContent, EngagedSession, Pageview（**4/4**） | 是 |
| **samsung** | m-1（未同意）**0 事件**；点同意后 `r3-m-1b-accept`：LandingPageView, Pageview, Metadata, EngagedSession（**4/4**） | 同意后出现（m-1 时无） | Pageview, Metadata（**2/2**） | 是（m-1b → m-2） |
| **nike** | LandingPageView, Pageview, EngagedSession（**3/3**） | 有 / 有 | Pageview, ViewContent（**2/2**） | 是 |
| **statefarm** | LandingPageView, Pageview, Metadata, Direct, EngagedSession（**5/5**） | 有 / 有 | Pageview, Metadata, Direct（**3/3**） | 是 |
| **ulta** | LandingPageView, Pageview, Metadata, EngagedSession（**4/4**） | 有 / 有 | Pageview, Metadata（**2/2**） | 是 |

**结论（测试 A）**
- 8 站第一步 `_ttp` 与 `ttclid` cookie 都写入了（gymshark/samsung 是同意后才写）。
- 第一步的 TikTok 事件全部携带测试 click id：sephora 4/4、crocs 3/3、nike 3/3、statefarm 5/5、ulta 4/4；gymshark/samsung 同意后 4/4。Fashion Nova 第一步没有发出事件（0/0），但第二步 4/4 全部携带。
- **第二步仍在带测试 click id**：sephora 5/5、crocs 5/5、gymshark 2/2、fashionnova 4/4、samsung 2/2、nike 2/2、statefarm 3/3、ulta 2/2；两步 `_ttp` 相同（每个站点内）。
- **SEP-3 的 `Lead` 在移动端 + 带 ttclid 的会话里也出现**（sephora 第二步：`Lead` 且携带 click id）。

**各站第二步用的 URL**（`r3-m-2-deep` state 中记录的实际 URL）：
sephora `/shop/makeup-cosmetics`（站内链接点击进入，见 §0）；crocs `/p/classic-clog/10001.html`；gymshark `/products/gymshark-training-straight-leg-legging-leggings-black-aw25`；fashionnova `/products/erin-contrast-ruched-maxi-dress`；samsung 27" Odyssey OLED G8 显示器商品页；nike AJ4 `…/t/air-jordan-4-retro-pink-thunder-womens-shoes-fb96Wvxt/HV0823-001`；statefarm `/insurance/auto`；ulta `/shop/fragrance/all`。

## 2. 测试 B1：点击"拒绝"（桌面，6 站）

流程：`start desktop` → `nav <site> r3-rej-1-land "<首页>"`（不带 TT）→ `reject <site> r3-rej-2-after`；`reject` 打印 `NOTHING CLICKED` 的按 README fallback 走 `choices`（并记 NOTES.md）。

| 站点 | 拒绝路径（实际点的） | 拒绝后 TikTok | 拒绝后 Meta | 备注 |
|---|---|---|---|---|
| **sephora** | 桌面首页**无 consent 横幅**，`reject()` → NOTHING CLICKED；`choices` → 页脚按钮 "Your Privacy Choices"（`#clarip-do-not-sell-link`）→ Clarip iframe 弹窗 "YOUR PRIVACY CHOICES"；面板内容是 **"DO NOT SELL OR SHARE MY PERSONAL INFORMATION (DNSS)" 请求表单**（要提交个人信息） | —（B1 提前结束） | — | 未填表单。`r3-rej-2a-open` 已抓（含 Clarip iframe 加载） |
| **gymshark** | OneTrust 横幅有 "Accept All Cookies / Accept only essential cookies / Let Me Choose"；`reject()` NOTHING CLICKED；文本点击失败（at `usp-revolving_bar` covered）；**JS 点 "Accept only essential cookies"** → 横幅关闭（display:none） | **0 请求 / 0 事件**（rej-2-after、rej-3-deep） | **0 事件** | 无 `_ttp`/`_fbp`；group 只有 essential |
| **samsung** | `reject()` → clicked (css): `truste-consent-required`（TrustArc "Required Only/Reject"） | **0 请求 / 0 事件** | **0 事件** | 无 `_ttp`/`_fbp` |
| **crocs** | `reject()` NOTHING CLICKED；横幅初始**只有 24×24 的 "Close cookie banner" 可见**，Accept All / Reject All / Save and Close 在 DOM 但 0×0；JS 点可见关闭按钮后出现隐私偏好面板（2 个 dialog，有 Dismiss 按钮） | **未完成拒绝**（无证据） | — | 计入未完成；未用该轮数据下结论 |
| **statefarm** | `reject()` NOTHING CLICKED（无横幅/无可见 consent 按钮）；`choices` → 页脚链接 "Do Not Sell or Share My Personal Information" → 跳到 `/customer-care/privacy-security/privacy/california-privacy-rights/do-not-sell`（California Do Not Sell Notice 信息页，2 个 form） | —（B1 提前结束） | — | 未提交表单 |
| **ulta** | `reject()` NOTHING CLICKED；`choices` → 按钮 "Your Privacy Choices" → 隐私偏好中心 dialog（Performance/Advertising 开关开着）→ JS 点 **"Reject Non-Functional"**（两开关变 false）→ **"Confirm My Choices"** → "I Understand" | rej-2b-confirm：requests=4，events `Click,Click`；**rej-3-deep（/shop/fragrance/all）：sdkLoaded=True requests=5，events `Pageview,Metadata`** | rej-2b-confirm：0；**rej-3-deep：PageView ×1，LDU 0/1，event id 1/1** | privacy keys: none；`_ttp` 仍在（第一步落的），ttclid=- |

**要点（B1）**
- 3 站拿到明确"拒绝"后数据（gymshark、samsung、ulta）。
  - **Gymshark / Samsung**：只在必要 cookie 下，**TikTok 0 请求 0 事件，Meta 0 事件**。
  - **Ulta**：通过 "Your Privacy Choices → Reject Non-Functional → Confirm" 后，**下一步深层页 TikTok 仍加载并发了 Pageview + Metadata**（无 click id）；Meta 也仍发 PageView，`LDU` 未标记（0/1）。即退出设置没有拦住 TikTok/Meta 的页面级事件。
- Sephora / State Farm：退出需要提交表单（Clarip DNSS 请求表单 / California Do Not Sell Notice），按 README 未填，B1 到此为止。
- Crocs：自动化只看到可见的关闭按钮，未完成"拒绝全部"的选择，B1 未完成。
- 全部已抓到的 TikTok 事件 `privacy keys=none`（payload 里没有 GPC/consent/opt-out 之类字段）。

## 3. 测试 B2：开启 GPC（桌面，6 站，每站 2 步，不点任何横幅）

模式：`start desktop gpc` → `state` 中 `gpc(js)=True`；`with Sec-GPC header` 计数见下表（两个数字分别是首页/深层页）。

| 站点 | gpc(js) | 带 Sec-GPC 请求数（land / deep） | TikTok（land / deep） | Meta（land / deep） |
|---|---|---|---|---|
| sephora | True | 256 / 6 | 0 / 0 请求，0 / 0 事件 | 0 / 0（deep 被 Access Denied） |
| gymshark | True | 158 / 100 | 0 / 0 | landing 0；**deep：ViewContent ×1，LDU 0/1，event id 1/1** |
| samsung | True | 97 / 165 | 0 / 0 | 0 / 0 |
| crocs | True | 207 / 131 | 0 / 0 | 0 / 0 |
| statefarm | True | 91 / 51 | 0 / 0 | 0 / 0 |
| ulta | True | 439 / 509 | 0 / 0 | 0 / 0 |

**要点（B2）**
- GPC 生效已核对：6 站 `gpc(js)=True`，Sec-GPC 请求头大量出现（>0）。
- **GPC 开启时 6 站都没有任何 TikTok 请求/事件**（sdkLoaded=False）。
- Meta：5 站 0 事件；**Gymshark 深层页仍有 `ViewContent`，没有打 LDU（LDU 0/1）**，event id 有。
- 所有 TikTok 事件 privacy keys 均为 none（因为根本没有事件）。
- Sephora 的 GPC 深层页 `/shop/makeup-cosmetics` 是直连，第一发请求即被拦（** FIRST RESPONSE BLOCKED **），所以那一格是 0 请求（blocked）。

## 4. 测试 C：4 站各重复 3 轮（桌面，无 TT 参数，每轮新 `start desktop`）

| 站点 | 轮次 | r3-repN-1-home TikTok 事件（条数） | r3-repN-2-deep TikTok 事件（条数） | 三轮是否一致 |
|---|---|---|---|---|
| **nike** | rep1 / rep2 / rep3 | LandingPageView, Pageview, EngagedSession（3） ×3 | Pageview, ViewContent（2） ×3 | **3/3 一致**（三处 `_ttp` 各不相同=每轮新会话；每轮内部 home→deep 的 `_ttp` 相同） |
| **statefarm** | rep1 / rep2 / rep3 | LandingPageView, Pageview, Metadata, Direct, EngagedSession（5） ×3 | Pageview, Metadata（2） ×3 | **3/3 一致** |
| **ulta** | rep1 / rep2 / rep3 | LandingPageView, Pageview, Metadata, EngagedSession（4） ×3 | Pageview, Metadata（2） ×3 | **3/3 一致** |
| **samsung** | rep1 / rep2 / rep3 | 同意前 0（0）×3；点 "Accept All"（TrustArc `truste-consent-button`）后：LandingPageView, Pageview, Metadata, EngagedSession（4）×3 | Pageview, Metadata（2）×3 | **3/3 一致** |

- Nike：每轮 deep 都是 `Pageview, ViewContent`（ViewContent 是广告主事件，event_id 有）；home 无 ViewContent。
- State Farm：每轮 deep 都是 `Pageview, Metadata`（无 ViewContent）；home 每次 5 个事件。
- Ulta：每轮 home 4 事件、deep 2 事件（Pageview, Metadata）；home 是 `LandingPageView/Pageview/Metadata/EngagedSession`。
- Samsung：每轮必须先点 Accept All 才会出现 TikTok（同意前 0 事件）；deep 只有 `Pageview, Metadata`，无 ViewContent（与第二轮 T5 一致）。
- 3 轮事件名/条数/请求数完全稳定（nike home 的 TikTok 请求数 8/7/7，其余相同；事件名集合与条数没有变化）。Meta 事件也一致（nike home PageView；deep ViewContent, PageView 等）。

## 5. 一页结论

1. **测试 A（移动端 + ttclid）**：8 站移动端第一步都写了 `_ttp` 与 `ttclid` cookie（gymshark/samsung 在同意后才写）。能发出事件的站，第一步事件全部带 test click id；**第二步（站内深层页）仍全部带 test click id**（sephora 5/5、crocs 5/5、gymshark 2/2、fashionnova 4/4、samsung 2/2、nike 2/2、statefarm 3/3、ulta 2/2），两步 `_ttp` 相同。Fashion Nova 第一步 0 事件但 cookie 已写、第二步 4/4 带 click id。
2. **测试 B1（拒绝）**：
   - 明确拒绝后（Gymshark "Accept only essential cookies"；Samsung TrustArc required-only）：**TikTok 0 请求 0 事件；Meta 0 事件；无 `_ttp`/`_fbp`**。
   - Ulta 经 "Your Privacy Choices → Reject Non-Functional → Confirm" 后：下一步深层页 **TikTok 仍加载并发送 Pageview, Metadata**（1 次 5 个请求；无 click id），Meta 仍发 PageView（**LDU 0/1**，未标记）。
   - Sephora、State Farm 的退出入口导向**要求提交个人信息的表单/权利请求页**，按规则未填 → B1 未完成。Crocs 横幅只露出关闭按钮，未完成拒绝选择。
3. **测试 B2（GPC）**：6 站 `gpc(js)=True`、Sec-GPC 头大量出现（有效）。**6 站均无任何 TikTok 请求/事件**。Meta 5 站 0 事件；Gymshark deep 仍发 `ViewContent`（**未带 LDU**，event id 有）。
4. **测试 C（重复 3 轮）**：Nike / State Farm / Ulta / Samsung 三轮完全稳定，与第二轮结论一致（Nike deep 有 ViewContent；State Farm、Ulta、Samsung deep 只有 Pageview+Metadata；Samsung 必须同意后才加载）。
5. **TikTok 事件 payload 的 privacy keys**：所有抓到的 TikTok 事件均为 `privacy keys=none`（无 GPC / consent / opt-out 字段）。

## 6. 文件清单

- `out-r3/summary.json`、`out-r3/summary.md`：`verify_r3.py` 生成的全部站点逐步摘要（含 events、requests、cookies、GPC header 计数、LDU 等）。
- `out-r3/NOTES.md`：工具修正与 B1 实际操作记录（每站点了什么、哪里停）。
- `out-r3/<site>/r3-*.har|.state.json|.png|.events.txt|.events.json|.open.txt`：原始抓包（8 站）。
- `out-r3/REPORT.md`：本报告。

> 说明：`summary.json` 的 `blocked` 字段只根据 HAR 第一条响应的 status 判断，它不是严格的"整页被拦"；本报告里的 blocked 以 state 的 title（Access Denied / Security verification）为准。
