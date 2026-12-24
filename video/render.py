# -*- coding: utf-8 -*-
"""渲染说明视频：Pillow 逐帧绘制，ffmpeg 编码并合成旁白。

  python3 render.py                    渲染全片，写出 ../deliverables/ 下的 mp4 和 srt
  python3 render.py --still 12.5 40    只导出指定时间点的画面到 build/stills/（检查排版用）
  python3 render.py --sheet 24         导出均匀抽帧的缩略图总览
  python3 render.py --scene coverage   只渲染一个场景到 build/seg_<id>.mp4

画面上的数字都写在下面的 build_* 函数里，来源是 report/content/ 和
data/derived/evidence_index.json；改动数字前先核对这两处。
"""
import argparse
import json
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(PROJECT / "report"))
from storyboard import SCENES, CHAPTERS  # noqa: E402
import sites as report_sites  # noqa: E402

BUILD = HERE / "build"
OUT_DIR = PROJECT / "deliverables"
OUT_STEM = "TikTok广告主网站埋点研究_说明视频"

W, H, FPS = 1920, 1080, 30
FONT_PATH = "/System/Library/Fonts/Hiragino Sans GB.ttc"

NAVY = (11, 18, 32)
INK = (15, 23, 42)
INK2 = (51, 65, 85)
MUTED = (100, 116, 139)
LINE = (226, 232, 240)
BG = (246, 247, 249)
CARD = (255, 255, 255)
SOFT = (248, 250, 252)
WHITE = (255, 255, 255)
HOT = (225, 29, 72)
HOT_SOFT = (255, 228, 234)
BAR = (148, 163, 184)
SLATE = (71, 85, 105)
WARN = (180, 83, 9)
WARN_SOFT = (254, 243, 199)
NA_SOFT = (241, 245, 249)
NA_LINE = (203, 213, 225)
DARK_CARD = (30, 41, 59)
DARK_LINE = (51, 65, 85)
DARK_TEXT = (148, 163, 184)
DARK_TEXT2 = (226, 232, 240)

EV = {
    "N": ((29, 78, 216), (239, 246, 255), (191, 219, 254)),
    "C": ((109, 40, 217), (245, 243, 255), (221, 214, 254)),
    "F": ((15, 118, 110), (240, 253, 250), (153, 246, 228)),
    "T": ((146, 64, 14), (255, 251, 235), (253, 230, 138)),
    "I": ((71, 85, 105), (248, 250, 252), (203, 213, 225)),
}

TIMELINE = json.loads((BUILD / "timeline.json").read_text(encoding="utf-8"))
TOTAL = TIMELINE["total"]
SCENE_META = {s["id"]: s for s in SCENES}
SCENE_INDEX = {s["id"]: i for i, s in enumerate(TIMELINE["scenes"])}
CUES = {s["id"]: {b["id"]: (b["start"] - s["start"], b["end"] - s["start"]) for b in s["beats"]}
        for s in TIMELINE["scenes"]}


def cue(scene_id, beat_id, frac=0.0):
    a, b = CUES[scene_id][beat_id]
    return a + (b - a) * frac


# ---------------------------------------------------------------- 基础绘制
@lru_cache(maxsize=None)
def font(size, bold=False):
    return ImageFont.truetype(FONT_PATH, int(size), index=2 if bold else 0)


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def appear(t, t0, dur=0.5, dist=24):
    k = ease((t - t0) / dur)
    return k, (1 - k) * dist


NO_START = "，。、；：？！）》」』%”"


def tokens(s):
    out, buf = [], ""
    for ch in s:
        if ch.isascii() and (ch.isalnum() or ch in "_.-%/+&#'"):
            buf += ch
        else:
            if buf:
                out.append(buf)
                buf = ""
            out.append(ch)
    if buf:
        out.append(buf)
    return out


def wrap(s, f, max_w):
    lines, cur = [], ""
    for tk in tokens(s):
        if cur and f.getlength(cur + tk) > max_w and tk not in NO_START:
            lines.append(cur.rstrip())
            cur = tk.lstrip()
        else:
            cur += tk
    if cur:
        lines.append(cur)
    return lines


