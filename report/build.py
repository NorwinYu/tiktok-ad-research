"""Build the dashboard and the print page of the report.

Inputs:  report/content/*.json (text content), data/derived/ (scan matrices, recheck result).
Outputs: deliverables/TikTok广告主网站埋点研究_仪表盘.html, report/build/report_print.html, report/build/data.json,
         docs/METHOD.md, docs/SOURCES.md.
The PDF is printed from report_print.html by make_pdf.py, which also fills in the page numbers of the contents page.
"""
import datetime, glob, json, os
from merge import merged_sites, coverage, VENDORS, ROOT

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_BUILD = os.path.join(HERE, "build")
OUT_DELIVER = os.path.join(ROOT, "deliverables")
SHORT = {"tiktok": "TikTok", "meta": "Meta", "google": "Google", "microsoft": "MS Ads", "pinterest": "Pinterest",
         "snapchat": "Snap", "reddit": "Reddit", "ttd": "TTD", "amazon_ads": "Amazon", "criteo": "Criteo", "x": "X",
         "linkedin": "LinkedIn"}
DEEP_SITES = ("sephora", "crocs", "gymshark", "fashionnova", "samsung")


def load_content():
    """Merge the topical content files into one object; keys named deep.<x> go under data['deep']."""
    data = {"deep": {}}
    for path in sorted(glob.glob(os.path.join(HERE, "content", "*.json"))):
        for k, v in json.load(open(path, encoding="utf-8")).items():
            target, key = (data["deep"], k[5:]) if k.startswith("deep.") else (data, k)
            assert key not in target, f"duplicate content key {k} in {path}"
            target[key] = v
    return data


def hypotheses():
    fm = json.load(open(f"{ROOT}/data/derived/us-agent/funnel_matrix.json"))
    # SEP-1/4/5/6 are confirmed by the local call-level captures, which the US-IP funnel matrix does not include.
    override = {("fashionnova", "FAN-4"): "partial", ("sephora", "SEP-1"): "confirmed", ("sephora", "SEP-4"): "confirmed",
                ("sephora", "SEP-5"): "confirmed", ("sephora", "SEP-6"): "confirmed"}
    rows = []
    for site in DEEP_SITES:
        cnt = dict(confirmed=0, partial=0, refuted=0, untested=0)
        for hid, h in fm[site]["hypotheses"].items():
            r = override.get((site, hid), h["result"])
            if r.startswith("confirmed"):
                cnt["confirmed"] += 1
            elif r.startswith("partial") or r == "not fully measured":
                cnt["partial"] += 1
            elif r.startswith("refuted"):
                cnt["refuted"] += 1
            else:
                cnt["untested"] += 1
        rows.append(dict(site=site, total=sum(cnt.values()), **cnt))
    return rows


def check_evidence(data):
    """The numbers index in the report must match the latest run of scripts/analyze/verify_claims.py."""
    ev = json.load(open(f"{ROOT}/data/derived/evidence_index.json"))
    assert len(ev) == 26 and all(e["ok"] for e in ev), [e["id"] for e in ev if not e["ok"]]
    assert [e["id"] for e in ev] == [r[0] for r in data["deep"]["index"]["rows"]]


