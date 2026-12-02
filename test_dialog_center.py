# -*- coding: utf-8 -*-
"""验证 _center_dialog 实际落点（真实窗口坐标回读）"""
import sys, types, importlib.machinery
import tkinter as tk

SRC = r"G:\小豆子资料库\脚本\AB对比\视频片段对比.pyw"
mod = importlib.machinery.SourceFileLoader("vcc2", SRC).load_module()

fails = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ("  " + detail if detail else ""))
    if not cond:
        fails.append(name)

root = tk.Tk()
root.geometry("900x600+300+200")
root.update_idletasks()
root.update()

dummy = types.SimpleNamespace(root=root)

# 场景1：普通位置，弹窗应居中于主窗口（用 Win32 外框坐标精确核对）
import ctypes
class RECT(ctypes.Structure):
    _fields_ = [("l", ctypes.c_long), ("t", ctypes.c_long),
                ("r", ctypes.c_long), ("b", ctypes.c_long)]
def frame_xy(win):
    win.update_idletasks()
    hwnd = ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()
    rc = RECT()
    ctypes.windll.user32.GetWindowRect(ctypes.c_void_p(hwnd), ctypes.byref(rc))
    return rc.l, rc.t

dlg = tk.Toplevel(root)
dlg.transient(root)
tk.Label(dlg, text="测试弹窗内容").pack(padx=40, pady=30)
mod.App._center_dialog(dummy, dlg)
dlg.update_idletasks()
dlg.update()
dw, dh = dlg.winfo_width(), dlg.winfo_height()
ex = root.winfo_rootx() + (root.winfo_width() - dw) // 2
ey = root.winfo_rooty() + (root.winfo_height() - dh) // 2
fx, fy = frame_xy(dlg)
check("centered on root", abs(fx - ex) <= 2 and abs(fy - ey) <= 2,
      "frame=(%d,%d) expect=(%d,%d)" % (fx, fy, ex, ey))
check("not at 0,0", fx > 50 and fy > 50)
dlg.destroy()

# 场景2：主窗口贴屏幕左上，弹窗也应在主窗口中心而不是(0,0)
root.geometry("900x600+0+0")
root.update()
dlg2 = tk.Toplevel(root)
dlg2.transient(root)
tk.Label(dlg2, text="测试弹窗内容2").pack(padx=40, pady=30)
mod.App._center_dialog(dummy, dlg2)
dlg2.update_idletasks()
dlg2.update()
check("root at 0,0 -> dialog centered", dlg2.winfo_rootx() > 100 and dlg2.winfo_rooty() > 100,
      "actual=(%d,%d)" % (dlg2.winfo_rootx(), dlg2.winfo_rooty()))
dlg2.destroy()
root.destroy()

print("----")
print("FAILS=%d" % len(fails))
sys.exit(1 if fails else 0)