#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
拼接多段 MP4 + 烧录分段字幕 + 抽帧核验。
把踩过的坑固化：用列表文件（非进程替换）、ASCII 临时路径、h264_mf 软编码、Pillow 透明 PNG 字幕。

用法（改各路径常量后直接跑）：
    python assemble.py

依赖：Pillow（本机用 D:/WorkBuddy-Output/pet-env/Scripts/python.exe）
      剪映自带 ffmpeg（自动探测 D:/JianyingPro/*/ffmpeg.exe）
"""

import os
import sys
import glob
import shutil
import subprocess

# ============ 配置区（每次按实际改） ============
CLIPS = [
    "D:/WorkBuddy-Output/抖音内容工作流/05_成片/镜头01.mp4",
    "D:/WorkBuddy-Output/抖音内容工作流/03_素材/镜头02/clip.mp4",
    "D:/WorkBuddy-Output/抖音内容工作流/03_素材/镜头03/clip.mp4",
]
# 三段字幕：(主标题, 副标题, 起始秒, 结束秒)
SUBS = [
    ("别背入射角等于反射角", "先看这只手电筒", 0, 10),
    ("先看光怎么走", "入射角 = 反射角", 10, 20),
    ("先看见，再记住", "个人观察，仅供参考。", 20, 31),
]
TMP = "D:/WorkBuddy-Output/_assemble_tmp"
OUT = "D:/WorkBuddy-Output/抖音内容工作流/05_成片/final.mp4"
FONT = "C:/Windows/Fonts/msyhbd.ttc"
W, H = 768, 1344
CHECK_AT = [5, 15, 25]
# ================================================


def find_ffmpeg():
    hits = sorted(glob.glob("D:/JianyingPro/*/ffmpeg.exe"))
    if not hits:
        sys.exit("ERROR: 未找到剪映自带 ffmpeg，先 Glob 探测实际路径。")
    return hits[-1]


def run(cmd):
    print("RUN:", " ".join(cmd[:6]), "...")
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        print(r.stdout.decode("utf-8", "replace")[-2000:])
        sys.exit("ERROR: ffmpeg 执行失败")
    return r


def prepare_clips(ffmpeg):
    os.makedirs(TMP, exist_ok=True)
    lines = []
    for i, src in enumerate(CLIPS):
        if not os.path.exists(src):
            sys.exit("ERROR: 素材不存在: " + src)
        dst = os.path.join(TMP, "%d.mp4" % (i + 1))
        shutil.copyfile(src, dst)          # ASCII 路径，避开中文路径坑
        lines.append("file '%d.mp4'\n" % (i + 1))
    with open(os.path.join(TMP, "list.txt"), "w", encoding="utf-8") as f:
        f.writelines(lines)                 # 落盘列表，不用进程替换
    merged = os.path.join(TMP, "merged.mp4")
    run([ffmpeg, "-y", "-f", "concat", "-safe", "0",
         "-i", os.path.join(TMP, "list.txt"), "-c", "copy", merged])
    return merged


def make_sub_pngs():
    from PIL import Image, ImageDraw, ImageFont
    paths = []
    for i, (main, sub, t0, t1) in enumerate(SUBS):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        f1 = ImageFont.truetype(FONT, 52)
        f2 = ImageFont.truetype(FONT, 32)
        d.rounded_rectangle([40, H - 300, W - 40, H - 150],
                            radius=20, fill=(0, 0, 0, 150))
        b1 = d.textbbox((0, 0), main, font=f1)
        b2 = d.textbbox((0, 0), sub, font=f2)
        d.text(((W - (b1[2] - b1[0])) // 2, H - 275), main,
               font=f1, fill=(255, 255, 255, 255),
               stroke_width=2, stroke_fill=(0, 0, 0, 255))
        d.text(((W - (b2[2] - b2[0])) // 2, H - 205), sub,
               font=f2, fill=(255, 214, 102, 255))
        p = os.path.join(TMP, "sub%d.png" % i)
        im.save(p)
        paths.append(p)
    return paths


def burn_subs(ffmpeg, merged, sub_paths):
    inputs = [merged]
    for p in sub_paths:
        inputs += ["-i", p]
    fc = []
    prev = "0:v"
    for i, (_, _, t0, t1) in enumerate(SUBS):
        tag = "v%d" % (i + 1)
        fc.append("[%s][%d:v]overlay=0:0:enable='between(t,%d,%d)'[%s]"
                  % (prev, i + 1, t0, t1, tag))
        prev = tag
    cmd = [ffmpeg, "-y"] + inputs + [
        "-filter_complex", ";".join(fc),
        "-map", "[%s]" % prev, "-map", "0:a",
        "-c:a", "copy", "-c:v", "h264_mf", "-b:v", "2M",
        "-pix_fmt", "yuv420p", OUT,
    ]
    run(cmd)


def verify(ffmpeg):
    if not os.path.exists(OUT):
        sys.exit("ERROR: 输出文件未生成")
    size = os.path.getsize(OUT)
    with open(OUT, "rb") as f:
        head = f.read(16)
    print("OUTPUT: %.2f MB, ftyp=%s" % (size / 1048576.0, head[4:8] == b"ftyp"))
    for t in CHECK_AT:
        p = os.path.join(TMP, "check_%d.png" % t)
        run([ffmpeg, "-y", "-ss", str(t), "-i", OUT,
             "-frames:v", "1", "-update", "1", p])
        print("frame@%ds: %d B" % (t, os.path.getsize(p)))
    print("核验帧在:", TMP, "—— 用 ViewImage 目视确认字幕与画面")


def main():
    ffmpeg = find_ffmpeg()
    print("ffmpeg:", ffmpeg)
    merged = prepare_clips(ffmpeg)
    sub_paths = make_sub_pngs()
    burn_subs(ffmpeg, merged, sub_paths)
    verify(ffmpeg)
    print("DONE:", OUT)


if __name__ == "__main__":
    main()
