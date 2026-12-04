import win32gui, win32api, win32con, time

hmain=win32gui.FindWindow(None,'McgsPro组态环境')
print("main",hex(hmain),win32gui.GetWindowRect(hmain))
# enumerate all child windows with class+text+rect
def cb(w,ctx):
    t=win32gui.GetWindowText(w); cls=win32gui.GetClassName(w)
    r=win32gui.GetWindowRect(w)
    if t or cls in ('Button','AfxWnd40','AfxFrameOrView42u','MDIClient'):
        print("  %-10s %-24s %-22s %s"%(hex(w),cls,repr(t)[:22],r))
win32gui.EnumChildWindows(hmain,cb,None)
