"""Round-6 additions: results of the US-IP retest of 2026-12-23 (mobile user agent with a test click id,
GPC and reject behaviour, repeat captures), three corrections to round-5 statements and the revisions that follow.
build.py calls prepare() before the revise chain and revise() after content5.revise().
Evidence: toolkit/out-r3/, data/NOTES-round6.md, data/verify_claims.py (E19 to E26)."""
from content4 import B, S

OK = lambda zh, en: S("ok", zh, en)
WARN = lambda zh, en: S("warn", zh, en)
BAD = lambda zh, en: S("bad", zh, en)
NA = lambda zh, en: S("na", zh, en)

CORRECTIONS = [
    B("隐私标记（LDU）的作用：上一版的第 7 条发现和建议 R10 暗示，如果广告主像对 Meta 那样给 TikTok 设置 LDU，退出用户的事件就能带限制地保留下来。复测不支持这个说法。开启 GPC 后，Sephora、Crocs、State Farm、Ulta 对 TikTok 和 Meta 同样不再发送，包括给 Meta 设了 LDU 的站点。Meta 收到的 LDU 是对所有访客设置的，不是只给退出用户。给 TikTok 加 LDU 设置是合规上的对齐，不会找回信号。",
      "What the privacy flag (LDU) does: finding 7 and recommendation R10 in the previous version implied that if advertisers set LDU for TikTok as they do for Meta, events from opted-out users would be kept with limits. The retest does not support this. With GPC on, Sephora, Crocs, State Farm and Ulta stop sending to TikTok and to Meta alike, including the sites that set LDU for Meta. The LDU flag Meta receives is set for every visitor, not only for those who opted out. An LDU setting for TikTok is compliance parity; it does not recover signal."),
    B("SDK 加载时间：上一版列出 TikTok SDK 在 Crocs 上 13.2 到 54.1 秒才加载，读起来像 TikTok 特有的问题。复测的 38 次加载里，TikTok 首个事件的中位时间是 41.8 秒，Meta 是 39.9 秒。偏晚来自测试用的机房网络，两家相同。TikTok 比 Meta 晚 3 秒以上的有 13 次，最多 15.3 秒；Meta 比 TikTok 晚 3 秒以上的是 0 次。TikTok 特有的只是这一小段滞后。",
      "SDK load time: the previous version listed the TikTok SDK loading 13.2 to 54.1 seconds in on Crocs, which read like a TikTok-specific problem. Across 38 loads in the retest, the median time to the first TikTok event is 41.8 seconds and to the first Meta event 39.9 seconds. The lateness comes from the datacenter network used for testing and is the same for both. TikTok is 3 seconds or more behind Meta in 13 loads, by 15.3 seconds at most; Meta is never 3 seconds or more behind TikTok. Only that small lag is specific to TikTok."),
    B("头部账户“只有 Pageview”：上一版说我们抓到的 3 个头部账户（Ulta、State Farm、Samsung）在浏览器端都只有 Pageview，没有给出同页 Meta 的对照。复测补上了：State Farm 的车险页和 Ulta 的品类页上，Meta 也只有 PageView；只有 Samsung 的商品页是 TikTok 少于 Meta（Meta 有 Lead 和 ViewContent）。Ulta 的商品页和 State Farm 的报价流程没有测。",
      "\"Pageview only\" on top-spender accounts: the previous version said the three top spenders we captured (Ulta, State Farm, Samsung) send Pageview only in the browser, without giving Meta's events on the same pages. The retest adds them: on State Farm's auto-insurance page and Ulta's category page Meta also gets PageView only; Samsung's product page is the one case where TikTok gets less than Meta (Meta has Lead and ViewContent). Ulta's product pages and State Farm's quote flow were not tested."),
]

CORR_NOTE = B("本版相对上一版有 3 处更正：隐私标记（LDU）的作用、SDK 加载时间的解读、头部账户“只有 Pageview”的同页对照。",
              "This version corrects three statements in the previous one: what the privacy flag (LDU) does, the reading of SDK load time, and the same-page comparison behind \"Pageview only\" on top-spender accounts.")
CORR_SUB = B("上一版中写错或写得不准确的三处，均由美国 IP 复测发现", "Three statements in the previous version that were wrong or imprecise, all found by the US-IP retest")
RETEST_NOTE = B("美国 IP 复测已完成（8 个站点，76 次抓包）。移动端浏览器标识下点击 id 保持；开启 GPC 后 TikTok 收到 0 个事件，Meta 只有 1 个；Ulta 的页面退出选择在单次测试中没有阻止广告标签。",
                "The US-IP retest is done (8 sites, 76 captures). The click id persists under a mobile user agent; with GPC on TikTok receives no events and Meta a single one; on Ulta the on-page opt-out did not stop ad tags in a single test.")

