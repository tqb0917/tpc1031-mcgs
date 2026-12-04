import win32gui, win32api, win32con, time
import win32com.client as wc
best=[]
def cb(w,ctx):
    t=win32gui.GetWindowText(w)
    if win32gui.IsWindowVisible(w) and 'McgsPro组态环境' in t and win32gui.GetWindowRect(w)[2]>1000:
        best.append(w)
win32gui.EnumWindows(cb,None)
h=best[0]
win32gui.SetForegroundWindow(h); time.sleep(0.2)
# press ESC to close menu
win32api.keybd_event(0x1B,0,0,0); win32api.keybd_event(0x1B,0,0,2); time.sleep(0.2)
# Ctrl+7
win32api.keybd_event(0x11,0,0,0); win32api.keybd_event(0x37,0,0,0)
win32api.keybd_event(0x37,0,0,2); win32api.keybd_event(0x11,0,0,2)
time.sleep(0.8)
# enumerate child windows (toolbox likely a dock panel)
def c2(w,ctx):
    t=win32gui.GetWindowText(w); cls=win32gui.GetClassName(w); r=win32gui.GetWindowRect(w)
    if win32gui.IsWindowVisible(w) and (t or 'Tool' in cls or 'Afx' in cls):
        print("  %-10s %-24s %-20s %s"%(hex(w),cls,repr(t)[:20],r))
win32gui.EnumChildWindows(h,c2,None)
