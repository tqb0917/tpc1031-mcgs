import win32gui, win32api, win32con, time, sys

def click(x,y):
    win32api.SetCursorPos((x,y)); time.sleep(0.12)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0); time.sleep(0.08)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0); time.sleep(0.4)

best=[]
def cb(w,ctx):
    t=win32gui.GetWindowText(w)
    if win32gui.IsWindowVisible(w) and 'McgsPro组态环境' in t and win32gui.GetWindowRect(w)[2]>1000:
        best.append(w)
win32gui.EnumWindows(cb,None)
h=best[0]
print("main",hex(h),win32gui.GetWindowText(h))
win32gui.SetForegroundWindow(h); time.sleep(0.2)
mx=int(sys.argv[1]) if len(sys.argv)>1 else 110
click(mx,24)
time.sleep(0.4)