RETEST = dict(
    intro=B("上一版留了三项写好脚本但没有运行的美国 IP 测试。它们在 2026-12-23 运行完毕：8 个有像素的站点，76 次抓包。测试 A 用 iPhone 的浏览器标识带测试点击 id 落地再跳转一步；测试 B 在 6 个站点上分别开启全球隐私控制（GPC）和点击拒绝；测试 C 对样本少的 4 个站点各做 3 次全新会话。下面先说结果是否可信，再说哪些结论变了，最后是逐站点的明细。",
            "The previous version left three US-IP tests scripted but not run. They ran on 2026-12-23: eight sites with the pixel, 76 captures. Test A lands with an iPhone user agent and a test click id, then takes one step; test B switches on Global Privacy Control (GPC) and, separately, clicks reject on six sites; test C repeats three fresh sessions on each of the four thinly sampled sites. This section first says whether the results can be trusted, then which conclusions changed, then gives the detail by site."),
    validity=[
        B("运行环境：2026-12-23 14:49 至 16:13（UTC），出口仍是洛杉矶的机房 IP 144.168.61.6，由代理执行方操作。",
          "Environment: 2026-12-23, 14:49 to 16:13 UTC, through the same Los Angeles datacenter IP 144.168.61.6, run by the proxy operator."),
        B("抓包脚本有一个缺陷，已修复：脚本原先每次抓包都会重启浏览器，移动端和 GPC 的设置因此被悄悄重置。执行方在第一次抓包后发现，修复后作废重做。逐步核对的结果：18 个移动端步骤都是 iPhone 浏览器标识和 390 宽视口；12 个 GPC 步骤的请求都带 GPC 请求头，页面内也能读到这个信号。",
          "The capture script had a defect, now fixed: it used to relaunch the browser on every capture, silently resetting the mobile and GPC settings. The operator caught this after the first capture, fixed it and redid that capture. Checked step by step: all 18 mobile steps show the iPhone user agent and a 390-pixel viewport; all 12 GPC steps send the GPC request header and expose the signal inside the page."),
        B("本节的数字都由本研究从原始抓包独立重算，与执行方自己的统计一致，并已加入数字复核索引（E19 到 E26）。",
          "Every number in this section was recomputed for this study from the raw captures, agrees with the operator's own counts, and is now in the index of rechecked numbers (E19 to E26)."),
        B("GPC 的结果是站点的真实行为，不是工具造成的：对照组（同一页面、不开 GPC、不点任何按钮）里 Sephora、Crocs、State Farm、Ulta 分别发了 4、5、5、4 个 TikTok 事件；开启 GPC 后连请求都没有发起。Sephora、State Farm、Samsung 还写入了各自的 GPC 或隐私类别 cookie。",
          "The GPC results are real site behaviour, not a tool artifact: in the control (same page, GPC off, no button clicked) Sephora, Crocs, State Farm and Ulta sent 4, 5, 5 and 4 TikTok events; with GPC on no request was even attempted. Sephora, State Farm and Samsung also wrote their own GPC or privacy-category cookies."),
        B("局限：每个 GPC 和拒绝条件只跑了一次、两个页面。“移动端”是桌面 Chrome 加 iPhone 浏览器标识和窄视口，不是真实的 Safari 或应用内浏览器。出口是加州机房 IP。只能看到浏览器端。",
          "Limits: each GPC and reject condition ran once, on two pages. \"Mobile\" means desktop Chrome with an iPhone user agent and a narrow viewport, not real Safari or an in-app browser. The exit is a California datacenter IP. Only the browser side is visible."),
    ],
    changed=dict(
        cols=[B("原来的说法", "Earlier statement"), B("复测结果", "Retest result"), B("现在的说法", "Statement now"), B("变化", "Change")],
        rows=[
            [B("点击 id 在会话内保持，只在桌面端验证过", "The click id persists within a session; verified on desktop only"),
             B("移动端浏览器标识下，8 个站点落地页 27 个事件、下一页 25 个事件全部带测试点击 id；_ttp 和 ttclid cookie 在 8 个站点上都写入并保持。", "Under a mobile user agent, all 27 landing events and all 25 next-page events on eight sites carry the test click id; the _ttp and ttclid cookies are written and kept on all eight."),
             B("成立，并扩展到移动端浏览器标识。真实 Safari 和应用内浏览器仍未测。", "Holds, and now extends to a mobile user agent. Real Safari and in-app browsers remain untested."), OK("加强", "Strengthened")],
            [B("隐私信号给了 Meta，没有给 TikTok；补上 LDU 可以带限制地保留退出用户的事件", "Privacy signals reach Meta but not TikTok; adding LDU would keep opted-out users' events with limits"),
             B("开启 GPC 后 6 个站点的 TikTok 请求都是 0，Meta 也只在 Gymshark 上有 1 个事件。Meta 的 LDU 是对所有访客设置的。", "With GPC on, TikTok requests are zero on all six sites and Meta has a single event, on Gymshark. Meta's LDU is set for every visitor."),
             B("退出信号生效后两家同样收不到事件。LDU 是合规对齐，不找回信号。", "Once an opt-out signal applies, neither platform receives events. LDU is compliance parity and does not recover signal."), BAD("更正", "Corrected")],
            [B("退出用户的数据是否仍发给 TikTok：没有证据", "Whether opted-out users' data still reaches TikTok: no evidence"),
             B("GPC：6 个站点都不发。点击拒绝：Gymshark、Samsung 不发。Ulta 在页面隐私选项里退出并确认后，下一页仍加载 TikTok、Meta 等标签。", "GPC: none of six sites sends. Reject click: Gymshark and Samsung do not send. On Ulta, after opting out and confirming in the on-page privacy choices, the next page still loaded TikTok, Meta and other tags."),
             B("浏览器信号在测到的站点上都生效。页面退出流程只测成 3 个站点，其中 Ulta 没有生效（单次测试）。", "The browser signal works on every site tested. The on-page opt-out was completed on three sites only, and did not work on Ulta (single test)."), WARN("新证据", "New evidence")],
            [B("TikTok SDK 加载偏晚（Crocs 13.2 到 54.1 秒）", "The TikTok SDK loads late (13.2 to 54.1 s on Crocs)"),
             B("38 次加载：TikTok 首个事件中位 41.8 秒，Meta 39.9 秒。TikTok 晚 3 秒以上 13 次，Meta 晚 3 秒以上 0 次。", "38 loads: median first TikTok event at 41.8 s, Meta at 39.9 s. TikTok 3 s or more later in 13 loads, Meta in none."),
             B("偏晚来自测试网络，两家相同。TikTok 特有的是一小段额外滞后。", "The lateness comes from the test network and affects both. Only a small extra lag is specific to TikTok."), BAD("更正", "Corrected")],
            [B("抓到的 3 个头部账户在浏览器端只有 Pageview", "The three captured top spenders send Pageview only in the browser"),
             B("State Farm 车险页、Ulta 品类页：Meta 也只有 PageView。Samsung 商品页：TikTok 只有 Pageview，Meta 有 Lead 和 ViewContent（4 次一致）。", "State Farm auto page and Ulta category page: Meta also gets PageView only. Samsung product page: TikTok Pageview only, Meta Lead and ViewContent (4 of 4 loads)."),
             B("TikTok 特有的事件缺口是 Samsung（和 Gymshark 的商品页）。State Farm 和 Ulta 在测到的页面上两家持平。", "The TikTok-specific event gap is Samsung (and Gymshark's product page). On the pages tested, State Farm and Ulta are level."), BAD("更正", "Corrected")],
            [B("Nike、State Farm、Ulta、Samsung 的结论各基于 2 到 3 个事件", "Findings for Nike, State Farm, Ulta and Samsung each rest on two or three events"),
             B("每个站点 3 次全新会话，两个页面的事件列表 3 次完全相同。", "Three fresh sessions per site; the event lists on both pages are identical all three times."),
             B("这 4 个站点的同页对照可以当作稳定结果使用。", "The same-page findings for these four sites can be treated as stable."), OK("加强", "Strengthened")],
            [B("8 个站点的 TikTok 载荷都没有隐私字段", "No TikTok payload on the eight sites carries a privacy field"),
             B("复测的 152 个 TikTok 事件里仍然没有。", "Still none in the 152 TikTok events of the retest."),
             B("成立。但含义变了：没有字段不等于退出用户的数据被发送，见第 2 行。", "Holds. But the meaning changes: no field does not mean opted-out users' data is sent; see row 2."), OK("成立", "Holds")],
            [B("SDK 自动采集点击元素的文字", "The SDK captures the text of clicked elements automatically"),
             B("点击退出控件时，TikTok 收到了按钮文字：Ulta 的“Reject Non-Functional”和“Confirm My Choices”，Sephora 的“Your Privacy Choices”，State Farm 的“Do Not Sell or Share My Personal Information”。", "When the opt-out controls were clicked, TikTok received the button text: \"Reject Non-Functional\" and \"Confirm My Choices\" on Ulta, \"Your Privacy Choices\" on Sephora and \"Do Not Sell or Share My Personal Information\" on State Farm."),
             B("自动点击采集的范围包括隐私控件。并入建议 R14。", "Automatic click capture covers privacy controls. Folded into recommendation R14."), WARN("新证据", "New evidence")],
            [B("Samsung 的规则 12 月 31 日到期", "Samsung's rule expires on 31 December"),
             B("12 月 23 日同意后像素仍正常加载，符合预期。", "On 23 December the pixel still loads after consent, as expected."),
             B("不变。1 月 2 日之后的复测还没有做。", "Unchanged. The retest after 2 January is still to do."), NA("待测", "Pending")],
        ],
    ),
    a=dict(
        cols=[B("站点", "Site"), B("落地页：带测试点击 id 的事件", "Landing page: events with the test click id"), B("下一页：带测试点击 id 的事件", "Next page: events with the test click id"), B("_ttp 和 ttclid cookie", "_ttp and ttclid cookies"), B("说明", "Notes")],
        rows=[
            ["Sephora", OK("4 / 4", "4 / 4"), OK("5 / 5", "5 / 5"), OK("写入并保持", "Written and kept"),
             B("第二页直接访问被站点拒绝（403），改为点击站内链接到达。品类页再次出现被映射成 Lead 的事件。", "Direct navigation to the second page was refused (403), so it was reached by an in-page link. The category page again shows the event mapped to Lead.")],
            ["Crocs", OK("3 / 3", "3 / 3"), OK("5 / 5", "5 / 5"), OK("写入并保持", "Written and kept"),
             B("商品页的 ViewContent 带点击 id。", "ViewContent on the product page carries the click id.")],
            ["Gymshark", WARN("同意前 0；点击 Accept 后 4 / 4", "0 before consent; 4 / 4 after Accept"), OK("2 / 2", "2 / 2"), WARN("同意后才写入", "Written only after consent"),
             B("同意后，落地网址里的点击 id 仍被读到。商品页 TikTok 只有 Pageview，Meta 有 ViewContent。", "After consent the click id in the landing address is still picked up. On the product page TikTok gets Pageview only while Meta gets ViewContent.")],
            ["Fashion Nova", WARN("0（约 50 秒内没有事件）", "0 (no event within about 50 s)"), OK("4 / 4", "4 / 4"), OK("落地页即写入", "Written on landing"),
             B("落地页上 SDK 已加载并写入 cookie，但 TikTok 和 Meta 都没有发事件；下一页恢复。与此前见到的首屏偶发不发送一致。", "On landing the SDK loaded and wrote the cookies, yet neither TikTok nor Meta sent an event; the next page recovered. Consistent with the occasional silent first load seen before.")],
            ["Samsung US", WARN("同意前 0；点击 Accept 后 4 / 4", "0 before consent; 4 / 4 after Accept"), OK("2 / 2", "2 / 2"), WARN("同意后才写入", "Written only after consent"),
             B("商品页 TikTok 只有 Pageview。", "On the product page TikTok gets Pageview only.")],
            ["Nike", OK("3 / 3", "3 / 3"), OK("2 / 2", "2 / 2"), OK("写入并保持", "Written and kept"), B("商品页的 ViewContent 带点击 id。", "ViewContent on the product page carries the click id.")],
            ["State Farm", OK("5 / 5", "5 / 5"), OK("3 / 3", "3 / 3"), OK("写入并保持", "Written and kept"), B("两个页面都只有页面浏览类事件。", "Page-view events only on both pages.")],
            ["Ulta Beauty", OK("4 / 4", "4 / 4"), OK("2 / 2", "2 / 2"), OK("写入并保持", "Written and kept"), B("两个页面都只有页面浏览类事件。", "Page-view events only on both pages.")],
        ],
        notes=[
            B("合计：落地页 27 / 27，下一页 25 / 25。两步之间 _ttp 的值在 8 个站点上都相同。没有带测试点击 id 的其他步骤里，带回调参数的事件是 0 个，说明读到的确实是这次测试的点击 id。",
              "Totals: 27 of 27 on landing and 25 of 25 on the next page. The _ttp value is the same across the two steps on all eight sites. On steps without the test click id, no event carries a callback, so what was read is this test's click id."),
            B("含义：在移动端浏览器标识下，点击归因所需的参数没有在跳转中丢失。Gymshark 和 Samsung 的损失在同意之前，不在跳转。",
              "Meaning: under a mobile user agent the parameters click attribution needs are not lost across the step. On Gymshark and Samsung the loss sits before consent, not in the step."),
        ],
    ),
    b=dict(
        cols=[B("站点", "Site"), B("对照：不开 GPC、不点按钮", "Control: GPC off, no click"), B("开启 GPC", "GPC on"), B("点击拒绝或在页面上退出", "Reject click or on-page opt-out"), B("解读", "Reading")],
        rows=[
            ["Sephora", B("TikTok 4 个事件；Meta、Google、Snap、Pinterest、Reddit、Microsoft 都加载", "4 TikTok events; Meta, Google, Snap, Pinterest, Reddit and Microsoft all load"),
             OK("首页没有任何广告厂商的请求。站点写入 3 个 GPC 相关 cookie。第二页被站点拒绝访问（403）。", "No request to any ad vendor on the homepage. The site writes three GPC-related cookies. The second page was refused (403)."),
             NA("未测：需要提交“请勿出售或共享”表单", "Not tested: a Do Not Sell or Share form must be submitted"),
             B("GPC 生效。TikTok 和 Meta 同样收不到。", "GPC is honoured. TikTok and Meta are cut alike.")],
            ["Crocs", B("TikTok 5 个事件；Meta、Google、Amazon、Snap、Pinterest、Reddit、Microsoft、TTD 都加载", "5 TikTok events; Meta, Google, Amazon, Snap, Pinterest, Reddit, Microsoft and TTD all load"),
             OK("两个页面都没有任何广告厂商的请求。", "No request to any ad vendor on either page."),
             NA("未测：横幅上的拒绝没有点成", "Not tested: the banner's reject could not be clicked"),
             B("GPC 生效。TikTok 和 Meta 同样收不到。", "GPC is honoured. TikTok and Meta are cut alike.")],
            ["State Farm", B("TikTok 5 个事件；Meta、Google、Amazon、Snap、TTD、Pinterest、Reddit 都加载", "5 TikTok events; Meta, Google, Amazon, Snap, TTD, Pinterest and Reddit all load"),
             OK("两个页面都没有任何广告厂商的请求，标签管理器也没有加载。站点写入 4 个隐私类别 cookie。", "No request to any ad vendor on either page, and the tag manager does not load. The site writes four privacy-category cookies."),
             NA("未测：需要在加州隐私权利申请页提交表单", "Not tested: a form on the California privacy-rights page must be submitted"),
             B("GPC 生效。TikTok 和 Meta 同样收不到。", "GPC is honoured. TikTok and Meta are cut alike.")],
            ["Ulta Beauty", B("TikTok 4 个事件；Meta、Google、TTD、Snap、Pinterest、Reddit、Criteo、Microsoft 都加载", "4 TikTok events; Meta, Google, TTD, Snap, Pinterest, Reddit, Criteo and Microsoft all load"),
             OK("两个页面都没有 TikTok、Meta、Snap、Pinterest、TTD、Criteo 的请求。只剩一个 Google Ads 再营销标签（4 到 6 个请求，对照为 81 个）。", "No request to TikTok, Meta, Snap, Pinterest, TTD or Criteo on either page. One Google Ads remarketing tag remains (4 to 6 requests against 81 in the control)."),
             BAD("在“Your Privacy Choices”里选择“Reject Non-Functional”并确认。同意管理平台记录了 2 份回执，各含 2 项退出。87 秒后打开下一页：TikTok（Pageview、Metadata）、Meta（PageView，不带 LDU）、Snap、Pinterest、TTD、Criteo、Google 仍照常加载。", "Chose Reject Non-Functional under Your Privacy Choices and confirmed. The consent platform recorded two receipts with two opt-outs each. The next page, opened 87 s later, still loaded TikTok (Pageview, Metadata), Meta (PageView, no LDU), Snap, Pinterest, TTD, Criteo and Google as usual."),
             B("浏览器信号生效，页面上的退出选择没有生效。单次测试，需要重复并请客户团队核实。", "The browser signal works; the on-page opt-out did not. A single test, to be repeated and checked with the account team.")],
            ["Gymshark", B("TikTok 0（同意前本来就不加载）；Meta 脚本已加载，未发事件", "TikTok 0 (not loaded before consent anyway); Meta's script loads, no event sent"),
             WARN("TikTok 两个页面都是 0。横幅未作答时，商品页 Meta 发了 ViewContent，不带 LDU。", "TikTok zero on both pages. With the banner unanswered, Meta sent ViewContent on the product page, without LDU."),
             OK("点击“只接受必要 cookie”后：当页和下一页 TikTok 0 个请求，Meta 0 个事件。", "After Accept only essential cookies: zero TikTok requests and zero Meta events on that page and the next."),
             B("拒绝生效。Meta 在同意前发事件是这个站点原有的行为，不是 GPC 造成的。", "Reject works. Meta firing before consent is this site's existing behaviour, not an effect of GPC.")],
            ["Samsung US", B("TikTok 0，Meta 0（同意前都不加载）", "TikTok 0, Meta 0 (neither loads before consent)"),
             OK("TikTok 0，Meta 0。站点写入“已识别 GPC”的 cookie。", "TikTok 0, Meta 0. The site writes a GPC-honoured cookie."),
             OK("选择只保留必要 cookie 后：当页和下一页 TikTok 0 个请求，Meta 0 个事件。", "After choosing required cookies only: zero TikTok requests and zero Meta events on that page and the next."),
             B("拒绝和 GPC 都生效。", "Reject and GPC both work.")],
        ],
        notes=[
            B("12 次开启 GPC 的加载中 11 次页面正常打开，TikTok 的请求都是 0。Meta 只有 Gymshark 商品页上的 1 个事件。",
              "Of 12 loads with GPC on, 11 opened normally, and TikTok requests are zero in all of them. Meta has a single event, on Gymshark's product page."),
            B("对 TikTok 的含义：开启退出信号的访客在这些站点上对 TikTok 完全不可见，对 Meta 也一样。这部分访客目前约占美国用户的 6%，加州约 9%；2027 年起浏览器必须提供这个设置，比例会上升。损失是两家共同的，不是 TikTok 的劣势。",
              "What it means for TikTok: visitors with an opt-out signal are completely invisible to TikTok on these sites, and equally to Meta. They are about 6% of US users today and about 9% in California; from 2027 browsers must offer the setting, so the share will rise. The loss is shared, not a TikTok disadvantage."),
            B("Meta 的 LDU 标记：复测中 Sephora 6 个事件全部带，Samsung 40 个全部带，State Farm 20 个中 10 个带，其余站点为 0。标记里的国家和州都填 0，也就是对所有访客统一设置，由 Meta 按位置判断。它不是“退出用户走的通道”。",
              "Meta's LDU flag: in the retest all 6 events on Sephora carry it, all 40 on Samsung, 10 of 20 on State Farm, and none elsewhere. Country and state in the flag are both 0, meaning it is set for every visitor and Meta decides by location. It is not a path that opted-out users' events travel."),
            B("Ulta 的结果需要谨慎对待。它是一次测试；“Reject Non-Functional”是否等同于退出出售和共享，取决于站点的定义；选择也可能要过一段时间才生效。这里只记录观察到的事实，不做法律判断。",
              "The Ulta result needs care. It is one test; whether Reject Non-Functional equals an opt-out of sale and sharing depends on the site's own definitions; and the choice may take time to apply. Only the observation is recorded here, with no legal judgement."),
            B("没有在服务端通道里看到带 TikTok 字段的数据：Gymshark 和 Samsung 拒绝之后，发往客户数据平台的请求里没有 TikTok 相关内容。浏览器看不到平台之后的转发。",
              "Nothing with TikTok fields was seen on the server path: after reject on Gymshark and Samsung, requests to the customer data platforms contain nothing TikTok-related. What those platforms forward is not visible from the browser."),
        ],
    ),
    c=dict(
        cols=[B("站点", "Site"), B("第二个页面", "Second page"), B("TikTok 收到的站点事件", "Site events TikTok received"), B("Meta 收到的事件", "Events Meta received"), B("重复次数", "Repeats"), B("解读", "Reading")],
        rows=[
            ["Samsung US", B("商品页", "Product page"), "Pageview", "PageView, ViewContent, Lead", B("3 次一致，另有移动端 1 次", "3 identical, plus 1 mobile"), BAD("TikTok 少于 Meta", "TikTok gets less than Meta")],
            ["Gymshark", B("商品页", "Product page"), "Pageview", "PageView, ViewContent", B("移动端 1 次", "1 mobile load"), BAD("TikTok 少于 Meta；与此前测到的同意时序丢失表现一致", "TikTok gets less than Meta; consistent with the consent-timing loss measured earlier")],
            ["Sephora", B("品类页", "Category page"), "Pageview, Lead", "PageView, ViewCategory, SubscribedButtonClick", B("移动端 1 次", "1 mobile load"), WARN("品类浏览被映射成 Lead", "Category view mapped to Lead")],
            ["Nike", B("商品页", "Product page"), "Pageview, ViewContent", "PageView, ViewContent", B("3 次一致", "3 identical"), OK("持平", "Level")],
            ["Crocs", B("商品页", "Product page"), "Pageview, ViewContent, Download", "PageView, ViewContent, Quality Site Visit", B("移动端 1 次", "1 mobile load"), OK("持平", "Level")],
            ["Fashion Nova", B("商品页", "Product page"), "Pageview, ViewContent", "PageView, ViewContent", B("移动端 1 次", "1 mobile load"), OK("持平", "Level")],
            ["State Farm", B("车险页（没有开始报价）", "Auto-insurance page (no quote started)"), "Pageview", "PageView", B("3 次一致", "3 identical"), OK("持平：两家都只有页面浏览", "Level: page views only for both")],
            ["Ulta Beauty", B("品类页（商品页未测）", "Category page (product page not tested)"), "Pageview", "PageView", B("3 次一致", "3 identical"), OK("持平：两家都只有页面浏览", "Level: page views only for both")],
        ],
        notes=[
            B("表中不含 SDK 自动发送的事件（落地页浏览、互动会话、页面结构化数据、点击）。Nike、State Farm、Ulta、Samsung 各做了 3 次全新会话，首页和第二页的事件列表 3 次完全相同。",
              "The table excludes events the SDK sends by itself (LandingPageView, EngagedSession, Metadata, Click). Nike, State Farm, Ulta and Samsung each ran three fresh sessions, and the event lists on the homepage and the second page are identical all three times."),
            B("TikTok 特有的事件缺口在 Samsung 和 Gymshark 的商品页。State Farm 和 Ulta 在测到的页面上与 Meta 持平，它们是否有更深的差距要看报价流程和商品页。",
              "The TikTok-specific event gap is on Samsung's and Gymshark's product pages. On the pages tested State Farm and Ulta are level with Meta; whether a deeper gap exists depends on the quote flow and product pages."),
            B("用户标识：复测的 152 个 TikTok 事件里，只有 Fashion Nova 的 4 个事件带了 external_id，其余站点都没有任何标识。与此前一致。",
              "Identifiers: of the 152 TikTok events in the retest, only Fashion Nova's four carry an external_id; no other site sends any identifier. Same as before."),
        ],
    ),
    timing=[
        B("口径：没有开启 GPC、两家都发了事件的 38 次整页加载，从抓包开始到各自第一个事件的秒数。",
          "Definition: 38 full page loads without GPC in which both vendors sent events, in seconds from the start of the capture to each vendor's first event."),
        B("TikTok 首个事件的中位时间 41.8 秒，Meta 39.9 秒。两家都很晚，原因是机房网络和代理，不代表真实用户。",
          "Median time to the first TikTok event is 41.8 seconds, to the first Meta event 39.9 seconds. Both are late because of the datacenter network and proxy, and neither is representative of real users."),
        B("TikTok 比 Meta 晚 3 秒以上的有 13 次，分布在 Crocs、Nike、Ulta、State Farm、Gymshark，最多 15.3 秒（Crocs 商品页）；Nike 的商品页晚 3.5 到 5 秒。Meta 比 TikTok 晚 3 秒以上的是 0 次。",
          "TikTok is 3 seconds or more behind Meta in 13 loads, on Crocs, Nike, Ulta, State Farm and Gymshark, by 15.3 seconds at most (a Crocs product page); on Nike's product pages the lag is 3.5 to 5 seconds. Meta is never 3 seconds or more behind TikTok."),
        B("含义：上一版列出的加载时间不能当作 TikTok 的问题。值得在真实网络下复核的，是 TikTok 相对 Meta 的这段额外滞后，它会让短停留访问的事件少于 Meta。",
          "Meaning: the load times listed in the previous version cannot be read as a TikTok problem. What is worth rechecking on a real network is TikTok's extra lag behind Meta, which would lose events from short visits that Meta still gets."),
    ],
)