def build_data():
    data = load_content()
    D = data["deep"]
    sites = merged_sites()
    n_server = sum(1 for r in data["server"]["rows"] if r["site"] in DEEP_SITES and r["level"] in ("strong", "likely"))
    assert n_server == 4, n_server
    assert set(data["impact"]["recs"]) == {r["id"] for r in data["recs"]}
    assert all(c["key"] in {s["key"] for s in sites} for c in data["cases"])
    check_evidence(data)
    cov = coverage(sites)
    full = [s for s in sites if s["scan"] == "full"]
    by = {r["key"]: r for r in cov}
    top = [s for s in sites if s["rank"]]
    topfull = [s for s in top if s["scan"] == "full"]
    top_tt = [s for s in topfull if s["tiktok"] == "present"]
    n_ads = lambda s: sum(1 for k, v in s["vendors"].items() if k != "tiktok" and v == 1)
    stack = {s["key"]: n_ads(s) for s in sites}
    assert (stack["libertymutual"], stack["att"], stack["verizon"]) == (5, 8, 10), stack
    assert (by["tiktok"]["n"], by["meta"]["n"], by["google"]["n"], len(full)) == (9, 13, 15, 24)
    assert (len(top), len(topfull), len(top_tt)) == (22, 17, 3)
    px = lambda s: "seen" if s["tiktok"] == "present" else "scan" if s["vendors"]["tiktok"] == 2 else "unk" if s["scan"] == "blocked" else "none"
    sb = {s["key"]: s for s in sites}
    og = {g["k"]: [px(sb[k]) for k in g["keys"]] for g in D["objective"]["groups"]}
    assert sorted(k for g in D["objective"]["groups"] for k in g["keys"]) == sorted(s["key"] for s in top)
    cnt = lambda k: (len(og[k]), og[k].count("seen") + og[k].count("scan"), og[k].count("none"), og[k].count("unk"))
    assert (cnt("W"), cnt("A"), cnt("Bd"), cnt("C")) == ((12, 6, 5, 1), (2, 0, 1, 1), (5, 0, 4, 1), (3, 0, 3, 0)), og
    assert og["W"].count("seen") == 3
    kpis = [
        dict(v=str(len(sites)), l=["扫描站点", "Sites scanned"], s=[f"{len(full)} 个完成整页加载", f"{len(full)} with a complete live load"]),
        dict(v=f"{by['tiktok']['n']} / {len(full)}", l=["有 TikTok 像素", "With TikTok pixel"],
             s=[f"Meta {by['meta']['n']}/{len(full)}，Google {by['google']['n']}/{len(full)}", f"Meta {by['meta']['n']}/{len(full)}, Google {by['google']['n']}/{len(full)}"], hot=True),
        dict(v=f"{cnt('W')[1]} / {cnt('W')[0]}", l=["可能投网页转化的头部广告主见到像素", "Web-conversion top spenders showing the pixel"],
             s=["我们抓到 3 个，第三方扫描另见 3 个；5 个没有，1 个未知", "3 captured by us, 3 more in third-party scans; 5 without, 1 unknown"]),
        dict(v="3 / 5", l=["深度站点标识有误或为空", "Deep-dive sites with wrong or empty IDs"], s=["Sephora、Gymshark、Crocs", "Sephora, Gymshark, Crocs"]),
        dict(v=f"{n_server} / 5", l=["深度站点有服务端通道旁证", "Deep-dive sites with server-path evidence"],
             s=["Gymshark、Fashion Nova 强；Crocs、Samsung 较可能", "Gymshark, Fashion Nova strong; Crocs, Samsung likely"]),
        dict(v="0 / 11", l=["开启 GPC 后请求了 TikTok 的页面加载", "Page loads with GPC on that requested TikTok"],
             s=["6 个站点；Meta 也只有 1 个事件。TikTok 载荷没有隐私字段", "Six sites; Meta has one event only. No privacy field in TikTok payloads"]),
    ]
    data.update(
        generated=datetime.date(2026, 12, 24).isoformat(), kpis=kpis,
        vendors=[dict(key=k, name=n, short=SHORT[k]) for k, n, _ in VENDORS], sites=sites, coverage=cov,
        ttstatus=dict(present=["有像素", "Pixel present"], inconsistent=["结果不一致", "Inconsistent"],
                      thirdparty=["仅第三方扫描见到", "Third-party scans only"],
                      absent=["未见像素", "No pixel seen"], unknown=["扫描被拦", "Scan blocked"]),
        cell={"1": ["观察到", "Observed"], "0": ["未见", "Not seen"], "2": ["仅第三方扫描见到", "Third-party scans only"],
              "3": ["两次扫描结果不一致", "Inconsistent between scans"], "n": ["未知（扫描被拦）", "Unknown (scan blocked)"]},
        hyp=hypotheses(),
    )
    return data


def md_cell(c):
    if isinstance(c, dict):
        c = c.get("t", "")
    if isinstance(c, list):
        c = c[0]
    return str(c).replace("|", "\\|").replace("\n", " ")


def md_table(cols, rows):
    out = ["| " + " | ".join(md_cell(c) for c in cols) + " |", "|" + " --- |" * len(cols)]
    return "\n".join(out + ["| " + " | ".join(md_cell(c) for c in r) + " |" for r in rows])


