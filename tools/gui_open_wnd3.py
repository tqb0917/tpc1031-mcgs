import win32gui, win32api, win32con, time, sys

def click(x,y,double=False):
    win32api.SetCursorPos((x,y)); time.sleep(0.12)
    n=2 if double else 1
    for _ in range(n):
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0); time.sleep(0.06)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0); time.sleep(0.09)
    time.sleep(0.4)

# bring main to front
h=win32gui.FindWindow(None,'McgsPro组态环境')
win32gui.SetForegroundWindow(h); time.sleep(0.3)
idx=int(sys.argv[1]) if len(sys.argv)>1 else 1
# workbench content area (660,396)-(1260,696); icons grid start ~ (700,450), spacing 95x62? from scaled image icons row1 y~470, row2 y~530
col=idx%6; row=idx//6
x=712+col*95; y=472+row*62
print("select window",idx,"at",x,y)
click(x,y)
time.sleep(0.3)
print("click 动画组态 button at (1196,495)")
click(1196,495)
time.sleep(1.5)
def cb(w,ctx):
    t=win32gui.GetWindowText(w)
    if win32gui.IsWindowVisible(w) and t and ('窗口' in t or '组态' in t or 'Mcgs' in t):
        print(hex(w),repr(t),win32gui.GetWindowRect(w))
win32gui.EnumWindows(cb,None)
