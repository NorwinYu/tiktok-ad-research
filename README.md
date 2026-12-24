# TikTok 广告主网站埋点研究

研究问题：美国广告主网站上装了哪些广告供应商的标签，TikTok 像素的覆盖和信号质量与 Meta、Google 相比如何，TikTok 应该优先改什么。
采集时间 2026-12-22 至 2026-12-23。内部研究，不对外。全部结论来自浏览器端抓包和公开资料，没有使用任何内部数据。

## 交付物

| 文件 | 用途 |
| --- | --- |
| `deliverables/TikTok广告主网站埋点研究_报告.pdf` | 完整报告，中英双语，105 页。第 2 页是带页码的目录和阅读指引。 |
| `deliverables/TikTok广告主网站埋点研究_仪表盘.html` | 交互式仪表盘，单个文件，浏览器直接打开，可切换中文、英文、双语。 |
| `deliverables/TikTok广告主网站埋点研究_汇报.pptx` | 汇报用演示文稿，15 页，中英双语，带讲稿备注。 |
| `deliverables/TikTok广告主网站埋点研究_说明视频.mp4` | 约 3 分钟的说明视频：问题、方法、对象、尝试、结果、结论与边界。中文旁白加字幕，同目录有 `.srt` 字幕文件。 |

三份文件的内容来自同一份内容源（`report/content/`），数字一致。视频的画面数字写在 `video/render.py` 里，来源相同。

## 目录结构

```
deliverables/        三份交付物
docs/                METHOD.md 方法；DATA.md 数据字典；SOURCES.md 来源；CHANGELOG.md 修订记录；notes/ 研究笔记
scripts/capture/     抓包：capture.sh、funnel_helpers.sh、condition_helpers.sh、注入脚本、RUNBOOK.md、runs/（各批次实际运行过的命令）
scripts/collect/     公开数据采集：urlscan.io、Semrush、Similarweb
scripts/analyze/     解析和复核：parse_har.py、summarize_us_*.py、gtmlib.py、verify_claims.py
data/raw/            原始数据：captures/（us-funnel、us-conditions、local-calls）、homepage-scans/、tag-containers/、traffic/
data/derived/        汇总数据：扫描矩阵、urlscan 汇总、美国 IP 批次的汇总、数字复核结果
report/              content/（报告内容，12 个文件）、assets/（页面模板）、build.py、make_pdf.py、deck/briefing.mjs
video/               说明视频的脚本：storyboard.py（分镜和旁白）、tts.py、render.py、make_video.sh
archive/             已被取代的旧文件，重建不需要
```

每个脚本的用途、输入和输出见 PDF 附录 B，或仪表盘“数据与来源”页。数据文件的命名规则见 `docs/DATA.md`。

## 重新生成交付物

环境：Python 3.13，Google Chrome，poppler（`pdfinfo`），Factory CLI（生成演示文稿）。

```sh
cd report
python3 build.py        # 仪表盘、报告排版页、docs/METHOD.md、docs/SOURCES.md
python3 make_pdf.py     # 调用 build.py，再打印 PDF 并填入目录页码
cd ..
droid document run report/deck/briefing.mjs   # 演示文稿，输出 FIT OK 表示文字都放得下
cd video && ./make_video.sh                     # 说明视频，需要 Python（Pillow、numpy）、ffmpeg 和 mcode-tools
```

`build.py` 在生成前会检查汇总数字（覆盖率 9/13/15/24、头部广告主分组等）和 26 项复核结果，任何一项不符就报错停止。

## 复核报告里的数字

```sh
python3 scripts/analyze/verify_claims.py --json data/derived/evidence_index.json
```

脚本从原始 HAR、调用层抓包和 urlscan 汇总重算 26 组关键数字（E01 到 E26），逐项与报告里的写法比对。当前结果：26/26 一致。对应表格在 PDF 附录 C。

## 重新抓包

- 美国 IP 条件测试：按 `scripts/capture/RUNBOOK.md` 操作。先运行 `scripts/capture/preflight.sh` 确认出口 IP。
- 每一步抓包的页面状态快照（`.state.json`）记录了浏览器标识、视口宽度和 GPC 状态，抓完后要核对。
- `scripts/capture/runs/` 是各批次当时实际运行的命令，作为存档保留。其中 `.mjs` 文件和 `scripts/collect/fetch_semrush.mjs` 通过本机的一个固定路径加载 Playwright，换机器需要先改这个路径；这些文件在整理后只做过语法检查，没有重新运行。

## 已知限制

完整列表见 `docs/METHOD.md` 第 10、11 节。最重要的几条：只能看到浏览器端，服务端回传的等级是推断；美国出口只有一个加州数据中心 IP；每个 GPC 和拒绝条件只跑了一次；移动端是桌面 Chrome 加 iPhone 浏览器标识，不是真实 Safari；影响区间和机会规模是情景算术。
