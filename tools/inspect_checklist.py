"""Open project and inspect the 组态检查列表 dialog content via UIAutomation."""
import subprocess,time,win32gui,win32process,psutil,win32api,win32con
for p in psutil.process_iter(['name','pid']):
    if p.info['name']=='McgsSetPro.exe':
        subprocess.run(['taskkill','/F','/PID',str(p.info['pid'])],capture_output=True)
time.sleep(0.5)
path=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_pad.MCP"
p=subprocess.Popen([r"D:/McgsPro/Program/McgsSetPro.exe",path],cwd=r"D:/McgsPro/Program")
time.sleep(6)
def find_dlg(title):
    out=[]
    def cb(w,ctx):
        if win32gui.IsWindowVisible(w) and win32gui.GetWindowText(w)==title:
            out.append(w)
    win32gui.EnumWindows(cb,None);return out
# handle initial dialogs
for step in range(6):
    ds=find_dlg("McgsPro组态环境")+find_dlg("组态检查列表(双击打开修改)")
    if not ds:break
    for d in ds:
        t=win32gui.GetWindowText(d)
        btns=[]
        def cb(c,ctx):
            if win32gui.GetClassName(c)=='Button':btns.append((win32gui.GetWindowText(c),c))
        win32gui.EnumChildWindows(d,cb,None)
        target=None
        if t.startswith("组态检查"):
            # try to read list content first
            lists=[]
            def cb2(c,ctx):
                cls=win32gui.GetClassName(c)
                if 'List' in cls:lists.append(c)
            win32gui.EnumChildWindows(d,cb2,None)
            for L in lists:
                items=[]
                def cb3(it,ctx2):items.append(win32gui.GetWindowText(it))
                win32gui.EnumChildWindows(L,cb3,None)
                print("CHECKLIST items:",items[:30])
        for txt,c in btns:
            if txt.startswith('确定') or txt.startswith('关闭') or txt.startswith('是'):target=c;break
        if target:
            r=win32gui.GetWindowRect(target)
            win32api.SetCursorPos(((r[0]+r[2])//2,(r[1]+r[3])//2))
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);time.sleep(0.05)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0)
    time.sleep(1)
subprocess.run(['taskkill','/F','/PID',str(p.pid)],capture_output=True)
