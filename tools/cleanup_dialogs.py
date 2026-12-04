import win32gui,win32api,win32con,time
def listw():
    out=[]
    def cb(w,ctx):
        if win32gui.IsWindowVisible(w):
            t=win32gui.GetWindowText(w); cls=win32gui.GetClassName(w)
            if t in ('打开','文件无效') or cls=='#32770':
                out.append((w,t,cls))
    win32gui.EnumWindows(cb,None);return out
for _ in range(8):
    ws=listw()
    if not ws:break
    for w,t,cls in ws:
        # click 确定/取消 button, else WM_CLOSE
        btns=[]
        def cb2(c,ctx):
            if win32gui.GetClassName(c)=='Button': btns.append((win32gui.GetWindowText(c),c))
        win32gui.EnumChildWindows(w,cb2,None)
        target=None
        for txt,c in btns:
            if txt in ('确定','取消','关闭'):target=c;break
        if target:
            r=win32gui.GetWindowRect(target)
            win32api.SetCursorPos(((r[0]+r[2])//2,(r[1]+r[3])//2))
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);time.sleep(0.05)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0)
        else:
            win32gui.PostMessage(w,win32con.WM_CLOSE,0,0)
        time.sleep(0.4)
print("remaining",[(t) for w,t,c in listw()])