NEXT_TESTS = dict(
    intro=B("上一版列出的三项美国 IP 测试已在 2026-12-23 运行。下表是完成情况和还没有做的部分。",
            "The three US-IP tests listed in the previous version ran on 2026-12-23. The table shows what is done and what remains."),
    cols=[B("测试", "Test"), B("状态", "Status"), B("结果，或还要做什么", "Result, or what remains"), B("涉及的结论", "Conclusions involved")],
    rows=[
        [B("移动端浏览器标识加广告点击参数", "Mobile user agent with ad-click parameters"), OK("已完成，8 个站点", "Done, 8 sites"),
         B("落地页 27 / 27、下一页 25 / 25 的事件带测试点击 id；cookie 8 / 8 写入并保持。", "27 of 27 landing events and 25 of 25 next-page events carry the test click id; cookies written and kept on 8 of 8."), "R2, R9, R11"],
        [B("开启 GPC", "GPC on"), OK("已完成，6 个站点", "Done, 6 sites"),
         B("TikTok 请求为 0。Sephora 的第二页被站点拒绝访问。", "Zero TikTok requests. Sephora's second page was refused by the site."), B("发现 7、R10", "Finding 7, R10")],
        [B("点击拒绝或在页面上退出", "Reject click or on-page opt-out"), WARN("完成 3 / 6", "3 of 6 done"),
         B("Gymshark、Samsung、Ulta 已测。Sephora 和 State Farm 需要提交表单，Crocs 横幅上的拒绝没有点成，都还要做。", "Gymshark, Samsung and Ulta tested. Sephora and State Farm need a form submitted and Crocs's banner reject could not be clicked; all three remain."), B("发现 7、R10", "Finding 7, R10")],
        [B("样本少的站点重复抓包", "Repeat captures for thin sites"), OK("已完成，4 个站点各 3 次", "Done, 3 runs on each of 4 sites"),
         B("事件列表 3 次一致。", "Event lists identical across the three runs."), B("发现 5、同页对照表", "Finding 5, same-page table")],
        [B("Ulta 的页面退出重复一次，并补商品页", "Repeat the Ulta opt-out, and add a product page"), NA("未做", "Not done"),
         B("退出后仍加载标签的结果只有一次。重复时在退出后等待更久，并刷新当前页。", "The tags-after-opt-out result is a single run. On the repeat, wait longer after opting out and reload the current page."), "R10"],
        [B("Samsung 1 月复测", "Samsung retest in January"), NA("未做，1 月 2 日之后", "Not done; after 2 January"),
         B("规则 12 月 31 日到期。脚本和步骤名已备好。", "The rule expires on 31 December. The script and step names are ready."), "R8"],
        [B("真实的 Safari 和应用内浏览器", "Real Safari and in-app browsers"), NA("未做", "Not done"),
         B("需要真机。当前的移动端结果不包含 Safari 的 cookie 限制。", "Needs a real device. The current mobile result does not include Safari's cookie limits."), "R9"],
        [B("Shopify 结账页、购买事件、State Farm 报价流程", "Shopify checkout, purchase events, State Farm quote flow"), NA("未做", "Not done"),
         B("需要人工操作或下单，本研究没有做。", "Need manual steps or an order, which this study did not make."), "R3, R12"],
    ],
)

