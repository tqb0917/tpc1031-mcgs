"""Open test_pad, save via Ctrl+S, then we read back outside."""
import subprocess,time,win32gui,win32api,win32con,psutil,shutil
DST=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_pad_sr.MCP"
shutil.copy(r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_pad.MCP",DST)
for p in psutil.process_iter(['name','pid']):
    if p.info['name']=='McgsSetPro.exe':
        subprocess.run(['taskkill','/F','/PID',str(p.info['pid'])],capture_output=True)
time.sleep(0.5)
p=subprocess.Popen([r"D:/McgsPro/Program/McgsSetPro.exe",DST],cwd=r"D:/McgsPro/Program")
time.sleep(7)
# handle dialogs
for step in range(6):
    ds=[]
    def cb(w,ctx):
        if win32gui.IsWindowVisible(w):
            cls=win32gui.GetClassName(w)
            try:pid=win32process.GetWindowThreadProcessId(w)[1]
            except:pid=0
            if pid==p.pid and cls=='#32770':ds.append(w)
    win32gui.EnumWindows(cb,None)
    if not ds:break
    for d in ds:
        btns=[]
        def cb3(c,ctx):
            if win32gui.GetClassName(c)=='Button':btns.append((win32gui.GetWindowText(c),c))
        win32gui.EnumChildWindows(d,cb3,None)
        target=None
        texts=[]
        def cb4(c,ctx):
            if win32gui.GetClassName(c)=='Static' and win32gui.GetWindowText(c):texts.append(win32gui.GetWindowText(c))
        win32gui.EnumChildWindows(d,cb4,None)
        full=" ".join(texts)
        for txt,c in btns:
            if ('恢复' in full or '未正确关闭' in full) and txt.startswith('否'):target=c;break
        if not target:
            for txt,c in btns:
                if txt.startswith('确定') or txt.startswith('是'):target=c;break
        if target:
            r=win32gui.GetWindowRect(target)
            win32api.SetCursorPos(((r[0]+r[2])//2,(r[1]+r[3])//2))
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);time.sleep(0.05)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0)
        time.sleep(0.7)
# make a trivial change then undo to mark dirty? Instead just Ctrl+S
win32api.keybd_event(0x11,0,0,0);win32api.keybd_event(0x53,0,0,0)
win32api.keybd_event(0x53,0,0,2);win32api.keybd_event(0x11,0,0,2)
time.sleep(2)
# handle any save dialog
subprocess.run(['taskkill','/F','/PID',str(p.pid)],capture_output=True)
print("done, file at",DST)
