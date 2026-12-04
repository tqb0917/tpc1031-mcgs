import win32gui,win32api,win32con,time,commctrl
h=0x1e0390
# select item 1
state=bytes([3,0,0,0, 3,0,0,0])  # mask=3 state=3
win32gui.SendMessage(h,commctrl.LVM_SETITEMSTATE,1,state)
time.sleep(0.3)
def findmain():
    best=[]
    def cb(w,ctx):
        t=win32gui.GetWindowText(w)
        if win32gui.IsWindowVisible(w) and 'McgsPro组态环境' in t and win32gui.GetWindowRect(w)[2]>1000:best.append(w)
    win32gui.EnumWindows(cb,None);return best[0] if best else None
m=findmain()
btn=win32gui.FindWindowEx(m,None,'Button','动画组态')
r=win32gui.GetWindowRect(btn)
win32api.SetCursorPos(((r[0]+r[2])//2,(r[1]+r[3])//2))
win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);time.sleep(0.06)
win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0)
time.sleep(1.5)
def cb(w,ctx):
    t=win32gui.GetWindowText(w)
    if win32gui.IsWindowVisible(w) and 'McgsPro' in t:print("title",repr(t))
win32gui.EnumWindows(cb,None)
