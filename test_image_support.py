# -*- coding: utf-8 -*-
"""视频片段对比 图片支持 无界面自测"""
import os, sys, types, tempfile
import importlib.machinery
import numpy as np
import cv2
from PIL import Image

SRC = r"G:\小豆子资料库\脚本\AB对比\视频片段对比.pyw"
mod = importlib.machinery.SourceFileLoader("vcc", SRC).load_module()

d = tempfile.mkdtemp(prefix="vcc_test_")
pa = os.path.join(d, u"测试红图.png")
pb = os.path.join(d, u"测试蓝图.jpg")
pt = os.path.join(d, u"灰度16bit.tif")
pv = os.path.join(d, u"测试视频.mp4")

Image.fromarray(np.full((360, 640, 3), (200, 30, 30), np.uint8)).save(pa)
Image.fromarray(np.full((360, 640, 3), (30, 30, 200), np.uint8)).save(pb)
Image.fromarray(np.full((360, 640), 30000, np.uint16)).save(pt)

fails = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)

# 1. ImageClip 基本接口
a = mod.ImageClip(pa)
check("png size", (a.w, a.h) == (640, 360))
check("png default duration 10s", abs(a.duration - 10.0) < 1e-6)
check("png total frames", a.total == 250)
check("frame_at(0)", a.frame_at(0) is not None and a.frame_at(0).shape == (360, 640, 3))
check("frame_at(5.5) static", a.frame_at(5.5) is a.frame)
check("frame_at(10) in range", a.frame_at(10.0) is not None)
check("frame_at(11) out of range", a.frame_at(11.0) is None)
check("frame_at(-1) out of range", a.frame_at(-1.0) is None)
check("BGR order", tuple(int(x) for x in a.frame_at(0)[0, 0]) == (30, 30, 200))  # RGB(200,30,30)->BGR
th = a.thumb(26)
check("thumb", th is not None and th.size[1] == 26)
check("is_image flag", a.is_image and not mod.Clip.is_image)

b = mod.ImageClip(pb)
t16 = mod.ImageClip(pt)
check("chinese-path jpg", b.frame_at(0) is not None)
check("16bit tif decode", t16.frame_at(0) is not None and t16.frame_at(0).dtype == np.uint8)

# 2. set_duration
a.set_duration(30.0)
check("set_duration 30", abs(a.duration - 30.0) < 1e-6 and a.total == 750)
check("frame_at(29) after extend", a.frame_at(29.0) is not None)

# 3. compose 四模式：图vs图
for mode in ("wipe", "overlay", "diff", "side"):
    img = mod.compose(a.frame_at(0), b.frame_at(0), mode, 0.5, 0.5, 960, 540)
    check("compose img-img " + mode, img.shape == (540, 960, 3))

# 4. 真视频 + 图片混比
vw = cv2.VideoWriter(pv, cv2.VideoWriter_fourcc(*"mp4v"), 25.0, (640, 360))
for i in range(75):  # 3 秒
    vw.write(np.full((360, 640, 3), i * 3 % 255, np.uint8))
vw.release()
v = mod.Clip(pv)
check("video opened", abs(v.duration - 3.0) < 0.2)
img = mod.compose(v.frame_at(1.0), b.frame_at(1.0), "wipe", 0.5, 0.5, 960, 540)
check("compose video-img", img.shape == (540, 960, 3))

# 5. 时长同步逻辑（不起 GUI，直接调用方法）
dummy = types.SimpleNamespace(a=mod.ImageClip(pa), b=v)
mod.App._sync_image_duration(dummy)
check("image follows video duration", abs(dummy.a.duration - v.duration) < 1e-6)
dummy2 = types.SimpleNamespace(a=v, b=mod.ImageClip(pb))
mod.App._sync_image_duration(dummy2)
check("video first, image second", abs(dummy2.b.duration - v.duration) < 1e-6)
dummy3 = types.SimpleNamespace(a=mod.ImageClip(pa), b=mod.ImageClip(pb))
mod.App._sync_image_duration(dummy3)
check("img-img keeps 10s", abs(dummy3.a.duration - 10.0) < 1e-6)

# 6. 拖放扩展名过滤
ok_ext = mod.App.VID_EXT + mod.App.IMG_EXT
check("drop accepts png", os.path.splitext("x.PNG")[1].lower() in ok_ext)
check("drop accepts mp4", ".mp4" in ok_ext)
check("drop rejects txt", ".txt" not in ok_ext)

v.close(); a.close(); b.close()
print("----")
print("FAILS=%d" % len(fails))
sys.exit(1 if fails else 0)