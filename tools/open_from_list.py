"""Open project by navigating folder in dialog and double-clicking file in list."""
import win32gui,win32api,win32con,time,sys
filename=sys.argv[1]  # e.g. testdisp.MCP
def findmain():
    best=[]
    def cb(w,ctx):
        t=win32gui.GetWindowText(w)
        if win32gui.IsWindowVisible(w) and 'McgsPro组态环境' in t and win32gui.GetWindowRect(w)[2]>1000:best.append(w)
    win32gui.EnumWindows(cb,None);return best[0] if best else None
h=findmain()
try: win32gui.SetForegroundWindow(h)
except: pass
time.sleep(0.2)
win32api.keybd_event(0x11,0,0,0);win32api.keybd_event(0x4F,0,0,0)
win32api.keybd_event(0x4F,0,0,2);win32api.keybd_event(0x11,0,0,2)
time.sleep(1.2)
dlg=win32gui.FindWindow("#32770","打开")
print("dlg",hex(dlg))
# Alt+D to focus address bar, type folder
win32api.keybd_event(0x12,0,0,0);win32api.keybd_event(0x44,0,0,0)
win32api.keybd_event(0x44,0,0,2);win32api.keybd_event(0x12,0,0,2);time.sleep(0.3)
import win32clipboard
win32clipboard.OpenClipboard();win32clipboard.EmptyClipboard()
win32clipboard.SetClipboardData(win32clipboard.CF_UNICODETEXT,"D://McgsPro//Work")
win32clipboard.CloseClipboard()
win32api.keybd_event(0x11,0,0,0);win32api.keybd_event(0x56,0,0,0)
win32api.keybd_event(0x56,0,0,2);win32api.keybd_event(0x11,0,0,2);time.sleep(0.4)
win32api.keybd_event(0x0D,0,0,0);win32api.keybd_event(0x0D,0,0,2);time.sleep(1.0)
# now find file in list (SysListView32) via keyboard: type filename
win32api.keybd_event(0x09,0,0,0);win32api.keybd_event(0x09,0,0,2)  # tab to file list
time.sleep(0.2)
# Use find: press 't' to jump to items starting with t
for ch in filename[:3].lower():
    vk=ord(ch.upper())
    win32api.keybd_event(vk,0,0,0);win32api.keybd_event(vk,0,0,2);time.sleep(0.15)
time.sleep(0.3)
