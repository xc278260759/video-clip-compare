# -*- coding: utf-8 -*-
"""图片序列支持回归：编号识别、连续段、帧率、App 加载。"""
import importlib.util
import os
import shutil
import sys
import tempfile
import tkinter as tk

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PYW = os.path.join(HERE, "视频片段对比.pyw")


def load_mod():
    spec = importlib.util.spec_from_file_location("vc", PYW)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    m = load_mod()
    tmp = tempfile.mkdtemp(prefix="vc_seq_")
    fails = 0

    def check(name, cond):
        nonlocal fails
        print(("PASS " if cond else "FAIL ") + name)
        if not cond:
            fails += 1

    try:
        for i in range(1, 11):
            cv2.imwrite(os.path.join(tmp, "shot.%04d.png" % i),
                        np.full((120, 160, 3), i * 10, np.uint8))
        cv2.imwrite(os.path.join(tmp, "single.png"), np.zeros((100, 100, 3), np.uint8))

        frames = m.find_sequence(os.path.join(tmp, "shot.0005.png"))
        check("选中帧识别整条序列", len(frames) == 10 and frames[0].endswith("shot.0001.png"))
        check("文件夹识别序列", len(m.find_sequence(tmp)) == 10)
        check("无编号单图不误判", m.find_sequence(os.path.join(tmp, "single.png")) == [])

        clip = m.SequenceClip(frames)
        check("总帧数", clip.total == 10)
        check("默认25帧时长", abs(clip.duration - 0.4) < 1e-6)
        check("取首帧", int(clip.frame_at(0).mean()) == 10)
        check("取末帧", int(clip.frame_at(0.36).mean()) == 100)
        check("越界尾部留一帧容差", clip.frame_at(0.46) is None)
        clip.set_fps(30)
        check("改帧率重算时长", abs(clip.duration - 10.0 / 30) < 1e-6)

        root = tk.Tk()
        root.withdraw()
        app = m.App(root)
        app.load("a", tmp)
        check("App 文件夹加载为序列", getattr(app.a, "is_sequence", False) and app.a.total == 10)
        app.load("b", os.path.join(tmp, "single.png"))
        check("序列+单图仍是两条独立轨", app.a.total == 10 and app.b.is_image)
        app.on_seq_fps("30")
        check("工具栏帧率作用于序列", abs(app.a.duration - 10.0 / 30) < 1e-6)
        app.view_w, app.view_h = 640, 360
        app.render()
        check("序列可渲染", app.photo is not None)
        app.on_close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("----")
    print("FAILS=%d" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
