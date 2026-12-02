# -*- coding: utf-8 -*-
"""用真实 App.ask_slot 复现替换弹窗位置（Win32 外框坐标回读）"""
import sys, ctypes, importlib.machinery, tkinter as tk

SRC = r"G:\小豆子资料库\脚本\AB对比\视频片段对比.pyw"
mod = importlib.machinery.SourceFileLoader("vcc5", SRC).load_module()

class RECT(ctypes.Structure):
    _fields_ = [("l", ctypes.c_long), ("t", ctypes.c_long),
                ("r", ctypes.c_long), ("b", ctypes.c_long)]

def frame_rect(win):
    hwnd = ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()
    rc = RECT()
    ctypes.windll.user32.GetWindowRect(ctypes.c_void_p(hwnd), ctypes.byref(rc))
    return rc.l, rc.t, rc.r - rc.l, rc.b - rc.t

app = mod.App(tk.Tk())
app.root.geometry("1200x800+400+200")
app.root.deiconify()
app.root.update_idletasks()
app.root.update()
rootx, rooty = app.root.winfo_rootx(), app.root.winfo_rooty()
print("root client=（%d,%d） size=%dx%d" % (rootx, rooty, app.root.winfo_width(), app.root.winfo_height()))

result = {}

def inspect():
    tops = [w for w in app.root.winfo_children() if isinstance(w, tk.Toplevel)]
    print("toplevels=%d" % len(tops))
    for w in tops:
        w.update_idletasks()
        fr = frame_rect(w)
        print("DIALOG frame=(%d,%d) size=%dx%d title=%r" % (fr + (w.title(),)))
        result["rect"] = fr
        result["req"] = (w.winfo_reqwidth(), w.winfo_reqheight())
    for w in tops:
        w.destroy()

app.root.after(1200, inspect)
ans = app.ask_slot(r"C:\some\third\clip.mp4")
print("ask_slot returned:", ans)

rect = result.get("rect")
rw, rh = result.get("req", (0, 0))
# 用外框对齐外框：主窗口外框中心 = 弹窗外框中心
root_frame = frame_rect(app.root)
root_cx = root_frame[0] + root_frame[2] // 2
root_cy = root_frame[1] + root_frame[3] // 2
if rect:
    cx = rect[0] + rect[2] // 2
    cy = rect[1] + rect[3] // 2
else:
    cx = cy = -9999
print("EXPECT center=(%d,%d)  ACTUAL center=(%d,%d)" % (root_cx, root_cy, cx, cy))
ok = rect is not None and abs(cx - root_cx) <= 4 and abs(cy - root_cy) <= 4
print("CENTERED=%s" % ok)
app.root.destroy()
sys.exit(0 if ok else 1)