"""Close current project via File menu -> close, or 文件->退出."""
import win32gui,win32api,win32con,time
def findmain():
    best=[]
    def cb(w,ctx):
        t=win32gui.GetWindowText(w)
        if win32gui.IsWindowVisible(w) and 'McgsPro组态环境' in t and win32gui.GetWindowRect(w)[2]>1000:best.append(w)
    win32gui.EnumWindows(cb,None);return best[0] if best else None
h=findmain()
try:win32gui.SetForegroundWindow(h)
except:pass
time.sleep(0.2)
# Alt+F4 closes whole app (we can relaunch with shell open)
win32api.keybd_event(0x12,0,0,0);win32api.keybd_event(0x73,0,0,0)  # Alt+F4
win32api.keybd_event(0x73,0,0,2);win32api.keybd_event(0x12,0,0,2)
time.sleep(1.5)
def cb(w,ctx):
    if win32gui.IsWindowVisible(w):
        t=win32gui.GetWindowText(w)
        if t and ('McgsPro' in t or t in('保存','退出')):print(hex(w),repr(t))
win32gui.EnumWindows(cb,None)
