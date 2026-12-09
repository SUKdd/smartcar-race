# -*- coding: utf-8 -*-
"""QQ 客户端坐标操作小工具：click / dclick / paste / key / shot。"""
import ctypes
import sys
import time

import win32api
import win32clipboard
import win32con
import win32gui
from PIL import ImageGrab

ctypes.windll.shcore.SetProcessDpiAwareness(2)
HWND = 2231294


def focus():
    fg = ctypes.windll.user32.GetForegroundWindow()
    t1 = ctypes.windll.user32.GetWindowThreadProcessId(fg, None)
    t2 = ctypes.windll.kernel32.GetCurrentThreadId()
    ctypes.windll.user32.AttachThreadInput(t2, t1, True)
    ctypes.windll.user32.SetForegroundWindow(HWND)
    ctypes.windll.user32.AttachThreadInput(t2, t1, False)
    time.sleep(0.35)


def click(x, y, double=False):
    focus()
    win32api.SetCursorPos((int(x), int(y)))
    time.sleep(0.15)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
    time.sleep(0.05)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
    if double:
        time.sleep(0.08)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        time.sleep(0.05)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
    time.sleep(0.35)


def set_clip(text):
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardText(text, win32clipboard.CF_UNICODETEXT)
    win32clipboard.CloseClipboard()


def key(vk, ctrl=False, shift=False):
    if ctrl:
        win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
    if shift:
        win32api.keybd_event(win32con.VK_SHIFT, 0, 0, 0)
    win32api.keybd_event(vk, 0, 0, 0)
    time.sleep(0.03)
    win32api.keybd_event(vk, 0, win32con.KEYEVENTF_KEYUP, 0)
    if shift:
        win32api.keybd_event(win32con.VK_SHIFT, 0, win32con.KEYEVENTF_KEYUP, 0)
    if ctrl:
        win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
    time.sleep(0.2)


def paste(text):
    set_clip(text)
    time.sleep(0.15)
    key(ord('V'), ctrl=True)
    time.sleep(0.5)


def shot(name, box=None):
    im = ImageGrab.grab(bbox=box) if box else ImageGrab.grab()
    p = 'C:/Users/SKDD.I5-14600KF-SKDD/AppData/Local/Temp/%s.png' % name
    im.save(p)
    print('shot', p, im.size)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'click':
        click(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == 'dclick':
        click(int(sys.argv[2]), int(sys.argv[3]), double=True)
    elif cmd == 'paste':
        paste(sys.argv[2])
    elif cmd == 'key':
        key(int(sys.argv[2], 0))
    elif cmd == 'shot':
        box = None
        if len(sys.argv) >= 7:
            box = tuple(int(v) for v in sys.argv[3:7])
        shot(sys.argv[2], box)
