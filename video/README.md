# 说明视频

三分钟说明视频的生成脚本：问题、方法、对象、尝试、结果、结论与边界。中文旁白加字幕，1920×1080，30 帧。

## 文件

| 文件 | 作用 |
| --- | --- |
| `storyboard.py` | 分镜和旁白。每一句的 `say` 是送去合成的文本，`sub` 是字幕行 |
| `tts.py` | 逐句合成语音，生成时间轴 `build/timeline.json`、音轨 `build/narration.wav` 和旁白稿 `narration.md` |
| `render.py` | 用 Pillow 逐帧绘制画面，ffmpeg 编码并合成旁白，输出到 `../deliverables/` |
| `make_video.sh` | 依次运行上面两步 |
| `narration.md` | 旁白稿和时间码，由 `tts.py` 生成 |

## 重新生成

```sh
./make_video.sh
```

环境：Python 3.13（Pillow、numpy）、ffmpeg、mcode-tools（语音合成，需要联网）。
语音按「音色、语速、文本」的哈希缓存在 `build/audio/`，所以只改一句旁白时只重新合成那一句。

## 检查排版

```sh
python3 render.py --still 12.5 40     # 导出指定时间点的画面到 build/stills/
python3 render.py --sheet 24          # 导出均匀抽帧的缩略图总览
python3 render.py --scene coverage    # 只渲染一个场景到 build/seg_<id>.mp4
```

## 改内容时注意

- 画面上的数字写在 `render.py` 的各个 `build_*` 函数里，来源是 `report/content/` 和 `data/derived/evidence_index.json`。改数字前先核对这两处。
- 旁白里的数字要和画面一致。字幕（`sub`）按行拆分，默认与旁白相同。
- 场景顺序、标题和页脚在 `storyboard.py` 的 `SCENES` 里；画面步骤在对应句子开始时触发。
