# 本机工具链实测（2026-12-08 实跑验证）

> 这一页记的是"踩过的坑 + 真能跑的命令"，让下次不用重新试错。
> 涉及路径按本机实际；换机器时先重探。

---

## 一、图像/视频生成工具（实测能力）

### ImageGen（文生图 / 图生图）
- 调用方式：ToolSearch 加载 schema → DeferExecuteTool 执行。
- 文生图：给 `prompt`，配 `size: "1024x1536"`（竖屏 9:16）、`quality: "high"`、`output_dir`。
- 图生图：传 `image1`（可再加 image2/image3），配 `input_fidelity` 控制贴合度。
- **成本**：单张约 5–10 积分；生成前必须告知用户。
- 实跑：模板 A 四段式提示词一次出照片级静帧（木纹/拉丝/镜面倒影/浮尘齐全）。

### VideoGen（文生视频 / 图生视频）
- **关键参数 `image`**：传首帧图即走图生视频（返回 `mode: "image-to-video"`）；不传则纯文生视频。
- 其他：`prompt`、`seconds`（实测 5 秒→输出 5.17 秒）、`aspect_ratio: "9:16"`、`output_dir`。
- **成本**：5 秒约 50–100 积分；生成前必须告知用户。
- 实跑：静帧作首帧 + 模板 B 提示词 → 质感完整继承，无崩坏。

---

## 二、剪映自带 ffmpeg（拼接 + 烧字幕）

- **路径**：`D:/JianyingPro/5.5.0.11332/ffmpeg.exe`（版本号可能随升级变，先用 Glob 探 `**/ffmpeg.exe`）。
- **不在 PATH**，必须用完整路径调用。
- **能力**：有 `concat` demuxer、有 `overlay` 滤镜、有软件编码器 `h264_mf`（Windows MediaFoundation，抖音兼容）。
- **没有**：`drawtext` / `subtitles` 滤镜 → 烧字幕只能用 Pillow 生成透明 PNG 再 overlay。
- **显卡编码 `h264_nvenc` 实测不可用**（无 N 卡驱动）→ 一律用 `h264_mf` + `-b:v 2M` + `-pix_fmt yuv420p`。

### 拼接三镜头（用列表文件，别用进程替换）
先复制素材到 ASCII 临时路径，写 `list.txt`：
```
file '1.mp4'
file '2.mp4'
file '3.mp4'
```
命令：
```bash
ffmpeg -y -f concat -safe 0 -i list.txt -c copy merged.mp4
```
> 坑：Bash 的进程替换 `<(printf ...)` 在本机失效（无 `/proc/fd`），concat 读不到 → 必须落盘列表文件。
> 坑：中文路径 + 进程替换双重坑 → 素材先复制到 ASCII 临时目录。

### 烧字幕（Pillow 透明 PNG + overlay）
用 Pillow 生成整幅透明 PNG（画布同视频尺寸，字幕画在底部），字体用 `C:/Windows/Fonts/msyhbd.ttc`，三段字幕对应三个时间段。
```bash
ffmpeg -y -i merged.mp4 -i sub0.png -i sub1.png -i sub2.png \
  -filter_complex "[0:v][1:v]overlay=0:0:enable='between(t,0,10)'[v1];[v1][2:v]overlay=0:0:enable='between(t,10,20)'[v2];[v2][3:v]overlay=0:0:enable='between(t,20,31)'[v]" \
  -map "[v]" -map 0:a -c:a copy -c:v h264_mf -b:v 2M -pix_fmt yuv420p final.mp4
```
> 完整可复用脚本见 `scripts/assemble.py`。

### 抽帧核验
```bash
ffmpeg -y -ss 5 -i final.mp4 -frames:v 1 -update 1 frame.png
```
抽开头/中间/结尾三帧，拼成一张对比图（Pillow），用 ViewImage 目视核验字幕与画面。

---

## 三、验证方法（必做，别省）

1. **文件真实性**：`fs.statSync` 看大小 + 读前 8 字节确认 `ftyp`（MP4）/ `MZ`（exe）。
2. **时长**：找 `mvhd` box，读 timescale/duration 算秒数。
3. **画质**：抽帧 → ViewImage 目视；新老两版并排对比最有说服力。
4. **每装必验**：软件/脚本装完做"完整性 + 可用性"双验证，报告写清"验了什么、结论是什么"。

---

## 四、本机环境坑（通用）

- Python：用 `D:/WorkBuddy-Output/pet-env/Scripts/python.exe`（含 Pillow），不要依赖系统 python。
- node：`C:/Users/cheng/.workbuddy/binaries/node/versions/22.22.2-6/node.exe`（22.22.2-3 路径不存在）。
- PowerShell stdout 常被吞 → 安装/命令输出写到文件再 Read 回读。
- 中文路径在 Pillow 脚本里硬编码为 raw 字符串，别靠 argv 传。
- 临时中间产物移到 `D:/WB-Archive-<日期>/` 隔离区，不直接 rm。
- 文件输出默认 `D:/WorkBuddy-Output/`；脚本只用纯 ASCII 引号（语法引号），中文正文随意。
