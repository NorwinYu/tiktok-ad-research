# -*- coding: utf-8 -*-
"""按分镜逐句合成旁白，生成时间轴和整条音轨。

  python3 tts.py    合成缺失的句子，写出 build/timeline.json、build/narration.wav、narration.md

语音由 mcode-tools 的批量 TTS 生成，按「音色|语速|文本」的哈希缓存在 build/audio/，
所以只改一句旁白时只会重新合成那一句。
"""
import hashlib
import json
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storyboard import SCENES, VOICE, SPEED, TEMPO, GAP, LEAD, TAIL  # noqa: E402

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
AUDIO = BUILD / "audio"
SR = 48000


def key(text):
    return hashlib.sha1(f"{VOICE}|{SPEED}|{text}".encode()).hexdigest()[:16]


RETRY_WORDS = ("busy", "timeout", "rate", "unavailable", "temporarily", "tools_list_failed")


def run(cmd, tries=10):
    """运行命令；语音服务繁忙或暂时不可用时等待后重试。"""
    cmd = [str(c) for c in cmd]
    for k in range(tries):
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode == 0:
            return p.stdout
        text = (p.stderr or "") + (p.stdout or "")
        if any(w in text.lower() for w in RETRY_WORDS):
            wait = min(45, 15 * (k + 1))
            print(f"  服务繁忙，{wait} 秒后重试")
            time.sleep(wait)
            continue
        raise SystemExit(f"命令失败：{' '.join(cmd)}\n{text[:400]}")
    raise SystemExit(f"多次重试仍然失败：{' '.join(cmd)}")


def parse_json(text):
    i = text.find("{")
    return json.loads(text[i:]) if i >= 0 else {}


def call_tts(args):
    return parse_json(run(["mcode-tools", "connector", "call",
                           "connector__matrix__batch_text_to_audio", "--args-file", args]))


def synth_missing():
    AUDIO.mkdir(parents=True, exist_ok=True)
    for attempt in range(4):
        todo = [(b["id"], b["say"]) for s in SCENES for b in s["beats"]
                if not (AUDIO / f"{key(b['say'])}.mp3").exists()]
        if not todo:
            return
        print(f"需要合成 {len(todo)} 句")
        missing = []
        for i in range(0, len(todo), 10):
            chunk = todo[i:i + 10]
            req = {"requests": [{"text": t, "voice_id": VOICE, "speed": SPEED,
                                 "output_file": f"{bid}_{key(t)}"} for bid, t in chunk]}
            args = BUILD / "tts_args.json"
            args.write_text(json.dumps(req, ensure_ascii=False), encoding="utf-8")
            out = call_tts(args)
            if out.get("failed_items"):
                print(f"  有失败项：{json.dumps(out['failed_items'], ensure_ascii=False)[:300]}")
            # 服务会给重复生成的文件名加后缀（例如 " (7)"），所以按前缀匹配。
            names = [(it["file_name"].rsplit(".", 1)[0], it["node_id"]) for it in out.get("success_items", [])]
            for bid, t in chunk:
                base = f"{bid}_{key(t)}"
                node = next((n for name, n in names if name == base or name.startswith(base + " ")), None)
                if node is None:
                    missing.append(bid)
                    continue
                url = parse_json(run(["mcode-tools", "get_asset_url", node]))["download_url"]
                run(["curl", "-sSL", "-o", AUDIO / f"{key(t)}.mp3", url])
                print(f"  已合成 {bid}")
                time.sleep(1.0)
        if not missing:
            return
        print(f"有 {len(missing)} 句没有拿到（{', '.join(missing)}），15 秒后重试")
        time.sleep(15)
    raise SystemExit("语音合成多次重试仍然失败")


def load_trimmed(text):
    """把 mp3 转成 48k 单声道（按 TEMPO 提速），去掉首尾静音，返回 float32 数组。"""
    mp3 = AUDIO / f"{key(text)}.mp3"
    raw = AUDIO / f"{key(text)}.t{TEMPO}.raw.wav"
    if not raw.exists() or raw.stat().st_mtime < mp3.stat().st_mtime:
        flt = ["-filter:a", f"atempo={TEMPO}"] if abs(TEMPO - 1) > 1e-6 else []
        run(["ffmpeg", "-y", "-v", "error", "-i", mp3, *flt, "-ar", SR, "-ac", "1", "-c:a", "pcm_s16le", raw])
    with wave.open(str(raw)) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    thr = max(0.008, 0.02 * float(np.abs(data).max()))
    idx = np.where(np.abs(data) > thr)[0]
    a = max(0, int(idx[0]) - int(0.03 * SR))
    b = min(len(data), int(idx[-1]) + int(0.07 * SR))
    data = data[a:b].copy()
    n = int(0.008 * SR)
    data[:n] *= np.linspace(0, 1, n)
    data[-n:] *= np.linspace(1, 0, n)
    return data


def write_wav(path, data):
    pcm = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    BUILD.mkdir(exist_ok=True)
    synth_missing()

    t = 0.0
    scenes, clips = [], []
    for s in SCENES:
        start = t
        t += s.get("lead", LEAD)
        beats = []
        for i, b in enumerate(s["beats"]):
            data = load_trimmed(b["say"])
            dur = len(data) / SR
            beats.append({"id": b["id"], "say": b["say"], "sub": b["sub"],
                          "start": round(t, 3), "end": round(t + dur, 3)})
            clips.append((t, data))
            t += dur + (GAP if i < len(s["beats"]) - 1 else 0)
        t += s.get("tail", TAIL)
        scenes.append({"id": s["id"], "start": round(start, 3), "end": round(t, 3), "beats": beats})
    total = t

    track = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for start, data in clips:
        a = int(start * SR)
        track[a:a + len(data)] += data
    track = track[: int(total * SR)]
    peak = float(np.abs(track).max())
    if peak > 0:
        track *= 0.89 / peak
    write_wav(BUILD / "narration.wav", track)

    (BUILD / "timeline.json").write_text(json.dumps(
        {"total": round(total, 3), "voice": VOICE, "speed": SPEED, "scenes": scenes},
        ensure_ascii=False, indent=1), encoding="utf-8")

    meta = {x["id"]: x for x in SCENES}
    lines = ["# 说明视频旁白脚本", "",
             f"音色：{VOICE}；合成语速：{SPEED}，后期提速：{TEMPO}；"
             f"总时长：{int(total // 60)} 分 {total % 60:.0f} 秒。", ""]
    for s in scenes:
        m = meta[s["id"]]
        name = m.get("title") or ("片头" if s["id"] == "cover" else "片尾")
        lines.append(f"## {name}（{s['start']:.1f}–{s['end']:.1f} 秒）")
        lines.append("")
        for b in s["beats"]:
            lines.append(f"- {b['start']:.1f} 秒　{b['say']}")
        lines.append("")
    (ROOT / "narration.md").write_text("\n".join(lines), encoding="utf-8")

    print(f"总时长 {total:.1f} 秒（{int(total // 60)} 分 {total % 60:.0f} 秒），{len(clips)} 句")
    for s in scenes:
        print(f"  {s['id']:<11} {s['start']:6.1f} – {s['end']:6.1f}  ({s['end'] - s['start']:.1f}s)")


if __name__ == "__main__":
    main()