FINDING7 = dict(
    t=B("退出信号生效后，TikTok 和 Meta 同样收不到事件", "Once an opt-out signal is honoured, TikTok and Meta are cut off alike"),
    d=B("美国 IP 复测在 6 个站点上开启了全球隐私控制（GPC）：12 次加载中 11 次页面正常打开，TikTok 的请求都是 0。Sephora、Crocs、State Farm、Ulta 平时不点同意就加载像素，开启 GPC 后 TikTok、Meta、Snap、Pinterest 等广告标签都不再加载（Ulta 只剩一个 Google Ads 再营销标签）。Gymshark 和 Samsung 点击拒绝后，TikTok 和 Meta 也都是 0。所以退出的访客对两家同样不可见。Meta 在 Sephora、Samsung、State Farm 收到的有限数据使用（LDU）标记是对所有访客设置的，不是退出用户走的通道；8 个站点的 TikTok 载荷仍然没有任何隐私字段。两个例外：Ulta 在页面的隐私选项里退出并确认后，下一页仍加载了 TikTok、Meta 等标签（单次测试）；Gymshark 在横幅未作答时给 Meta 发了 ViewContent，TikTok 为 0。另外，TikTok 的自动点击采集把 Ulta、Sephora、State Farm 上退出按钮的文字上报给了 TikTok。加州监管机构在 2026 年 11 月明确，退出请求也必须阻止服务端传输；2027 年起浏览器必须提供退出信号的设置。",
        "The US-IP retest switched on Global Privacy Control (GPC) on six sites: 11 of 12 loads opened normally and TikTok requests are zero in all of them. Sephora, Crocs, State Farm and Ulta normally load the pixel without a consent click; with GPC on, TikTok, Meta, Snap, Pinterest and other ad tags no longer load (on Ulta one Google Ads remarketing tag remains). After a reject click on Gymshark and Samsung, TikTok and Meta are both at zero. Opted-out visitors are therefore equally invisible to both. The Limited Data Use (LDU) flag Meta receives on Sephora, Samsung and State Farm is set for every visitor and is not a path for opted-out users; TikTok payloads on the eight sites still carry no privacy field. Two exceptions: on Ulta, after opting out and confirming in the on-page privacy choices, the next page still loaded TikTok, Meta and other tags (single test); on Gymshark, with the banner unanswered, Meta received ViewContent while TikTok received nothing. In addition, TikTok's automatic click capture reported the text of the opt-out buttons on Ulta, Sephora and State Farm. In November 2026 California's regulator made clear that an opt-out must also stop server-side transfers, and from 2027 browsers must offer an opt-out signal setting."),
    ev=["N", "F", "T"])

