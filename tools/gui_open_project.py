"""Open a project via MCGS Ctrl+O dialog."""
import win32gui,win32api,win32con,time,sys

def findmain():
    best=[]
    def cb(w,ctx):
        t=win32gui.GetWindowText(w)
        if win32gui.IsWindowVisible(w) and 'McgsPro组态环境' in t and win32gui.GetWindowRect(w)[2]>1000:
            best.append(w)
    win32gui.EnumWindows(cb,None)
    return best[0] if best else None

def click(x,y):
    win32api.SetCursorPos((x,y));time.sleep(0.1)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);time.sleep(0.06)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0);time.sleep(0.3)

h=findmain()
if not h: print("NO MAIN");sys.exit(1)
win32gui.SetForegroundWindow(h);time.sleep(0.3)
# Ctrl+O
win32api.keybd_event(0x11,0,0,0);win32api.keybd_event(0x4F,0,0,0)
win32api.keybd_event(0x4F,0,0,2);win32api.keybd_event(0x11,0,0,2)
time.sleep(1.2)
# enumerate dialogs
def cb(w,ctx):
    t=win32gui.GetWindowText(w);cls=win32gui.GetClassName(w)
    if win32gui.IsWindowVisible(w) and (t or cls in ('#32770',)):
        print(hex(w),cls,repr(t),win32gui.GetWindowRect(w))
win32gui.EnumWindows(cb,None)
