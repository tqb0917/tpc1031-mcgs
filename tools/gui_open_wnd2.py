import win32gui, win32api, win32con, time, sys

def click(x,y):
    win32api.SetCursorPos((x,y)); time.sleep(0.12)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0); time.sleep(0.08)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0); time.sleep(0.35)

idx=int(sys.argv[1]) if len(sys.argv)>1 else 1
# workbench: window icons first row y~248, col spacing ~47, starting x~372
col=idx%6; row=idx//6
x=372+col*47; y=248+row*40
print("select window",idx,"at",x,y)
click(x,y)
time.sleep(0.3)
print("click 动画组态 button")
click(605,248)   # 动画组态 button on right side of workbench
time.sleep(1.2)
def cb(w,ctx):
    t=win32gui.GetWindowText(w)
    if win32gui.IsWindowVisible(w) and t and ('窗口' in t or '组态' in t or 'Mcgs' in t):
        print(hex(w),repr(t),win32gui.GetWindowRect(w))
win32gui.EnumWindows(cb,None)