INDEX_TEXT = {
    "E19": (B("复测：移动端浏览器标识下带测试点击 id 的事件", "Retest: events with the test click id under a mobile user agent"),
            B("回调参数以测试点击 id 开头的 TikTok 事件；第二步之后的 _ttp 和 ttclid cookie；每个移动端步骤的浏览器标识和视口宽度", "TikTok events whose callback starts with the test click id; the _ttp and ttclid cookies after the second step; user agent and viewport width on every mobile step")),
    "E20": (B("复测：开启 GPC 后的 TikTok 请求和 Meta 事件", "Retest: TikTok requests and Meta events with GPC on"),
            B("带 GPC 请求头、页面内可读到信号的抓包中，发往 TikTok 主机的请求数和 Meta 的事件", "Requests to TikTok hosts and Meta events in captures that send the GPC header and expose the signal in the page")),
    "E21": (B("复测：对照组的 TikTok 事件数", "Retest: TikTok events in the control"),
            B("同一落地页，不开 GPC、不点任何按钮时的 TikTok 事件数", "TikTok events on the same landing page with GPC off and no button clicked")),
    "E22": (B("复测：点击拒绝之后", "Retest: after the reject click"),
            B("拒绝之后和下一页的抓包；Ulta 退出过程中同意管理平台提交的回执；下一页的事件", "Captures after the reject click and on the next page; consent receipts posted during the Ulta opt-out; events on the next page")),
    "E23": (B("复测：3 次全新会话的事件列表，以及第二页上 TikTok 与 Meta 的对照", "Retest: event lists over three fresh sessions, and TikTok against Meta on the second page"),
            B("3 次会话中出现的不同事件列表的个数；第二页上站点配置的 TikTok 事件和 Meta 事件", "Number of distinct event lists over three sessions; site-configured TikTok events and Meta events on the second page")),
    "E24": (B("复测：TikTok 和 Meta 首个事件的时间", "Retest: time to the first TikTok and Meta events"),
            B("没有开启 GPC 的整页加载中，从第一个请求到各自首个事件的秒数", "Seconds from the first request to each vendor's first event, full page loads without GPC")),
    "E25": (B("复测：自动点击事件上报的退出按钮文字", "Retest: opt-out button text reported by automatic Click events"),
            B("点击退出控件时发给 TikTok 的自动点击事件里的元素文字", "Element text in the automatic Click events sent to TikTok while the opt-out controls were clicked")),
    "E26": (B("复测：TikTok 载荷带隐私字段的站点数", "Retest: sites whose TikTok payloads carry a privacy field"),
            B("在复测的 TikTok 载荷的所有键名里查找同意、LDU、GPC、退出等字样", "Search of every key name in the retest's TikTok payloads for consent, LDU, GPC, opt-out and similar")),
}
INDEX_VALUE = {
    "E19": B("落地页 27/27，下一页 25/25，cookie 8/8，移动端设置 18/18", "Landing 27/27, next page 25/25, cookies 8/8, mobile mode 18/18"),
    "E20": B("GPC 设置有效 12/12（Sephora 第二页被拒绝访问）；TikTok 请求 0；Meta 仅 Gymshark 的 ViewContent，不带 LDU", "GPC mode valid 12/12 (Sephora's second page refused); 0 TikTok requests; Meta only ViewContent on Gymshark, without LDU"),
    "E21": B("Sephora 4，Crocs 5，State Farm 5，Ulta 4，Gymshark 0，Samsung 0", "Sephora 4, Crocs 5, State Farm 5, Ulta 4, Gymshark 0, Samsung 0"),
    "E22": B("Gymshark、Samsung：TikTok 请求 0，Meta 事件 0。Ulta：2 份回执各含 2 项退出，之后 TikTok 仍发 Pageview 和 Metadata，Meta 发 PageView（不带 LDU）", "Gymshark, Samsung: 0 TikTok requests, 0 Meta events. Ulta: two receipts with two opt-outs each, then TikTok still sends Pageview and Metadata and Meta sends PageView (no LDU)"),
    "E23": B("4 个站点 3 次都一致。第二页：Nike 两家都有 ViewContent；State Farm、Ulta 两家都只有页面浏览；Samsung TikTok 只有 Pageview，Meta 有 Lead 和 ViewContent", "Identical three times on all four sites. Second page: ViewContent for both on Nike; page views only for both on State Farm and Ulta; on Samsung Pageview only for TikTok, Lead and ViewContent for Meta"),
    "E24": B("38 次加载；TikTok 中位 41.8 秒，Meta 39.9 秒；TikTok 晚 3 秒以上 13 次，Meta 0 次", "38 loads; TikTok median 41.8 s, Meta 39.9 s; TikTok 3 s or more later in 13, Meta in 0"),
    "E25": B("Ulta：Reject Non-Functional、Confirm My Choices；Sephora：Your Privacy Choices；State Farm：Do Not Sell or Share My Personal Information", "Ulta: Reject Non-Functional, Confirm My Choices; Sephora: Your Privacy Choices; State Farm: Do Not Sell or Share My Personal Information"),
    "E26": B("8 个站点中 0 个；152 个事件", "0 of 8 sites; 152 events"),
}
INDEX_INTRO = B("报告里可以从原始数据重算的 26 组数字，都用一个脚本重新算了一遍，并与报告里的写法逐项比对。26 组全部复现，其中 E19 到 E26 来自美国 IP 复测。此前的核对发现并更正过两处：Gymshark 的载荷数，以及 Sephora 空值哈希的出处。",
                "Twenty-six sets of numbers in this report that can be recomputed from the raw data were recomputed by one script and compared with what the report states. All twenty-six reproduce; E19 to E26 come from the US-IP retest. The earlier check found and corrected two items: Gymshark's payload count and the source of Sephora's empty-value hash.")

LIMIT_GEO = B("美国出口只有一个加州机房 IP。同意行为只代表加州；该 IP 下 TikTok 和 Meta 的首个事件常在 40 秒左右才发出，不代表真实用户；DoorDash、Lego、Temu、Shein、Wayfair 等被拦截。",
              "The only US exit is one California datacenter IP. Consent behaviour reflects California only; on this IP the first TikTok and Meta events often fire about 40 seconds in, which does not represent real users; DoorDash, Lego, Temu, Shein, Wayfair and others were blocked.")
