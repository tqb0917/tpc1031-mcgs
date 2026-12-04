"""Open project, find 组态检查列表, dump ALL descendant window texts recursively."""
import subprocess,time,win32gui,win32api,win32con,psutil,win32process
for p in psutil.process_iter(['name','pid']):
    if p.info['name']=='McgsSetPro.exe':
        subprocess.run(['taskkill','/F','/PID',str(p.info['pid'])],capture_output=True)
time.sleep(0.5)
path=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_pad.MCP"
p=subprocess.Popen([r"D:/McgsPro/Program/McgsSetPro.exe",path],cwd=r"D:/McgsPro/Program")
time.sleep(7)
# dismiss non-checklist dialogs, KEEP checklist
for step in range(8):
    ds=[]
    def cb(w,ctx):
        if win32gui.IsWindowVisible(w):
            cls=win32gui.GetClassName(w)
            try:pid=win32process.GetWindowThreadProcessId(w)[1]
            except:pid=0
            if pid==p.pid and cls=='#32770':ds.append(w)
    win32gui.EnumWindows(cb,None)
    if not ds:break
    progressed=False
    for d in ds:
        t=win32gui.GetWindowText(d)
        if '组态检查' in t:
            continue  # keep it open
        btns=[]
        def cb3(c,ctx):
            if win32gui.GetClassName(c)=='Button':btns.append((win32gui.GetWindowText(c),c))
        win32gui.EnumChildWindows(d,cb3,None)
        for txt,c in btns:
            if txt.startswith('确定') or txt.startswith('否') or txt.startswith('是'):
                r=win32gui.GetWindowRect(c)
                win32api.SetCursorPos(((r[0]+r[2])//2,(r[1]+r[3])//2))
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);time.sleep(0.05)
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0)
                progressed=True;break
    if not progressed:break
    time.sleep(0.6)
# find checklist
check=None
def cb5(w,ctx):
    global check
    if win32gui.IsWindowVisible(w) and '组态检查' in win32gui.GetWindowText(w):check=w
win32gui.EnumWindows(cb5,None)
print("checklist",hex(check) if check else None)
if check:
    # recursively dump all child texts
    def dump(w,depth=0):
        t=win32gui.GetWindowText(w);cls=win32gui.GetClassName(w)
        if t: print("  "*depth,cls,repr(t)[:100])
        if depth<5:
            def cb6(c,ctx):dump(c,depth+1)
            win32gui.EnumChildWindows(w,cb6,None)
    dump(check)
subprocess.run(['taskkill','/F','/PID',str(p.pid)],capture_output=True)
