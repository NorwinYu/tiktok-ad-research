# 美国 IP 条件测试运行手册

条件测试有三项，都是只读的页面访问和抓包：A 移动端加广告点击参数，B 拒绝和 GPC，C 重复会话。三项已在 2026-12-23 从美国 IP 运行过一次，结果在 `data/raw/captures/us-conditions/`。还没有做的是 Samsung 1 月的重测，以及 Sephora、State Farm、Crocs 的页面退出流程。
预计总时长 1.5 到 2 小时。结果写在 `data/raw/captures/us-conditions/`，不会改动漏斗抓包 `data/raw/captures/us-funnel/`。

下文中的 `<项目>` 指项目根目录（本机为 `/Users/binghong/tiktok-ad-research`）。

## 规则

- 不登录，不注册，不提交任何表单，不填写任何个人信息，不下单。
- 每个站点最多重试一次。被拦截（403、验证码、空白页）就用 `note` 记下来，换下一个站点。
- 每条命令都以 `source <项目>/scripts/capture/condition_helpers.sh` 开头（每次 shell 调用都是新进程）。
- 每个站点、每种模式开始前都要用 `start`，不要用漏斗抓包的 `fresh`。浏览器标识和 GPC 只在启动时生效。
- `start` 会打印浏览器实际的状态（是否移动端、宽度、GPC）。和预期不一致就停下来报告，不要继续。
- `condition_helpers.sh` 默认设置 `KEEP_BROWSER_FLAGS=1`，不要取消这个变量：没有它，每次抓包都会用默认参数重启浏览器，移动端和 GPC 的设置会丢失。每步抓包后的 `.state.json` 里有 `ua`、`vw` 和 `globals.gpc`，用来确认设置仍然有效。
- 代理：如果代理不是系统级的，在每条命令前加 `PROXY=http://127.0.0.1:<端口>`。
- 每步默认等待 60 秒，因为在这个出口下 TikTok 和 Meta 的首个事件常在 40 秒左右才发出。不要缩短。

## 开始前

```bash
PROXY=http://127.0.0.1:<端口> bash <项目>/scripts/capture/preflight.sh   # 必须看到 PREFLIGHT OK
```

## 命令速查

| 命令 | 作用 |
|---|---|
| `start desktop` / `start mobile` / `start desktop gpc` | 关闭并重新启动一个干净的浏览器。mobile 用 iPhone 的浏览器标识和 390 宽的视口；gpc 同时设置 `Sec-GPC: 1` 请求头和 `navigator.globalPrivacyControl` |
| `nav <站点> <步骤名> <网址>` | 打开网址，等 60 秒，抓包 |
| `accept <站点> <步骤名>` / `reject <站点> <步骤名>` | 点击同意横幅上的“全部接受”或“全部拒绝”，再抓包。打印 `NOTHING CLICKED` 表示没找到按钮 |
| `choices` | 列出通往退出设置的链接和按钮（页脚的 Do Not Sell or Share、Your Privacy Choices、Cookie 设置） |
| `clk <站点> <步骤名> '<正则>'` | 点击无障碍文本匹配正则的第一个元素，再抓包 |
| `links <子串>` | 列出当前页上包含该子串的链接，用来找商品页 |
| `sum3 <站点>` | 打印该站点每一步的摘要 |
| `sum3` | 汇总全部站点，写出 `us-conditions/summary.json` 和 `summary.md` |
| `note <站点> "<文字>"` | 往 `us-conditions/NOTES.md` 追加一行 |

步骤名必须以 `r3-` 开头（条件测试这一批的批次代码），按下面给出的名字写，汇总脚本靠它识别。

`$TT` 是测试用的广告点击参数（`ttclid=E.C.P.TESTCLICKID123` 等），只加在每个站点的第一个网址后面。

## 测试 A：移动端加广告点击参数（8 个站点，每站 2 步）

要回答的问题：移动端从 TikTok 广告进站，第一个事件是否带点击 id；`_ttp` 和 `ttclid` 两个 cookie 是否写入；站内再走一步后点击 id 是否还在。

```bash
source <项目>/scripts/capture/condition_helpers.sh
start mobile
nav sephora r3-m-1-land "https://www.sephora.com/?$TT"
nav sephora r3-m-2-deep "https://www.sephora.com/shop/skincare"
sum3 sephora
```

其余站点同样两步，网址如下。第二步的网址失效时，在第一步之后用 `links` 找一个当前有效的同类页面。

| 站点 | 第一步（加 `?$TT`） | 第二步 | 备注 |
|---|---|---|---|
| sephora | https://www.sephora.com/ | https://www.sephora.com/shop/skincare | |
| crocs | https://www.crocs.com/ | https://www.crocs.com/p/classic-clog/10001.html | |
| gymshark | https://www.gymshark.com/ | 用 `links /products/` 找一个商品页 | 第一步之后先 `accept gymshark r3-m-1b-accept`，像素受同意控制 |
| fashionnova | https://www.fashionnova.com/ | https://www.fashionnova.com/products/erin-contrast-ruched-maxi-dress | |
| samsung | https://www.samsung.com/us/ | 用 `links /us/` 找一个产品页 | 第一步之后先 `accept samsung r3-m-1b-accept`，像素在点击同意后才加载 |
| nike | https://www.nike.com/ | 用 `links /t/` 找一个商品页 | |
| statefarm | https://www.statefarm.com/ | https://www.statefarm.com/insurance/auto | |
| ulta | https://www.ulta.com/ | https://www.ulta.com/shop/fragrance/all | |

