import win32gui, win32api, win32con, time

def click(x,y):
    win32api.SetCursorPos((x,y)); time.sleep(0.12)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0); time.sleep(0.08)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0); time.sleep(0.5)

best=[]
def cb(w,ctx):
    t=win32gui.GetWindowText(w)
    if win32gui.IsWindowVisible(w) and 'McgsPro组态环境' in t and win32gui.GetWindowRect(w)[2]>1000:
        best.append(w)
win32gui.EnumWindows(cb,None)
h=best[0]; win32gui.SetForegroundWindow(h); time.sleep(0.2)
click(110,24)   # 查看 menu
time.sleep(0.3)
click(115,118)  # 工具箱(T) menu item
time.sleep(0.8)
