import win32gui,win32api,win32con,time,sys
path=sys.argv[1]
# find 打开 dialog and its file name edit (ComboBoxEx32/Edit)
dlg=win32gui.FindWindow("#32770","打开")
print("dlg",hex(dlg))
edits=[]
def cb(w,ctx):
    cls=win32gui.GetClassName(w);t=win32gui.GetWindowText(w)
    if cls in ('Edit','ComboBox','ComboBoxEx32'):
        edits.append((w,cls,t,win32gui.GetWindowRect(w)))
win32gui.EnumChildWindows(dlg,cb,None)
for e in edits:print(e)
# type path via Ctrl+A in the filename edit (usually class Edit inside ComboBoxEx32)
target=None
for w,cls,t,r in edits:
    if cls=='Edit' and r[2]-r[0]>200:
        target=w;break
if not target: target=edits[0][0]
win32gui.SetForegroundWindow(dlg);time.sleep(0.2)
win32gui.SendMessage(target,win32con.WM_SETTEXT,0,path)
time.sleep(0.3)
win32api.keybd_event(0x0D,0,0,0);win32api.keybd_event(0x0D,0,0,2)
time.sleep(2.0)
print("typed and entered")