def text_img(s, size, color=INK, bold=False, max_w=None, align="l", line_h=1.45):
    f = font(size, bold)
    lines = wrap(s, f, max_w) if max_w else [s]
    lh = int(round(size * line_h))
    w = int(max(f.getlength(l) for l in lines)) + 4
    h = lh * (len(lines) - 1) + int(size * 1.3)
    img = Image.new("RGBA", (max(1, w), h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        lw = f.getlength(l)
        x = 0 if align == "l" else (w - lw) / 2 if align == "c" else w - lw
        d.text((x, i * lh), l, font=f, fill=color)
    return img


def fit_text(s, max_w, size, color=INK, bold=False, min_size=13):
    while size > min_size and font(size, bold).getlength(s) > max_w:
        size -= 1
    return text_img(s, size, color, bold)


def rrect(w, h, r=16, fill=CARD, outline=None, width=1, ss=2):
    w, h = max(1, int(w)), max(1, int(h))
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=min(r, w // 2, h // 2) * ss,
                        fill=fill, outline=outline, width=width * ss)
    return img.resize((w, h), Image.LANCZOS)


def overlay(base, piece, x, y):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.paste(piece, (int(x), int(y)), piece)
    return Image.alpha_composite(base, layer)


def make_card(w, h, items=(), fill=CARD, outline=LINE, radius=16, top=None, left=None):
    """items: [(图片, x, y)]，坐标相对卡片左上角。"""
    body = Image.new("RGB", (w, h), fill)
    for src, x, y in items:
        body.paste(src, (int(x), int(y)), src)
    img = body.convert("RGBA")
    img.putalpha(rrect(w, h, radius, fill, (0, 0, 0, 0)).getchannel("A"))
    if outline:
        img = overlay(img, rrect(w, h, radius, (0, 0, 0, 0), outline, 1), 0, 0)
    if top:
        img = overlay(img, rrect(w, 40, radius, top).crop((0, 0, w, 8)), 0, 0)
    if left:
        img = overlay(img, rrect(40, h, radius, left).crop((0, 0, 8, h)), 0, 0)
    return img


def pill(s, size=22, fg=INK2, bg=CARD, outline=None, padx=22, h=None, bold=False):
    f = font(size, bold)
    w = int(f.getlength(s)) + padx * 2
    h = h or int(size * 2.0)
    img = rrect(w, h, h // 2, bg, outline, 1)
    d = ImageDraw.Draw(img)
    ref = f.getbbox("国")
    d.text((padx, (h - (ref[3] - ref[1])) / 2 - ref[1]), s, font=f, fill=fg)
    return img


def badge(n, d=76, fill=HOT, size=38, fg=WHITE):
    img = rrect(d, d, d // 2, fill)
    f = font(size, True)
    b = f.getbbox(n)
    ImageDraw.Draw(img).text(((d - (b[2] - b[0])) / 2 - b[0], (d - (b[3] - b[1])) / 2 - b[1]),
                             n, font=f, fill=fg)
    return img


def ev_chip(code, name, size=20):
    fg, bg, line = EV[code]
    return pill(code + " " + name, size, fg, bg, line, padx=16, h=int(size * 1.9), bold=True)


def put(frame, img, x, y, a=1.0, anchor="lt"):
    if a <= 0.004:
        return
    if anchor[0] == "c":
        x -= img.width / 2
    elif anchor[0] == "r":
        x -= img.width
    if anchor[1] == "c":
        y -= img.height / 2
    elif anchor[1] == "b":
        y -= img.height
    x, y = int(round(x)), int(round(y))
    if a >= 0.996:
        frame.paste(img, (x, y), img)
    else:
        frame.paste(img, (x, y), img.getchannel("A").point(lambda v: int(v * a)))


class El:
    def __init__(self, img, x, y, t0=0.0, dur=0.5, dist=24, anchor="lt"):
        self.img, self.x, self.y, self.t0, self.dur, self.dist, self.anchor = img, x, y, t0, dur, dist, anchor


class Ctx:
    def __init__(self, frame, t, g):
        self.frame, self.t, self.g = frame, t, g

    def el(self, e):
        a, dy = appear(self.t, e.t0, e.dur, e.dist)
        put(self.frame, e.img, e.x, e.y + dy, a, e.anchor)

    def els(self, items):
        for e in items:
            self.el(e)


# ---------------------------------------------------------------- 页面框架
@lru_cache(maxsize=None)
def header(scene_id):
    meta = SCENE_META[scene_id]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([120, 64, 134, 78], fill=HOT)
    t = text_img("TikTok 广告主网站埋点研究", 22, MUTED)
    img.paste(t, (148, 54), t)
    t = text_img(meta["title"], 52, INK, True)
    img.paste(t, (120, 96), t)
    x = 1800
    for i in range(len(CHAPTERS) - 1, -1, -1):
        cur, past = i == meta["chapter"], i < meta["chapter"]
        f = font(22, cur)
        w = int(f.getlength(CHAPTERS[i])) + 40
        p = pill(CHAPTERS[i], 22, WHITE if cur else INK2 if past else MUTED,
                 NAVY if cur else SOFT if past else CARD, None if cur or past else LINE, padx=20, h=44, bold=cur)
        x -= w
        img.paste(p, (x, 56), p)
        x -= 10
    if meta.get("foot"):
        t = text_img(meta["foot"], 20, MUTED)
        img.paste(t, (120, 1032), t)
    return img


@lru_cache(maxsize=None)
def solid(color):
    return Image.new("RGB", (W, H), color)


@lru_cache(maxsize=None)
def base_frame(scene_id):
    frame = solid(BG).copy()
    frame.paste(header(scene_id), (0, 0), header(scene_id))
    return frame


def scene_bg(scene_id):
    return NAVY if SCENE_META[scene_id].get("dark") else BG


@lru_cache(maxsize=None)
def sub_img(text):
    f = font(38)
    w = int(f.getlength(text)) + 80
    img = rrect(w, 68, 14, (11, 18, 32, 222))
    ref = f.getbbox("国")
    ImageDraw.Draw(img).text((40, (68 - (ref[3] - ref[1])) / 2 - ref[1]), text, font=f, fill=WHITE)
    return img


def display_len(s):
    return sum(1.0 if ord(ch) > 0x2E7F else 0.55 for ch in s)


def build_subs():
    subs = []
    for sc in TIMELINE["scenes"]:
        for b in sc["beats"]:
            w = [display_len(l) for l in b["sub"]]
            tot = sum(w)
            t = b["start"]
            span = b["end"] - b["start"]
            for i, l in enumerate(b["sub"]):
                d = span * w[i] / tot
                end = t + d if i < len(b["sub"]) - 1 else b["end"] + 0.18
                subs.append([t, end, l])
                t += d
    for i in range(len(subs) - 1):
        if subs[i][1] > subs[i + 1][0]:
            subs[i][1] = subs[i + 1][0]
    return subs


SUBS = build_subs()


def draw_chrome(frame, g, dark):
    d = ImageDraw.Draw(frame)
    d.rectangle([0, 1072, W, 1080], fill=DARK_LINE if dark else LINE)
    d.rectangle([0, 1072, int(W * clamp(g / TOTAL)), 1080], fill=HOT)
    for a, b, text in SUBS:
        if a <= g < b:
            k = min(1.0, (g - a) / 0.12, (b - g) / 0.12)
            put(frame, sub_img(text), W / 2, 944, clamp(k), "ct")
            break


# ---------------------------------------------------------------- 场景内容
@lru_cache(maxsize=None)
def build_cover():
    c2 = cue("cover", "c2")
    els = [
        El(rrect(96, 8, 4, HOT), 140, 300, 0.15),
        El(text_img("TikTok 广告主网站埋点研究", 92, WHITE, True), 140, 326, 0.2, 0.7, 30),
        El(text_img("TikTok Advertiser Website Tagging Study", 36, DARK_TEXT), 140, 462, 0.4, 0.6),
        El(text_img("三分钟说明：问题 · 方法 · 对象 · 尝试 · 结果", 40, DARK_TEXT2), 140, 548, c2, 0.6),
        El(text_img("采集时间 2026-12-22 至 12-23 · 内部研究，不对外 · 全部结论来自浏览器端抓包和公开资料",
                    24, DARK_TEXT), 140, 900, 0.8, 0.6),
    ]
    x = 140
    for i, name in enumerate(CHAPTERS[:5]):
        p = pill(name, 32, WHITE, DARK_CARD, DARK_LINE, padx=30, h=72, bold=True)
        els.append(El(p, x, 650, c2 + 0.4 + i * 0.13, 0.5, 18))
        x += p.width + 18
    for i, site in enumerate(report_sites.SITES):
        hot = site[6] in ("present", "inconsistent")
        s = rrect(44, 44, 9, HOT if hot else DARK_LINE)
        els.append(El(s, 1300 + (i % 8) * 58, 480 + (i // 8) * 58, 0.5 + i * 0.02, 0.4, 14))
    els.append(El(text_img("32 个美国广告主网站 · 9 个有 TikTok 像素", 24, DARK_TEXT), 1300, 724, 1.2, 0.6))
    return els


def scene_cover(ctx):
    ctx.els(build_cover())


@lru_cache(maxsize=None)
def build_questions():
    q = [
        ("1", "装了哪些标签？", "这些广告主网站上装了哪些广告供应商的标签？TikTok 像素的覆盖和 Meta、Google 相比如何？",
         [("N", "网络层"), ("C", "调用层")]),
        ("2", "信号质量差在哪？", "装了 TikTok 像素的站点，发给 TikTok 的信号质量如何？和同一页面上的 Meta 相比差在哪里？",
         [("N", "网络层"), ("C", "调用层"), ("F", "容器配置")]),
        ("3", "优先改什么？", "基于这些观察，TikTok 在产品、合作伙伴模板和客户支持上应该优先改什么，量级多大？",
         [("T", "第三方"), ("I", "推断")]),
    ]
    els = []
    for i, (n, title, body, tags) in enumerate(q):
        items = [(badge(n), 36, 44), (text_img(title, 40, INK, True), 36, 150),
                 (text_img(body, 28, INK2, max_w=468, line_h=1.6), 36, 232)]
        x = 36
        for code, name in tags:
            c = ev_chip(code, name)
            items.append((c, x, 580))
            x += c.width + 10
        card = make_card(540, 660, items, top=HOT)
        els.append(El(card, 120 + i * 560, 225, cue("questions", f"q{i + 1}"), 0.55, 28))
    return els


def scene_questions(ctx):
    ctx.els(build_questions())


@lru_cache(maxsize=None)
def build_method():
    m = [
        ("1", "只观察，不干预", "用真实浏览器打开公开页面，记录浏览器发出的全部请求。不登录、不注册、不下单。"),
        ("2", "三层证据", "网络层：请求和载荷。调用层：站点传给 SDK 的调用。配置层：标签管理器里的规则。"),
        ("3", "用对照下判断", "同一次加载里比较 TikTok 与 Meta、Google；同一页面开关 GPC、点击拒绝、换移动端标识。"),
        ("4", "数字可以重算", "原始抓包全部保留；26 组关键数字由脚本从原始数据重算。"),
    ]
    els = []
    for i, (n, title, body) in enumerate(m):
        items = [(badge(n, 48, HOT, 26), 28, 28), (text_img(title, 32, INK, True), 92, 30),
                 (text_img(body, 24, INK2, max_w=364, line_h=1.55), 28, 108)]
        if i == 3:
            big = text_img("26 / 26", 52, HOT, True)
            items.append((big, 420 - 36 - big.width, 228))
        card = make_card(420, 330, items, top=HOT)
        els.append(El(card, 120 + i * 420, 205, cue("method", f"m{i + 1}"), 0.5, 24))
    els.append(El(text_img("每条结论都标注证据等级", 28, INK, True), 120, 578, cue("method", "m2", 0.1)))
    ev = [("N", "网络层", "美国 IP 抓到的真实请求载荷"), ("C", "调用层", "站点传给 SDK 的调用"),
          ("F", "容器配置", "标签管理器里的规则"), ("T", "第三方", "公开扫描和第三方估算"),
          ("I", "推断", "由证据推断，未直接观察到")]
    for i, (code, name, desc) in enumerate(ev):
        fg, bg, line = EV[code]
        items = [(text_img(code, 52, fg, True), 28, 18), (text_img(name, 28, INK, True), 28, 96),
                 (text_img(desc, 21, MUTED, max_w=264, line_h=1.45), 28, 142)]
        card = make_card(320, 226, items, fill=bg, outline=line)
        els.append(El(card, 120 + i * 336, 640, cue("method", "m2", 0.25) + i * 0.14, 0.45, 18))
    return els


def scene_method(ctx):
    ctx.els(build_method())


@lru_cache(maxsize=None)
def build_objects():
    tiles, els = [], []
    for i, site in enumerate(report_sites.SITES):
        name, cat, scan, tt = site[1], site[3][0], site[5], site[6]
        x, y = 120 + (i % 8) * 156, 230 + (i // 8) * 108
        nm = fit_text(name, 124, 20, INK, True)
        base = make_card(144, 96, [(nm, 72 - nm.width / 2, 20), (text_img(cat, 15, MUTED), 72, 54)],
                         radius=12)
        t = {"x": x, "y": y, "base": base, "blocked": None, "pixel": None, "t0": 0.25 + i * 0.012}
        if scan == "blocked":
            nm2 = fit_text(name, 124, 20, MUTED, True)
            t["blocked"] = make_card(144, 96, [(nm2, 72 - nm2.width / 2, 20), (text_img("被拦截", 15, MUTED), 72, 54)],
                                     fill=NA_SOFT, outline=NA_LINE, radius=12)
        if tt in ("present", "inconsistent"):
            sub = text_img(cat, 15, MUTED)
            if tt == "inconsistent":
                sub = text_img(cat + " · 不一致", 14, WARN)
            items = [(nm, 72 - nm.width / 2, 20), (sub, 72 - sub.width / 2, 54)]
            dot = rrect(10, 10, 5, HOT)
            items.append((dot, 144 - 16, 6))
            t["pixel"] = make_card(144, 96, items, fill=HOT_SOFT, outline=HOT, radius=12)
            t["pixel"] = overlay(t["pixel"], rrect(144, 96, 12, (0, 0, 0, 0), HOT, 3), 0, 0)
        tiles.append(t)
    stats = [("32", "站点", "前 25 大的 22 个 + 10 个", "o1", 0.1), ("24", "完整加载", "至少一次整页加载", "o2", 0.05),
             ("8", "被拦截", "只有公开扫描的旁证", "o2", 0.45), ("9", "有 TikTok 像素", "HelloFresh 两次扫描不一致", "o3", 0.1)]
    for i, (num, label, desc, beat, frac) in enumerate(stats):
        items = [(text_img(num, 46, HOT, True), 24, 18), (text_img(label, 24, INK, True), 118, 14),
                 (text_img(desc, 18, MUTED, max_w=244), 118, 52)]
        card = make_card(380, 96, items, radius=12)
        els.append(El(card, 1420, 230 + i * 108, cue("objects", beat, frac), 0.5, 20))
    x = 120
    for sw, label, beat, frac in [(rrect(20, 20, 4, CARD, LINE, 1), "完整加载 24", "o2", 0.1),
                                  (rrect(20, 20, 4, HOT_SOFT, HOT, 2), "有 TikTok 像素 9", "o3", 0.2),
                                  (rrect(20, 20, 4, NA_SOFT, NA_LINE, 1), "被拦截 8", "o2", 0.5)]:
        els.append(El(sw, x, 694, cue("objects", beat, frac), 0.4, 10))
        t = text_img(label, 22, INK2)
        els.append(El(t, x + 30, 688, cue("objects", beat, frac), 0.4, 10))
        x += 30 + t.width + 44
    els.append(El(text_img("HelloFresh 两次扫描结果不一致，按有像素计入。", 20, MUTED), 120, 740,
                  cue("objects", "o3", 0.3), 0.5, 10))
    return tiles, els


def scene_objects(ctx):
    tiles, els = build_objects()
    kb = ease((ctx.t - cue("objects", "o2", 0.15)) / 0.5)
    kp = ease((ctx.t - cue("objects", "o3", 0.1)) / 0.5)
    for t in tiles:
        a, dy = appear(ctx.t, t["t0"], 0.4, 18)
        put(ctx.frame, t["base"], t["x"], t["y"] + dy, a)
        if t["blocked"] is not None and kb > 0:
            put(ctx.frame, t["blocked"], t["x"], t["y"] + dy, a * kb)
        if t["pixel"] is not None and kp > 0:
            put(ctx.frame, t["pixel"], t["x"], t["y"] + dy, a * kp)
    ctx.els(els)


@lru_cache(maxsize=None)
def build_batches():
    rows = [
        ("首页扫描", "32", "站点 · 36 次加载", "上海 IP，真实 Chrome 打开首页，记录全部第三方请求"),
        ("美国 IP 漏斗抓包", "17", "站点 · 76 次", ["落地页", "搜索", "品类页", "商品页", "加购", "购物车", "结账起点"]),
        ("美国 IP 条件测试", "8", "站点 · 76 次", ["移动端标识 + 点击 ID", "GPC", "点击拒绝", "全新会话 ×3"]),
        ("本地调用层抓包", "3", "站点 · 16 步", "读站点传给各厂商 SDK 的调用队列，得到网络层看不到的参数"),
        ("标签容器解读", "5", "站点", "GTM、Tealium、Adobe Launch 的规则逐条读：触发条件、事件映射、同意条件"),
        ("公开数据", "32", "品牌 · 21 域名", "urlscan.io 公开扫描、Semrush 流量；HTTP Archive、W3Techs 大样本"),
    ]
    els = []
    for i, (name, num, unit, detail) in enumerate(rows):
        nimg = text_img(num, 46, HOT, True)
        uimg = text_img(unit, 24, INK2)
        items = [(text_img(name, 32, INK, True), 40, 30), (nimg, 440, 20),
                 (uimg, 440 + nimg.width + 10, 38)]
        x = max(690, 440 + nimg.width + 10 + uimg.width + 28)
        if isinstance(detail, str):
            items.append((text_img(detail, 24, INK2), x, 32))
        else:
            for j, c in enumerate(detail):
                if j:
                    a = text_img("→", 20, MUTED)
                    items.append((a, x, 37))
                    x += a.width + 8
                p = pill(c, 20, INK2, SOFT, LINE, padx=14, h=42)
                items.append((p, x, 29))
                x += p.width + 8
        card = make_card(1680, 100, items, left=HOT)
        els.append(El(card, 120, 205 + i * 110, cue("batches", f"b{i + 1}"), 0.5, 22))
    return els


def scene_batches(ctx):
    ctx.els(build_batches())


VENDORS = [("Google Ads / CM360", 15), ("Meta", 13), ("The Trade Desk", 11), ("Microsoft Ads", 10),
           ("Snapchat", 10), ("TikTok", 9), ("Amazon Ads", 9), ("Pinterest", 8), ("Reddit", 8),
           ("Criteo", 4), ("X", 2), ("LinkedIn", 2)]
BAR_SCALE = 520 / 15


@lru_cache(maxsize=None)
def build_coverage():
    t1 = cue("coverage", "r1")
    els = [El(text_img("24 个完整扫描的站点中，加载各厂商标签的站点数", 24, INK2), 120, 200, t1, 0.5, 14)]
    bars = []
    for i, (name, v) in enumerate(VENDORS):
        y = 250 + i * 50
        hot = name == "TikTok"
        lab = text_img(name, 26, HOT if hot else INK2, hot)
        els.append(El(lab, 400, y + 2, t1 + i * 0.04, 0.4, 12, "rt"))
        bars.append((rrect(int(v * BAR_SCALE), 30, 6, HOT if hot else BAR), 420, y, t1 + 0.25 + i * 0.04,
                     text_img(str(v), 26, INK, True)))
    card_a = make_card(740, 260, [
        (text_img("全网口径方向一致", 28, INK, True), 36, 26),
        (text_img("9.4×", 84, HOT, True), 36, 68),
        (text_img("HTTP Archive 2026 年 9 月的 1547 万个首页：TikTok 像素占 1.65%，Meta 像素的铺设面是它的 9.4 倍。",
                  22, INK2, max_w=668, line_h=1.5), 36, 180)])
    els.append(El(card_a, 1060, 205, cue("coverage", "r3"), 0.55, 26))
    seg = Image.new("RGB", (660, 44), (203, 213, 225))
    seg.paste(Image.new("RGB", (330, 44), HOT), (0, 0))
    seg.paste(Image.new("RGB", (275, 44), SLATE), (330, 0))
    seg = seg.convert("RGBA")
    seg.putalpha(rrect(660, 44, 8, WHITE).getchannel("A"))
    d = ImageDraw.Draw(seg)
    for txt, x0, x1, fg in [("6", 0, 330, WHITE), ("5", 330, 605, WHITE), ("1", 605, 660, INK2)]:
        f = font(22, True)
        b = f.getbbox(txt)
        d.text((x0 + (x1 - x0 - (b[2] - b[0])) / 2 - b[0], (44 - (b[3] - b[1])) / 2 - b[1]), txt, font=f, fill=fg)
    items = [(text_img("头部广告主：缺口集中在 5 个账户", 28, INK, True), 36, 26),
             (text_img("22 个头部广告主按可能的主要投放目标分组（推断）", 20, MUTED), 36, 70), (seg, 36, 110)]
    legend = [(HOT, "6 有像素：Ulta、State Farm、Samsung 等"), (SLATE, "5 没有：Liberty Mutual、AT&T、Verizon、Capital One、Lego"),
              ((203, 213, 225), "1 未知：Allstate（扫描被拦）"), (BAR, "10 不需要网页像素：应用、品牌或自有闭环")]
    for i, (c, s) in enumerate(legend):
        y = 176 + i * 46
        items.append((rrect(16, 16, 4, c), 36, y + 6))
        items.append((text_img(s, 21, INK2), 62, y))
    card_b = make_card(740, 385, items)
    els.append(El(card_b, 1060, 485, cue("coverage", "r4"), 0.55, 26))
    return els, bars


def scene_coverage(ctx):
    els, bars = build_coverage()
    ctx.els(els)
    for img, x, y, t0, val in bars:
        k = ease((ctx.t - t0) / 0.6)
        if k <= 0:
            continue
        w = max(6, int(img.width * k))
        put(ctx.frame, img.crop((0, 0, w, img.height)), x, y)
        put(ctx.frame, val, x + w + 12, y + 2, k)


@lru_cache(maxsize=None)
def build_quality():
    els = []
    strip = make_card(1680, 92, [(text_img("5 个深度站点中 4 个有服务端通道的旁证：浏览器端的缺口不等于信号缺失", 30, INK, True), 36, 24)],
                      fill=HOT_SOFT, outline=HOT_SOFT, left=HOT)
    els.append(El(strip, 120, 205, cue("quality", "r5", 0.3), 0.5, 20))
    cards = [
        ("3 / 5", "标识的值有误",
         "Sephora 传空字符串的哈希；Gymshark 传占位邮箱和未哈希的 _ga；Crocs 传空对象，而同页的 Meta 和 Reddit 拿到了 external_id。",
         "SDK 给每个标识打了诊断标签，却把占位邮箱标为有效。"),
        ("4 / 8", "两条通道无法去重",
         "8 个有像素的站点里，4 个完全没有去重 id；Meta 在 6 个站点上基本齐全。",
         "Fashion Nova、Crocs 的全部事件都带去重 id。"),
        ("0 / 8", "隐私标记只配给了 Meta",
         "8 个站点的 TikTok 载荷里没有任何隐私字段（152 个事件）；Meta 的 LDU 在 Sephora、Samsung、State Farm 生效。",
         "Google 的同意参数在 15 个站点上都有。"),
    ]
    for i, (stat, title, body, note) in enumerate(cards):
        items = [(text_img(stat, 72, HOT, True), 36, 34), (text_img(title, 34, INK, True), 36, 138),
                 (text_img(body, 24, INK2, max_w=468, line_h=1.55), 36, 206),
                 (rrect(468, 2, 1, LINE), 36, 452),
                 (text_img(note, 21, MUTED, max_w=468, line_h=1.5), 36, 470)]
        card = make_card(540, 560, items, top=HOT)
        els.append(El(card, 120 + i * 570, 320, cue("quality", f"r{i + 6}"), 0.55, 26))
    return els


def scene_quality(ctx):
    ctx.els(build_quality())


@lru_cache(maxsize=None)
def build_conditions():
    cards = [
        ("52 / 52", "点击 ID 全部保持", "r9", 0.15,
         "8 个站点用 iPhone 浏览器标识加测试点击 ID 落地：落地页 27/27、下一页 25/25 的事件带点击 ID，cookie 在 8/8 个站点写入并保持。"),
        ("0 : 1", "开启 GPC 之后", "r10", 0.1,
         "6 个站点、11 次正常加载：TikTok 的请求是 0，Meta 只有 1 个事件。同一页面不开 GPC 时，Sephora、Crocs、State Farm、Ulta 各发 4 到 5 个 TikTok 事件。"),
        ("41.8 : 39.9 秒", "首个事件的时间", "r11", 0.0,
         "38 次加载的中位时间。两家都晚，原因是数据中心网络；TikTok 比 Meta 晚 3 秒以上的有 13 次，Meta 更晚的是 0 次。"),
        ("8 / 8", "自动采集的范围", "r11", 0.85,
         "8 个站点都自动发送落地页浏览和互动会话事件；6 个上报页面结构化数据；Crocs 上 SDK 读取了站点的 GTM 数据层。"),
    ]
    els = []
    for i, (stat, title, beat, frac, body) in enumerate(cards):
        items = [(text_img(stat, 64, HOT, True), 36, 30), (text_img(title, 30, INK, True), 36, 124),
                 (text_img(body, 24, INK2, max_w=748, line_h=1.5), 36, 180)]
        card = make_card(820, 300, items, top=HOT)
        els.append(El(card, 120 + (i % 2) * 860, 205 + (i // 2) * 315, cue("conditions", beat, frac), 0.55, 24))
    strip = make_card(1680, 66, [(text_img("含义：给 TikTok 补上隐私字段是合规对齐，不找回信号。", 26, INK, True), 36, 15)],
                      fill=HOT_SOFT, outline=HOT_SOFT, left=HOT)
    els.append(El(strip, 120, 840, cue("conditions", "r11", 0.35), 0.5, 16))
    return els


def scene_conditions(ctx):
    ctx.els(build_conditions())


@lru_cache(maxsize=None)
def build_asks():
    els = []
    lab = text_img("差在三处：", 28, INK, True)
    els.append(El(lab, 120, 216, cue("asks", "a1", 0.45)))
    x = 120 + lab.width + 8
    for i, s in enumerate(["有效性校验", "模板默认值", "采用率"]):
        p = pill(s, 26, HOT, HOT_SOFT, HOT_SOFT, padx=26, h=60, bold=True)
        els.append(El(p, x, 205, cue("asks", "a1", 0.5) + i * 0.3, 0.45, 14))
        x += p.width + 14
    cards = [
        ("1", "产品与诊断", "让匹配质量评分判断值是否有效，并向合作伙伴开放",
         "占位邮箱、空值哈希、未哈希的 cookie 计入评分；提供可批量读取的质量接口；评估免托管的服务端方案。", "R1、R4、R11、R15"),
        ("2", "合作伙伴模板", "补上隐私设置和自动采集开关",
         "GTM 模板加 LDU 和同意字段；mParticle 加 LDU，Tealium 加同意映射；去重 id 没填时由模板生成；受监管行业默认关闭自动采集。",
         "R2、R4、R10、R12、R14"),
        ("3", "内部数据与试点", "批准调取 12 个账户的数据，做 3 个对照试点",
         "服务端判断、影响估算和规模测算都是推断；事件管理工具里的数据可以在两周内把它们变成事实。", "R3、R7、R11"),
    ]
    for i, (n, owner, title, body, recs) in enumerate(cards):
        items = [(badge(n, 52, HOT, 28), 36, 30), (text_img(owner, 22, MUTED), 104, 40),
                 (text_img(title, 30, INK, True, max_w=468, line_h=1.4), 36, 100),
                 (text_img(body, 23, INK2, max_w=468, line_h=1.55), 36, 196),
                 (text_img("对应建议：" + recs, 20, MUTED), 36, 348)]
        card = make_card(540, 390, items, top=HOT)
        els.append(El(card, 120 + i * 570, 285, cue("asks", "a2", 0.08 + i * 0.3), 0.55, 26))
    items = [(text_img("机会规模只能给量级（情景算术）", 26, INK, True), 36, 24)]
    for i, (name, val) in enumerate([("低", "约 170 万美元"), ("中", "约 3800 万美元"), ("高", "约 2.7 亿美元")]):
        x0 = 36 + i * 300
        items.append((rrect(280, 96, 12, SOFT, LINE, 1), x0, 76))
        items.append((text_img(name, 22, MUTED), x0 + 20, 88))
        items.append((text_img(val, 30, INK, True), x0 + 20, 122))
    items.append((text_img("高低相差 160 倍，比例全是假设；没有账户的花费数据。", 22, INK2, max_w=480, line_h=1.5), 960, 88))
    els.append(El(make_card(1680, 200, items), 120, 700, cue("asks", "a3"), 0.55, 22))
    return els


def scene_asks(ctx):
    ctx.els(build_asks())


@lru_cache(maxsize=None)
def build_limits():
    els = []
    els.append(El(text_img("没有做的测试，以及因此还不能确定的事", 28, INK, True), 120, 200, 0.2, 0.5, 14))
    notdone = [
        ("TikTok 内部数据（约 12 个账户）", "服务端事件是否送达、匹配质量、去重是否成功，目前都是推断", True),
        ("真实的 Safari 和应用内浏览器", "移动端结果不包含 Safari 对 cookie 的限制", False),
        ("结账页、购买事件、State Farm 报价流程", "没有下单，购买事件全部未测", False),
        ("Sephora、State Farm、Crocs 的页面退出；Ulta 的重复", "退出后的行为只有 3 个站点的证据，Ulta 是单次观察", False),
        ("住宅 IP 和其他州；8 个被拦截的站点", "同意行为只代表一个加州数据中心 IP", False),
        ("Samsung 1 月重测；创意中心逐品牌核对；模板界面实际配置", "规则时效、投放目标分组和模板审计没有实测", False),
    ]
    t1 = cue("limits", "l1")
    for i, (title, desc, hot) in enumerate(notdone):
        items = [(text_img(title, 26, INK, True), 28, 14), (text_img(desc, 22, INK2), 28, 54)]
        card = make_card(1060, 96, items, fill=HOT_SOFT if hot else CARD,
                         outline=HOT_SOFT if hot else LINE, left=HOT if hot else BAR)
        els.append(El(card, 120, 250 + i * 104, t1 + i * 0.5, 0.45, 16))
    els.append(El(text_img("结论的边界", 28, INK, True), 1230, 200, t1 + 0.6, 0.5, 14))
    limits = ["只能看到浏览器端。服务端回传的等级是依据旁证的推断。",
              "样本小：32 个站点，24 个完整加载；每个 GPC 和拒绝条件只跑一次。",
              "排名、花费、访问量是第三方模型估算。",
              "影响区间和机会规模是情景算术，不是测量值。",
              "合规内容不构成法律意见；产品对标依据截至 2026-12-23 的公开文档。"]
    for i, s in enumerate(limits):
        card = make_card(570, 116, [(text_img(s, 24, INK2, max_w=510, line_h=1.5), 28, 18)], left=BAR)
        els.append(El(card, 1230, 250 + i * 126, t1 + 0.8 + i * 0.35, 0.45, 16))
    return els


def scene_limits(ctx):
    ctx.els(build_limits())


@lru_cache(maxsize=None)
def build_outro():
    e1 = cue("outro", "e1")
    els = [
        El(rrect(96, 8, 4, HOT), 140, 290, 0.15),
        El(text_img("TikTok 广告主网站埋点研究", 72, WHITE, True), 140, 318, 0.2, 0.7, 28),
        El(text_img("完整的方法、证据和局限", 36, DARK_TEXT), 140, 432, 0.4, 0.6),
        El(text_img("26 / 26 关键数字可由脚本从原始数据重算", 28, DARK_TEXT2), 140, 780, e1 + 0.6, 0.6),
        El(text_img("内部研究，不对外 · 采集时间 2026-12-22 至 12-23", 24, DARK_TEXT), 140, 850, e1 + 0.9, 0.6),
    ]
    cards = [("报告 PDF", "105 页，中英双语"), ("仪表盘 HTML", "单个文件，可切换中英"),
             ("汇报 PPTX", "15 页，带讲稿备注"), ("说明视频", "3 分钟，旁白加字幕")]
    for i, (name, desc) in enumerate(cards):
        items = [(text_img(name, 32, WHITE, True), 28, 26), (text_img(desc, 22, DARK_TEXT), 28, 84)]
        card = make_card(380, 150, items, fill=DARK_CARD, outline=DARK_LINE)
        els.append(El(card, 140 + i * 400, 560, e1 + 0.2 + i * 0.15, 0.5, 20))
    return els


def scene_outro(ctx):
    ctx.els(build_outro())


SCENE_FUNCS = {
    "cover": scene_cover, "questions": scene_questions, "method": scene_method, "objects": scene_objects,
    "batches": scene_batches, "coverage": scene_coverage, "quality": scene_quality,
    "conditions": scene_conditions, "asks": scene_asks, "limits": scene_limits, "outro": scene_outro,
}


# ---------------------------------------------------------------- 逐帧与编码
def render_frame(si, g):
    sc = TIMELINE["scenes"][si]
    sid = sc["id"]
    dark = bool(SCENE_META[sid].get("dark"))
    t = g - sc["start"]
    dur = sc["end"] - sc["start"]
    if dark:
        frame = solid(NAVY).copy()
    elif t < 0.5:
        frame = solid(BG).copy()
        put(frame, header(sid), 0, 0, ease(t / 0.45))
    else:
        frame = base_frame(sid).copy()
    SCENE_FUNCS[sid](Ctx(frame, t, g))
    if si > 0:
        k = t / 0.35
        if k < 1:
            frame = Image.blend(solid(scene_bg(TIMELINE["scenes"][si - 1]["id"])), frame, ease(k))
    if si < len(TIMELINE["scenes"]) - 1:
        k = (t - (dur - 0.4)) / 0.4
        if k > 0:
            frame = Image.blend(frame, solid(scene_bg(TIMELINE["scenes"][si + 1]["id"])), ease(k))
    draw_chrome(frame, g, dark)
    return frame


def frame_range(si):
    sc = TIMELINE["scenes"][si]
    return int(round(sc["start"] * FPS)), int(round(sc["end"] * FPS))


def encode_segment(si):
    sc = TIMELINE["scenes"][si]
    out = BUILD / f"seg_{si:02d}_{sc['id']}.mp4"
    n0, n1 = frame_range(si)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", "-g", str(FPS * 2), "-r", str(FPS), str(out)],
        stdin=subprocess.PIPE)
    for n in range(n0, n1):
        ff.stdin.write(render_frame(si, n / FPS).tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError(f"ffmpeg 编码失败：{sc['id']}")
    return str(out)


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(path):
    nl = chr(10)
    out = []
    for i, (a, b, text) in enumerate(SUBS, 1):
        out.append(nl.join([str(i), srt_time(a) + " --> " + srt_time(b), text, ""]))
    path.write_text(nl.join(out), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", nargs="*", type=float)
    ap.add_argument("--sheet", type=int)
    ap.add_argument("--scene")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()

    if a.still is not None:
        d = BUILD / "stills"
        d.mkdir(parents=True, exist_ok=True)
        for g in a.still:
            si = max(i for i, s in enumerate(TIMELINE["scenes"]) if s["start"] <= g)
            render_frame(si, g).save(d / f"t_{g:07.2f}.png")
            print(d / f"t_{g:07.2f}.png")
        return
    if a.sheet:
        n = a.sheet
        cols = 4
        rows = (n + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 480, rows * 270), (30, 30, 30))
        for i in range(n):
            g = TOTAL * (i + 0.5) / n
            si = max(j for j, s in enumerate(TIMELINE["scenes"]) if s["start"] <= g)
            sheet.paste(render_frame(si, g).resize((480, 270), Image.LANCZOS), ((i % cols) * 480, (i // cols) * 270))
        out = BUILD / "sheet.png"
        sheet.save(out)
        print(out)
        return
    if a.scene:
        print(encode_segment(SCENE_INDEX[a.scene]))
        return

    n = len(TIMELINE["scenes"])
    with Pool(min(a.jobs, n)) as pool:
        segs = pool.map(encode_segment, range(n))
    lst = BUILD / "segments.txt"
    lst.write_text("".join("file '" + s + "'" + chr(10) for s in segs), encoding="utf-8")
    OUT_DIR.mkdir(exist_ok=True)
    out = OUT_DIR / f"{OUT_STEM}.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
         "-i", str(BUILD / "narration.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-ac", "2", "-metadata", "title=TikTok 广告主网站埋点研究 · 说明视频",
         "-metadata", "comment=内部研究，不对外", "-movflags", "+faststart", str(out)], check=True)
    write_srt(OUT_DIR / f"{OUT_STEM}.srt")
    print(out)


if __name__ == "__main__":
    main()
