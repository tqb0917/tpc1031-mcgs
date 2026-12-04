import win32gui, win32api, win32con, time, sys

def click(x,y,double=False):
    win32api.SetCursorPos((x,y)); time.sleep(0.1)
    for _ in range(2 if double else 1):
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0); time.sleep(0.05)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0); time.sleep(0.08)
    time.sleep(0.3)

# Workbench window is at approx (335,190)-(680,360); 窗口1 icon at (400,270)
idx=int(sys.argv[1]) if len(sys.argv)>1 else 1
col=idx%6; row=idx//6
x=400+col*60; y=270+row*40
print("dblclick window",idx,"at",x,y)
click(x,y,double=True)
time.sleep(1.0)
# list windows
def cb(w,ctx):
    t=win32gui.GetWindowText(w)
    if win32gui.IsWindowVisible(w) and t and ('窗口' in t or '组态' in t or 'Mcgs' in t):
        print(hex(w),repr(t),win32gui.GetWindowRect(w))
win32gui.EnumWindows(cb,None)
