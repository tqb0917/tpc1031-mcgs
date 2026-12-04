"""Open project: robust filename entry via keyboard typing."""
import win32gui,win32api,win32con,time,sys
path=sys.argv[1]
def findmain():
    best=[]
    def cb(w,ctx):
        t=win32gui.GetWindowText(w)
        if win32gui.IsWindowVisible(w) and 'McgsPro组态环境' in t and win32gui.GetWindowRect(w)[2]>1000:best.append(w)
    win32gui.EnumWindows(cb,None);return best[0] if best else None
h=findmain()
try: win32gui.SetForegroundWindow(h)
except: pass
time.sleep(0.3)
win32api.keybd_event(0x11,0,0,0);win32api.keybd_event(0x4F,0,0,0)
win32api.keybd_event(0x4F,0,0,2);win32api.keybd_event(0x11,0,0,2)
time.sleep(1.2)
dlg=win32gui.FindWindow("#32770","打开")
edits=[]
def cb(w,ctx):
    if win32gui.GetClassName(w)=='Edit':
        r=win32gui.GetWindowRect(w)
        if 690<=r[1]<=730:edits.append(w)
win32gui.EnumChildWindows(dlg,cb,None)
fn=edits[0]
r=win32gui.GetWindowRect(fn)
win32api.SetCursorPos(((r[0]+r[2])//2,(r[1]+r[3])//2))
win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0);time.sleep(0.2)
# clear with End then many backspaces
win32api.keybd_event(0x23,0,0,0);win32api.keybd_event(0x23,0,0,2)  # End
for _ in range(120):
    win32api.keybd_event(0x08,0,0,0);win32api.keybd_event(0x08,0,0,2)
time.sleep(0.2)
# type path using clipboard with proper focus
import win32clipboard
win32clipboard.OpenClipboard();win32clipboard.EmptyClipboard()
win32clipboard.SetClipboardData(win32clipboard.CF_UNICODETEXT,path);win32clipboard.CloseClipboard()
win32api.keybd_event(0x11,0,0,0);win32api.keybd_event(0x56,0,0,0)
win32api.keybd_event(0x56,0,0,2);win32api.keybd_event(0x11,0,0,2)
time.sleep(0.5)
print("edit text:",repr(win32gui.GetWindowText(fn)))
# press Enter
win32api.keybd_event(0x0D,0,0,0);win32api.keybd_event(0x0D,0,0,2)
time.sleep(2.5)