def write_docs(data):
    """docs/METHOD.md and docs/SOURCES.md carry the same text as the report (Chinese only), so they cannot drift apart."""
    M, D = data["method"], data["deep"]
    z = md_cell
    note = "> 本文件由 `report/build.py` 根据 `report/content/` 生成。要修改请改内容文件后重新生成。中英双语版本见 PDF 报告。\n"
    ol = lambda items: "\n".join(f"{i}. {z(x)}" for i, x in enumerate(items, 1))
    ul = lambda items: "\n".join(f"- {z(x)}" for x in items)
    tab = lambda t: md_table(t["cols"], t["rows"])
    method = [
        "# 研究方法", note, "对应 PDF 报告第 2 章和第 16 章。脚本和数据的清单见 `docs/DATA.md`，来源见 `docs/SOURCES.md`。",
        "## 1. 研究问题", ol(M["questions"]), "## 2. 方法思路", ul(M["approach"]), "## 3. 工作步骤", tab(M["worksteps"]),
        "## 4. 采集批次", tab(M["batches"]), "## 5. 工具", tab(M["tools"]), "## 6. 判定规则", tab(M["rules"]),
        "## 7. 证据等级", md_table(["代码", "名称", "含义"], [[k, data["ev"][k], data["evlong"][k]] for k in data["ev"]]),
        "## 8. 测试环境", ul(M["env"]), "## 9. 复核方式", ul(M["verification"]),
        "## 10. 没有做的测试", z(D["nexttests"]["intro"]), tab(D["nexttests"]), "## 11. 局限", ol(data["limits"]),
    ]
    n_refs = sum(len(g["items"]) for g in data["refs"])
    sources = [
        "# 数据来源与公开资料", note, "对应 PDF 报告附录 F 和附录 G。", "## 1. 数据来源", tab(data["datasources"]),
        "## 2. 项目内的材料", ul(data["materials"]), f"## 3. 公开资料索引（{len(data['refs'])} 类，{n_refs} 条）",
    ]
    for g in data["refs"]:
        sources += [f"### {z(g['cat'])}（{len(g['items'])} 条）", "\n".join(f"- [{it[0]}]({it[1]})" for it in g["items"])]
    for name, parts in (("METHOD.md", method), ("SOURCES.md", sources)):
        path = os.path.join(ROOT, "docs", name)
        open(path, "w", encoding="utf-8").write("\n\n".join(parts) + "\n")
        print("wrote", os.path.relpath(path, ROOT), os.path.getsize(path))


PAGE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
__CSS__
</style>
</head>
<body class="__BODY__">
__HTML__
<script>window.DATA = __DATA__;</script>
<script>
__JS__
</script>
</body>
</html>
"""


def read(name):
    return open(os.path.join(HERE, "assets", name), encoding="utf-8").read()


def page(title, body_class, html, css_files, js_files, data):
    out = PAGE.replace("__TITLE__", title).replace("__BODY__", body_class).replace("__HTML__", html)
    out = out.replace("__CSS__", "\n".join(read(f) for f in css_files))
    out = out.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    return out.replace("__JS__", "\n".join(read(f) for f in js_files))


if __name__ == "__main__":
    data = build_data()
    os.makedirs(OUT_BUILD, exist_ok=True)
    json.dump(data, open(os.path.join(OUT_BUILD, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    targets = [
        (os.path.join(OUT_DELIVER, "TikTok广告主网站埋点研究_仪表盘.html"), "TikTok 广告主网站埋点研究 | Tagging Study Dashboard", "lang-zh dash",
         '<div id="app"></div><div id="tip"></div>', ["base.css", "dashboard.css"], ["lib.js", "dashboard.js"]),
        (os.path.join(OUT_BUILD, "report_print.html"), "TikTok 广告主网站埋点研究 | TikTok Advertiser Website Tagging Study", "lang-both print",
         '<div id="report"></div>', ["base.css", "report.css"], ["lib.js", "report.js"]),
    ]
    toc = os.path.join(OUT_BUILD, "toc_pages.json")
    print_data = dict(data, tocpages=json.load(open(toc)) if os.path.exists(toc) else {})
    for p, title, cls, html, css, js in targets:
        open(p, "w", encoding="utf-8").write(page(title, cls, html, css, js, print_data if "print" in cls else data))
        print("wrote", os.path.relpath(p, ROOT), os.path.getsize(p))
    write_docs(data)
