"""Open project with precise filename edit handling."""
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
except: win32gui.ShowWindow(h,win32con.SW_RESTORE)
time.sleep(0.3)
# Ctrl+O
win32api.keybd_event(0x11,0,0,0);win32api.keybd_event(0x4F,0,0,0)
win32api.keybd_event(0x4F,0,0,2);win32api.keybd_event(0x11,0,0,2)
time.sleep(1.2)
dlg=win32gui.FindWindow("#32770","打开")
print("dlg",hex(dlg))
# file name edit = first ComboBoxEx32's child Edit at (832,702)
edits=[]
def cb(w,ctx):
    cls=win32gui.GetClassName(w)
    if cls=='Edit':
        r=win32gui.GetWindowRect(w)
        edits.append((w,r))
win32gui.EnumChildWindows(dlg,cb,None)
for w,r in edits:print("edit",hex(w),r)
# choose edit with y between 690 and 730 (file name row), not the search box at y277
fn=None
for w,r in edits:
    if 690<=r[1]<=730:fn=w;break
print("filename edit",hex(fn) if fn else None)
# click it, Ctrl+A, type
r=win32gui.GetWindowRect(fn)
win32api.SetCursorPos(((r[0]+r[2])//2,(r[1]+r[3])//2))
win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0);time.sleep(0.2)
win32api.keybd_event(0x11,0,0,0);win32api.keybd_event(0x41,0,0,0)
win32api.keybd_event(0x41,0,0,2);win32api.keybd_event(0x11,0,0,2);time.sleep(0.1)
# use clipboard paste
import win32clipboard
win32clipboard.OpenClipboard();win32clipboard.EmptyClipboard()
win32clipboard.SetClipboardData(win32clipboard.CF_UNICODETEXT,path)
win32clipboard.CloseClipboard()
win32api.keybd_event(0x11,0,0,0);win32api.keybd_event(0x56,0,0,0)
win32api.keybd_event(0x56,0,0,2);win32api.keybd_event(0x11,0,0,2)
time.sleep(0.5)
# verify text
buf=win32gui.GetWindowText(fn)
print("edit text now:",repr(buf))
# click 打开 button
btns=[]
def cb3(w,ctx):
    if win32gui.GetClassName(w)=='Button':btns.append((win32gui.GetWindowText(w),w))
win32gui.EnumChildWindows(dlg,cb3,None)
print("buttons",btns)
for txt,w in btns:
    if txt.startswith('打开'):
        rr=win32gui.GetWindowRect(w)
        win32api.SetCursorPos(((rr[0]+rr[2])//2,(rr[1]+rr[3])//2))
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);time.sleep(0.06)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0)
        break
time.sleep(2.5)
print("after open")
