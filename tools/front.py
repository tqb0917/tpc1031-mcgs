import sys, time
import win32api, win32gui, win32con, win32process

h = int(sys.argv[1]) if len(sys.argv) > 1 else 527480
try:
    win32gui.ShowWindow(h, win32con.SW_RESTORE)
except Exception:
    pass
fg = win32gui.GetForegroundWindow()
# Minimize competing WorkBuddy windows so MCGS can receive input
import psutil
wb = []
for p in psutil.process_iter(['name', 'pid']):
    if p.info['name'] == 'WorkBuddy.exe':
        def collect(x, ctx):
            if win32gui.IsWindowVisible(x):
                pid = win32process.GetWindowThreadProcessId(x)[1]
                if pid == p.info['pid']:
                    wb.append(x)
        win32gui.EnumWindows(collect, None)
for w in wb:
    if w != h:
        win32gui.ShowWindow(w, win32con.SW_MINIMIZE)
t1 = win32process.GetWindowThreadProcessId(fg)[0]
t2 = win32process.GetWindowThreadProcessId(h)[0]
try:
    win32process.AttachThreadInput(t1, t2, True)
except Exception:
    pass
try:
    win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)
    win32gui.SetForegroundWindow(h)
    win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
except Exception as e:
    print("setfg error", e)
try:
    win32process.AttachThreadInput(t1, t2, False)
except Exception:
    pass
time.sleep(0.2)
print("foreground:", win32gui.GetWindowText(win32gui.GetForegroundWindow()))
