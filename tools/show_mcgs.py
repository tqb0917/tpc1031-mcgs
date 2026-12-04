import win32gui, win32con, win32process, psutil, time
# minimize WorkBuddy windows
for p in psutil.process_iter(['name','pid']):
    if p.info['name']=='WorkBuddy.exe':
        def cb(w,ctx):
            if win32gui.IsWindowVisible(w) and win32process.GetWindowThreadProcessId(w)[1]==p.info['pid']:
                win32gui.ShowWindow(w,win32con.SW_MINIMIZE)
        win32gui.EnumWindows(cb,None)
# list MCGS windows
def cb2(w,ctx):
    t=win32gui.GetWindowText(w)
    if win32gui.IsWindowVisible(w) and ('Mcgs' in t or '组态' in t or 'TPC' in t):
        r=win32gui.GetWindowRect(w)
        print(hex(w),repr(t),r)
win32gui.EnumWindows(cb2,None)
time.sleep(0.3)
