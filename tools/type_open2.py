import win32gui,win32api,win32con,time,sys
path=sys.argv[1]
dlg=win32gui.FindWindow("#32770","打开")
if not dlg:
    # bring main front then ctrl+o
    print("no dialog, press ESC first")
    win32api.keybd_event(0x1B,0,0,0);win32api.keybd_event(0x1B,0,0,2);time.sleep(0.3)
    sys.exit(2)
edits=[]
def cb(w,ctx):
    if win32gui.GetClassName(w)=='Edit' and win32gui.GetWindowRect(w)[2]-win32gui.GetWindowRect(w)[0]>300:
        edits.append(w)
win32gui.EnumChildWindows(dlg,cb,None)
target=edits[-1] if edits else None
print("target",target)
# click dialog title to focus
r=win32gui.GetWindowRect(dlg)
win32api.SetCursorPos((r[0]+100,r[1]+10));win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0);time.sleep(0.2)
win32gui.SendMessage(target,win32con.WM_SETTEXT,0,path)
time.sleep(0.3)
win32api.keybd_event(0x0D,0,0,0);win32api.keybd_event(0x0D,0,0,2)
time.sleep(2.0)
print("done")
