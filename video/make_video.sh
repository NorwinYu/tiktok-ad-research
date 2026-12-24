#!/bin/sh
# 重新生成说明视频：先合成旁白，再渲染画面并合成。
set -e
cd "$(dirname "$0")"
python3 tts.py
python3 render.py