LIMIT_MOBILE = B("移动端只用桌面 Chrome 加 iPhone 浏览器标识和窄视口测过落地和一步跳转。真实的 Safari（包括它对 cookie 的限制）和应用内浏览器没有测。",
                 "Mobile was tested only as desktop Chrome with an iPhone user agent and a narrow viewport, for a landing and one step. Real Safari, with its cookie limits, and in-app browsers were not tested.")
LIMIT_OPTOUT = B("退出行为的每个条件只测了一次、两个页面。点击拒绝只在 Gymshark、Samsung、Ulta 上完成；Sephora 和 State Farm 的退出需要提交表单，Crocs 横幅上的拒绝没有点成，这三个站点没有证据。Ulta 退出后仍加载标签是单次观察。",
                 "Each opt-out condition was tested once, on two pages. The reject click was completed only on Gymshark, Samsung and Ulta; Sephora and State Farm need a form submitted and Crocs's banner reject could not be clicked, so there is no evidence for those three. Tags still loading after the Ulta opt-out is a single observation.")
LIMIT_US = B("美国 IP 复测（2026-12-23）覆盖 8 个站点、76 次抓包，仍是同一个加州机房 IP，只看浏览器端。Samsung 1 月的复测、三个站点的页面退出流程还没有做。Shopify 结账页的网页像素、应用内浏览器、购买事件仍然没有测。",
             "The US-IP retest of 2026-12-23 covers eight sites and 76 captures, still through the same California datacenter IP and browser-side only. Samsung's January retest and the on-page opt-out on three sites are still to do. The web pixels on Shopify checkout, in-app browsers and purchase events remain untested.")

METHOD_STEP = B("美国 IP 复测（2026-12-23）：8 个有像素的站点，76 次抓包。用 iPhone 浏览器标识带测试点击 id 落地并跳转一步；在 6 个站点上分别开启 GPC 和点击拒绝，并与不做任何操作的对照比较；对 4 个样本少的站点各做 3 次全新会话。每一步都核对了浏览器设置是否生效。",
                "US-IP retest (2026-12-23): eight sites with the pixel, 76 captures. Land with an iPhone user agent and a test click id, then take one step; switch on GPC and, separately, click reject on six sites, compared against a control with no action; three fresh sessions on each of four thinly sampled sites. Every step was checked to confirm the browser settings applied.")
METHOD_ENV = B("复测：同一个机房 IP。移动端测试是桌面 Chrome 加 iPhone 浏览器标识和 390 宽视口。GPC 测试同时发送 GPC 请求头并在页面内暴露该信号。",
               "Retest: the same datacenter IP. Mobile tests are desktop Chrome with an iPhone user agent and a 390-pixel viewport. GPC tests send the GPC request header and expose the signal inside the page.")


def _append(pair, add):
    return [pair[0] + add[0], pair[1] + add[1]]


def _sub(pair, old, new):
    assert old[0] in pair[0] and old[1] in pair[1], (old, pair)
    return [pair[0].replace(old[0], new[0]), pair[1].replace(old[1], new[1])]


def _find(seq, start, key=lambda x: x):
    hits = [n for n, x in enumerate(seq) if key(x)[0].startswith(start)]
    assert len(hits) == 1, (start, hits)
    return hits[0]


def prepare(C5):
    """Extend the claim index before content5.revise() builds it."""
    C5.INDEX_TEXT.update(INDEX_TEXT)
    C5.INDEX_VALUE.update(INDEX_VALUE)
    C5.INDEX_SRC["toolkit/out-r3/<site>/*.har"] = B("美国 IP 复测抓包", "US-IP retest captures")
    C5.INDEX["intro"] = INDEX_INTRO