每个站点看 `sum3` 输出里的三处：
1. 第一步 `carrying the test click id` 是否大于 0。
2. 第一步和第二步的 `cookies: _ttp=… ttclid=…` 是否都有值，`_ttp` 是否相同。
3. 第二步 `carrying the test click id` 是否仍大于 0。

## 测试 B：点击拒绝，以及开启 GPC（6 个站点，每站两种条件）

要回答的问题：用户拒绝或发出 GPC 信号后，TikTok 和 Meta 各自还收到什么，Meta 是否带 LDU，TikTok 是否带任何隐私字段。

站点：sephora、gymshark、samsung、crocs、statefarm、ulta。首页和深层页的网址同测试 A，不加 `$TT`。

**B1 拒绝**

```bash
source <项目>/scripts/capture/condition_helpers.sh
start desktop
nav gymshark r3-rej-1-land "https://www.gymshark.com/"
reject gymshark r3-rej-2-after
nav gymshark r3-rej-3-deep "<商品页网址>"
sum3 gymshark
```

`reject` 打印 `NOTHING CLICKED` 时，说明横幅上没有拒绝按钮（美国站点常见）。按下面的顺序处理：
1. 运行 `choices`，找页脚的 “Do Not Sell or Share My Personal Information” 或 “Your Privacy Choices”。
2. 用 `clk <站点> r3-rej-2a-open '<该链接的文字>'` 打开设置面板。
3. 再运行 `choices`，把销售、共享、定向广告相关的开关关掉（需要时用 `clk`），最后点确认或保存，步骤名用 `r3-rej-2b-confirm`。
4. 如果面板要求填写邮箱或表单才能退出，不要填写。用 `note` 记下“退出需要提交表单”，这一站的 B1 到此为止。
5. 用 `note <站点> "..."` 记下实际点了什么。

**B2 开启 GPC**（不点任何横幅）

```bash
source <项目>/scripts/capture/condition_helpers.sh
start desktop gpc
nav gymshark r3-gpc-1-land "https://www.gymshark.com/"
nav gymshark r3-gpc-2-deep "<商品页网址>"
sum3 gymshark
```

`sum3` 里 `gpc(js)=True` 且 `with Sec-GPC header` 大于 0 才算有效。任一项不满足，这次运行作废并报告。

每个站点看：`TikTok: … requests=… events=…`（拒绝或 GPC 后是否仍有请求和事件）、`privacy keys`、`Meta: … with LDU x/y`。

## 测试 C：样本少的站点重复抓包（4 个站点，每站 3 次全新会话，每次 2 步）

要回答的问题：Nike、State Farm、Ulta、Samsung 的同页对照在漏斗抓包中各只有 2 到 3 个事件，重复三次看是否稳定。

```bash
source <项目>/scripts/capture/condition_helpers.sh
start desktop
nav nike r3-rep1-1-home "https://www.nike.com/"
nav nike r3-rep1-2-deep "<商品页网址>"
# 第二次、第三次：再次 start desktop，步骤名改为 r3-rep2-…、r3-rep3-…
sum3 nike
```

| 站点 | 深层页 | 备注 |
|---|---|---|
| nike | 用 `links /t/` 找商品页 | |
| statefarm | https://www.statefarm.com/insurance/auto | 只打开报价页，不要开始报价流程 |
| ulta | 用 `links /p/` 找商品页；找不到就用 https://www.ulta.com/shop/fragrance/all | |
| samsung | 用 `links /us/` 找产品页 | 每次第一步之后先 `accept samsung r3-repN-1b-accept` |

Samsung 的 TikTok 规则在 2026-12-31 到期。2027-01-02 之后请再测一次，步骤名用 `r3-jan-1-home`、`r3-jan-1b-accept`、`r3-jan-2-deep`。

## 结束

```bash
source <项目>/scripts/capture/condition_helpers.sh
sum3            # 写出 us-conditions/summary.json 和 summary.md
run 25 agent-browser close
```

请交回整个 `data/raw/captures/us-conditions/` 目录（含 `summary.json`、`summary.md`、`NOTES.md` 和各站点的 `.har`、`.state.json`、`.png`）。

## 这套脚本测不到什么

- 移动端是“iPhone 的浏览器标识加 390 宽的视口”，底层仍是桌面版 Chrome。Safari 对 cookie 有效期的限制、TikTok 应用内浏览器的行为测不到。
- 美国数据中心 IP 的同意横幅表现可能和住宅 IP 不同，按州区分的站点会把这个 IP 当作它所在的州。
- 只看浏览器端。站点是否通过服务端把退出用户的数据发给 TikTok，这里看不到。