def revise(C, C2, C4):
    D = C4.DEEP
    D["corrections_prev"] = D["corrections"] + D["corrections_prev"]
    D["corrections"] = CORRECTIONS
    D.update(retest=RETEST, nexttests=NEXT_TESTS, corr_note=CORR_NOTE, corr_sub=CORR_SUB, retest_note=RETEST_NOTE)

    # Findings
    assert C.FINDINGS[6]["t"][0].startswith("隐私信号给了 Meta")
    C.FINDINGS[6] = FINDING7
    f4, f5 = C.FINDINGS[3], C.FINDINGS[4]
    assert f4["t"][0].startswith("事件在同意时序") and f5["t"][0].startswith("同一页面上")
    f4["d"] = _append(f4["d"], B(" 复测中 Gymshark 又出现一次：移动端浏览器标识下整页加载商品页，TikTok 只有 Pageview，Meta 有 ViewContent。",
                                 " The retest shows it once more on Gymshark: on a full load of a product page under a mobile user agent TikTok gets Pageview only while Meta gets ViewContent."))
    f5["d"] = _append(f5["d"], B(" 复测（Nike、State Farm、Ulta、Samsung 各 3 次全新会话，结果一致）：Samsung 商品页 TikTok 只有 Pageview，Meta 有 Lead 和 ViewContent；Nike 商品页两家持平；State Farm 车险页和 Ulta 品类页两家都只有页面浏览。",
                                 " Retest (three fresh sessions each on Nike, State Farm, Ulta and Samsung, identical every time): on Samsung's product page TikTok gets Pageview only while Meta gets Lead and ViewContent; Nike's product page is level; on State Farm's auto page and Ulta's category page both get page views only."))
    C.GOOD_PRACTICES[3] = _append(C.GOOD_PRACTICES[3], B(" 复测在移动端浏览器标识下结果相同（8 个站点，52 个事件全部带测试点击 id）。",
                                                        " The retest under a mobile user agent gives the same result (eight sites, all 52 events carry the test click id)."))
    assert "ttclid" in C.GOOD_PRACTICES[3][0]

    # Recommendations
    recs = {r["id"]: r for r in C.RECS}
    imp = C2.IMPACT["recs"]
    r10 = recs["R10"]
    r10["problem"] = B("广告主为 Meta 配置了有限数据使用（LDU），却没有为 TikTok 配置。复测显示，这些站点处理退出的方式是整体不加载广告标签，TikTok 和 Meta 都收不到；LDU 是对所有访客的统一设置。所以这一条是合规上的对齐，不是找回信号。2027 年起浏览器端的退出信号会更普遍，监管也已明确服务端传输在范围内。",
                       "Advertisers configure Limited Data Use (LDU) for Meta but not for TikTok. The retest shows that these sites handle an opt-out by not loading ad tags at all, so neither TikTok nor Meta receives anything; LDU is a blanket setting for every visitor. This recommendation is therefore about compliance parity, not about recovering signal. From 2027 browser opt-out signals become more common, and regulators have made clear that server-side transfers are in scope.")
    r10["evidence"] = _append(r10["evidence"], B(" 复测：开启 GPC 后 6 个站点的 TikTok 请求都是 0，Meta 只有 Gymshark 上的 1 个事件；Meta 的 LDU 在 Sephora 为 6/6、Samsung 40/40、State Farm 10/20，国家和州都填 0。Ulta 在页面上退出后，下一页仍加载 TikTok 和 Meta（单次测试）。",
                                                 " Retest: with GPC on, TikTok requests are zero on six sites and Meta has one event, on Gymshark; Meta's LDU is 6/6 on Sephora, 40/40 on Samsung and 10/20 on State Farm, with country and state both 0. After the on-page opt-out on Ulta the next page still loaded TikTok and Meta (single test)."))
    i = _find(r10["actions"], "客户：优先提醒 Sephora")
    r10["actions"][i] = B("客户：把 Ulta 的复测结果交给客户团队核实。在页面的隐私选项里退出后，下一页仍加载 TikTok 和其他广告标签（单次测试）。Sephora 在复测中识别了 GPC，不需要就此提醒。",
                          "Accounts: pass the Ulta retest result to the account team to verify. After the on-page opt-out, the next page still loaded TikTok and other ad tags (single test). Sephora honoured GPC in the retest, so no alert is needed there.")
    imp["R10"].update(
        mech=B("合规。让发给 TikTok 的事件带上与 Meta 相同的限制标记。它不会找回退出用户的事件：复测中，退出信号生效后站点对两家都不发送。",
               "Compliance. Gives events sent to TikTok the same restriction flag Meta gets. It does not recover events from opted-out users: in the retest, once an opt-out signal applies the sites send to neither platform."),
        exposure=B("8 个站点的 TikTok 载荷都没有隐私字段（复测 152 个事件）。Meta 在 Sephora、Samsung、State Farm 对所有访客带 LDU。",
                   "No TikTok payload on the eight sites carries a privacy field (152 events in the retest). Meta gets LDU for every visitor on Sephora, Samsung and State Farm."),
        est=B("没有直接的投放收益。开启退出信号的访客（目前约占美国用户的 6%，加州约 9%，2027 年后会上升）在测到的站点上对 TikTok 和 Meta 同样不可见，加 LDU 设置不会改变这一点。收益是降低广告主的法律风险，并让原本可能移除像素的广告主保留像素。",
              "No direct delivery gain. Visitors with an opt-out signal (about 6% of US users today, about 9% in California, rising after 2027) are equally invisible to TikTok and Meta on the sites tested, and an LDU setting does not change that. The benefit is lower legal exposure for advertisers and keeping the pixel installed where the alternative is removal."),
        validate=B("已完成：6 个站点开启 GPC 复测，TikTok 请求为 0。待做：Sephora、State Farm、Crocs 的页面退出流程；Ulta 的退出重复一次。",
                   "Done: GPC retest on six sites, zero TikTok requests. To do: the on-page opt-out on Sephora, State Farm and Crocs; one repeat of the Ulta opt-out."))
    r9 = recs["R9"]
    r9["problem"] = B("此前只测了桌面 Chrome 和一个加州出口。复测用 iPhone 浏览器标识重复了落地和跳转，点击 id 保持（52 个事件全部带）。真实的 Safari、应用内浏览器和住宅 IP 仍未测。这些站点 41% 到 89% 的访问来自移动端，TikTok 流量主要在应用内浏览器。",
                      "Earlier tests covered only desktop Chrome and one California exit. The retest repeated the landing and one step with an iPhone user agent, and the click id persists (all 52 events carry it). Real Safari, in-app browsers and residential IPs remain untested. Between 41% and 89% of visits to these sites are mobile, and TikTok traffic is mostly in-app browser.")
    r9["evidence"] = _append(r9["evidence"], B(" 美国 IP 复测（2026-12-23）。", " US-IP retest (2026-12-23)."))
    r9["ev"] = ["T", "N"]
    imp["R9"]["exposure"] = B("有像素站点的访问多数来自移动端。移动端浏览器标识下点击 id 保持；真机没有测。", "Most visits to sites with the pixel are mobile. The click id persists under a mobile user agent; real devices were not tested.")
    r14 = recs["R14"]
    r14["evidence"] = _append(r14["evidence"], B(" 复测：点击退出控件时，TikTok 的自动点击事件上报了按钮文字（Ulta 的 Reject Non-Functional 和 Confirm My Choices，Sephora 的 Your Privacy Choices，State Farm 的 Do Not Sell or Share My Personal Information）。Sephora 上 Meta 也发了一个自动按钮点击事件；Ulta 上只有 TikTok。",
                                                 " Retest: when the opt-out controls were clicked, TikTok's automatic Click events reported the button text (Reject Non-Functional and Confirm My Choices on Ulta, Your Privacy Choices on Sephora, Do Not Sell or Share My Personal Information on State Farm). On Sephora Meta also sent an automatic button-click event; on Ulta only TikTok did."))
    r14["actions"].append(B("SDK：自动点击采集排除同意横幅和隐私选项里的控件。", "SDK: exclude controls in consent banners and privacy-choice panels from automatic click capture."))
    r2 = recs["R2"]
    r2["evidence"] = _append(r2["evidence"], B(" 复测中又出现一次（移动端浏览器标识，整页加载商品页）。", " Seen once more in the retest (mobile user agent, full load of a product page)."))
    r5 = recs["R5"]
    r5["evidence"] = _append(r5["evidence"], B(" 复测：Samsung 的缺口 4 次加载一致；State Farm 和 Ulta 在测到的页面上与 Meta 持平。", " Retest: Samsung's gap is the same in four loads; State Farm and Ulta are level with Meta on the pages tested."))
    imp["R8"]["validate"] = _append(imp["R8"]["validate"], B(" 复测脚本已备好，1 月 2 日之后运行。", " The retest script is ready, to run after 2 January."))

    # Compliance table
    ps = {r["site"]: r for r in C2.LEGAL["posture"]}
    ps["sephora"]["note"] = _sub(ps["sephora"]["note"], B("本次没有在开启 GPC 的情况下测试。", "This study did not test with GPC switched on."),
                                 B("复测：开启 GPC 后首页没有任何广告厂商的请求，TikTok 和 Meta 都是 0。页面上的退出需要提交表单，没有测。", "Retest: with GPC on the homepage makes no request to any ad vendor; TikTok and Meta are both zero. The on-page opt-out needs a form and was not tested."))
    ps["crocs"]["note"] = B("复测确认：开启 GPC 后两个页面都没有任何广告厂商的请求。合规上成立，但 TikTok 和 Meta 对这部分用户一个事件也收不到。横幅上的拒绝没有测成。",
                            "Confirmed by the retest: with GPC on neither page makes a request to any ad vendor. That is compliant, but TikTok and Meta receive no event for these users. The banner's reject could not be tested.")
    ps["gymshark"]["optout"] = _append(ps["gymshark"]["optout"], B(" 复测：点击“只接受必要 cookie”后，TikTok 0 个请求，Meta 0 个事件。开启 GPC 而横幅未作答时，商品页 Meta 仍发 ViewContent（不带 LDU），TikTok 为 0。",
                                                                   " Retest: after Accept only essential cookies, zero TikTok requests and zero Meta events. With GPC on and the banner unanswered, Meta still sends ViewContent on the product page (no LDU) while TikTok sends nothing."))
    ps["samsung"]["optout"] = _append(ps["samsung"]["optout"], B(" 复测：只保留必要 cookie 后 TikTok 和 Meta 都是 0；开启 GPC 时站点写入“已识别 GPC”的 cookie，两家也是 0。",
                                                                 " Retest: after choosing required cookies only, TikTok and Meta are both zero; with GPC on the site writes a GPC-honoured cookie and both are zero as well."))
    ps["statefarm"]["optout"] = _append(ps["statefarm"]["optout"], B(" 复测：开启 GPC 后两个页面都没有广告厂商的请求，标签管理器也不加载。页面上的退出需要提交表单，没有测。",
                                                                     " Retest: with GPC on neither page makes a request to any ad vendor and the tag manager does not load. The on-page opt-out needs a form and was not tested."))
    ps["ulta"]["optout"] = _append(ps["ulta"]["optout"], B(" 复测：开启 GPC 后 TikTok、Meta、Snap、Pinterest、TTD 都不再加载。但在页面的隐私选项里选择“Reject Non-Functional”并确认后，下一页仍加载了这些标签（单次测试）。",
                                                           " Retest: with GPC on, TikTok, Meta, Snap, Pinterest and TTD no longer load. But after choosing Reject Non-Functional in the on-page privacy choices and confirming, the next page still loaded them (single test)."))
    for k in ("sephora", "crocs", "gymshark", "samsung", "statefarm", "ulta"):
        if "N" not in ps[k]["ev"]:
            ps[k]["ev"].append("N")
    i = _find(C2.LEGAL["common"], "本研究没有在开启 GPC 的浏览器中测试")
    C2.LEGAL["common"][i] = B("复测在 6 个站点上开启了 GPC，TikTok 的请求全部为 0。Sephora、Crocs、State Farm、Ulta 平时不点同意就加载像素，开启 GPC 后不再加载广告标签。所以这些站点对退出用户的处理是整体不发送，而不是带标记发送。页面上的退出流程只测成 3 个站点：Gymshark 和 Samsung 有效，Ulta 在单次测试中无效；Sephora、State Farm、Crocs 没有测。",
                              "The retest switched on GPC on six sites, and TikTok requests are zero on all of them. Sephora, Crocs, State Farm and Ulta normally load the pixel without a consent click; with GPC on they stop loading ad tags. These sites therefore handle opted-out users by not sending at all rather than by sending with a flag. The on-page opt-out was completed on three sites only: it works on Gymshark and Samsung and did not work on Ulta in a single test; Sephora, State Farm and Crocs were not tested.")

    # Limits, method
    C.LIMITS[_find(C.LIMITS, "美国出口只有一个加州机房 IP")] = LIMIT_GEO
    C.LIMITS[_find(C.LIMITS, "只测了桌面 Chrome")] = LIMIT_MOBILE
    C.LIMITS[_find(C.LIMITS, "没有在开启 GPC 的浏览器中测试")] = LIMIT_OPTOUT
    C.LIMITS[_find(C.LIMITS, "本轮没有做新的美国 IP 抓包")] = LIMIT_US
    i = _find(C.METHOD["steps"], "复核：用一个脚本")
    C.METHOD["steps"][i] = _sub(C.METHOD["steps"][i], B("18 组", "18 sets"), B("26 组", "26 sets"))
    C.METHOD["steps"].append(METHOD_STEP)
    C.METHOD["env"].append(METHOD_ENV)

    # SDK table, same-page notes, objective note
    sdk = D["sdk"]["rows"]
    assert sdk[2][0][0].startswith("自动采集点击") and sdk[5][0][0] == "隐私字段" and sdk[6][0][0] == "SDK 加载时间"
    sdk[2][1] = _append(sdk[2][1], B(" 复测中，Ulta、Sephora、State Farm 上退出按钮的文字也被上报。", " In the retest the text of the opt-out buttons on Ulta, Sephora and State Farm was reported as well."))
    sdk[2][2] = _append(sdk[2][2], B(" 隐私控件上的点击被上报给广告平台，需要在 SDK 侧排除。", " Clicks on privacy controls reaching an ad platform is something to exclude on the SDK side."))
    sdk[5][1] = _append(sdk[5][1], B(" 复测的 152 个事件同样没有。", " Nor in the 152 events of the retest."))
    sdk[5][2] = _append(sdk[5][2], B(" 复测显示，开启 GPC 后这些站点整体不加载 TikTok，所以没有字段不等于退出用户的数据被发送。", " The retest shows that with GPC on these sites do not load TikTok at all, so the missing field does not mean opted-out users' data is sent."))
    sdk[6][1] = _append(sdk[6][1], B(" 复测 38 次加载：TikTok 首个事件中位 41.8 秒，Meta 39.9 秒；TikTok 晚 3 秒以上 13 次，最多 15.3 秒。", " Retest, 38 loads: median first TikTok event at 41.8 s, Meta at 39.9 s; TikTok 3 s or more later in 13 loads, by 15.3 s at most."))
    sdk[6][2] = B("偏晚来自机房网络，Meta 同样晚，不是 TikTok 特有的问题。TikTok 相对 Meta 的额外滞后值得在真实网络下复核：它会让短停留访问的事件少于 Meta。",
                  "The lateness comes from the datacenter network and Meta is equally late, so it is not specific to TikTok. TikTok's extra lag behind Meta is worth rechecking on a real network: it would lose events from short visits that Meta still gets.")
    par = D["parity"]["notes"]
    i = _find(par, "隐私信号：8 个站点")
    par[i] = _append(par[i], B(" 复测补充：6 个站点开启 GPC 后，TikTok 收到 0 个事件，Meta 只有 Gymshark 上的 1 个；Meta 收到的 LDU 是对所有访客设置的。", " Added by the retest: with GPC on at six sites TikTok receives no events and Meta a single one, on Gymshark; the LDU Meta receives is set for every visitor."))
    on = D["objective"]["notes"]
    i = _find(on, "6 个见到像素的账户里")
    on[i] = _append(on[i], B(" 复测补充了同页对照：State Farm 的车险页和 Ulta 的品类页上 Meta 也只有 PageView，只有 Samsung 的商品页是 TikTok 少于 Meta。", " The retest adds the same-page comparison: on State Farm's auto page and Ulta's category page Meta also gets PageView only, and Samsung's product page is the one where TikTok gets less than Meta."))

    # Site cases
    cases = {c["key"]: c for c in C.CASES}
    it = lambda zh, en, ev=("N",): dict(t=B(zh, en), ev=list(ev))
    u = cases["ulta"]
    i = _find(u["issues"], "两个页面都只有 Pageview", key=lambda x: x["t"])
    u["issues"][i]["t"] = B("首页和品类页都只有 Pageview（复测 3 次一致）。同页 Meta 也只有 PageView。商品页没有测。", "Pageview only on the homepage and the category page (identical in three retest runs). Meta also gets PageView only on those pages. Product pages were not tested.")
    u["issues"].append(it("复测：在页面的隐私选项里选择“Reject Non-Functional”并确认后，下一页仍加载 TikTok、Meta、Snap、Pinterest、TTD（单次测试）。开启 GPC 时这些标签不加载。",
                          "Retest: after choosing Reject Non-Functional in the on-page privacy choices and confirming, the next page still loaded TikTok, Meta, Snap, Pinterest and TTD (single test). With GPC on these tags do not load."))
    u["issues"].append(it("复测：自动点击采集把退出按钮的文字上报给了 TikTok。", "Retest: automatic click capture reported the text of the opt-out buttons to TikTok."))
    u["x"]["actions"].append(B("请客户团队核实页面上的退出选择为什么没有阻止广告标签，并重复测试一次。", "Ask the account team to check why the on-page opt-out did not stop ad tags, and repeat the test once."))
    s = cases["samsung"]
    i = _find(s["issues"], "浏览器端商品页只有 Pageview", key=lambda x: x["t"])
    s["issues"][i]["t"] = _append(s["issues"][i]["t"], B(" 复测 4 次加载（含移动端浏览器标识）结果一致。", " The same in four retest loads, one of them under a mobile user agent."))
    s["good"].append(it("复测：选择只保留必要 cookie 或开启 GPC 后，TikTok 和 Meta 都不再发送。", "Retest: after choosing required cookies only, or with GPC on, neither TikTok nor Meta sends anything."))
    sf = cases["statefarm"]
    i = _find(sf["issues"], "首页和车险页只有 Pageview", key=lambda x: x["t"])
    sf["issues"][i]["t"] = _append(sf["issues"][i]["t"], B(" 复测 3 次一致；同页 Meta 也只有 PageView。", " Identical in three retest runs; Meta also gets PageView only on those pages."))
    sf["issues"].append(it("复测：点击页脚的“请勿出售或共享”链接时，自动点击采集把链接文字和目标地址上报给了 TikTok。", "Retest: when the Do Not Sell or Share link in the footer was clicked, automatic click capture reported its text and destination to TikTok."))
    sf["good"].append(it("复测：开启 GPC 后不加载任何广告标签，标签管理器也不加载。", "Retest: with GPC on no ad tag loads, and neither does the tag manager."))
    cases["nike"]["good"].append(it("复测 3 次：商品页上 TikTok 和 Meta 都有 ViewContent。", "Three retest runs: both TikTok and Meta get ViewContent on the product page."))
    g = cases["gymshark"]
    g["issues"].append(it("复测：移动端浏览器标识下整页加载商品页，TikTok 只有 Pageview，Meta 有 ViewContent。", "Retest: on a full load of a product page under a mobile user agent TikTok gets Pageview only while Meta gets ViewContent."))
    g["good"].append(it("复测：点击“只接受必要 cookie”后，TikTok 和 Meta 都不再发送。", "Retest: after Accept only essential cookies, neither TikTok nor Meta sends anything."))
    sp = cases["sephora"]
    i = _find(sp["x"]["actions"], "用开启 GPC 的浏览器测试")
    sp["x"]["actions"][i] = B("GPC 已复测：站点不再加载广告标签。仍建议参照对 Meta 的做法给 TikTok 加上 LDU，作用是合规对齐。", "GPC has been retested: the site stops loading ad tags. Adding LDU for TikTok as is done for Meta is still advised, for compliance parity.")
    sp["good"].append(it("复测：开启 GPC 后首页不加载任何广告标签。", "Retest: with GPC on the homepage loads no ad tag."))
    cases["crocs"]["good"].append(it("复测：开启 GPC 后两个页面都不加载广告标签。", "Retest: with GPC on neither page loads an ad tag."))
    fn = cases["fashionnova"]
    i = _find(fn["issues"], "一次首屏加载完全没有 TikTok", key=lambda x: x["t"])
    fn["issues"][i]["t"] = _append(fn["issues"][i]["t"], B(" 复测中移动端落地页约 50 秒内 TikTok 和 Meta 都没有发事件，下一页恢复。", " In the retest the mobile landing page sent no TikTok or Meta event within about 50 s, and the next page recovered."))

    C.BOTTOM_LINE = _sub(C.BOTTOM_LINE, B("隐私信号没有像对 Meta 那样传给 TikTok。", "and privacy signals that reach Meta but not TikTok."),
                         B("隐私标记只配给了 Meta 而没有配给 TikTok。美国 IP 复测显示，访客的退出信号生效后两家同样收不到事件，所以这一项是合规上的差距，不是信号上的差距。", "and privacy flags configured for Meta but not for TikTok. The US-IP retest shows that once a visitor's opt-out signal is honoured neither platform receives events, so this last item is a compliance gap, not a signal gap."))
