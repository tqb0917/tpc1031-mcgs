"""Open project; if any dialog appears, handle it (是/确定), then report final windows."""
import subprocess, time, win32gui, win32process, psutil, sys, win32api, win32con

for p in psutil.process_iter(['name','pid']):
    if p.info['name']=='McgsSetPro.exe':
        subprocess.run(['taskkill','/F','/PID',str(p.info['pid'])],capture_output=True)
time.sleep(0.5)
# clear MCGS backup-recovery flag by removing its backup state (if any)
path=sys.argv[1]
exe=r"D:/McgsPro/Program/McgsSetPro.exe"
p=subprocess.Popen([exe,path],cwd=r"D:/McgsPro/Program")
time.sleep(6)

def click_btn(dlg,prefixes):
    btns=[]
    def cb(c,ctx):
        if win32gui.GetClassName(c)=='Button':btns.append((win32gui.GetWindowText(c),c))
    win32gui.EnumChildWindows(dlg,cb,None)
    for txt,c in btns:
        for pre in prefixes:
            if txt.startswith(pre):
                r=win32gui.GetWindowRect(c)
                win32api.SetCursorPos(((r[0]+r[2])//2,(r[1]+r[3])//2))
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);time.sleep(0.05)
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0)
                return txt
    return None

def dialogs():
    out=[]
    def cb(w,ctx):
        if not win32gui.IsWindowVisible(w):return
        t=win32gui.GetWindowText(w);cls=win32gui.GetClassName(w)
        try:pid=win32process.GetWindowThreadProcessId(w)[1]
        except:pid=0
        if pid==p.pid and cls=='#32770' and t:
            texts=[]
            def cb2(c,c2):
                if win32gui.GetClassName(c)=='Static' and win32gui.GetWindowText(c):texts.append(win32gui.GetWindowText(c))
            win32gui.EnumChildWindows(w,cb2,None)
            out.append((w,t,texts))
    win32gui.EnumWindows(cb,None);return out

seen=[]
for step in range(6):
    ds=dialogs()
    if not ds:break
    for w,t,texts in ds:
        seen.append((t,texts))
        # handle: continue open (是/确定), decline backup-restore (否)
        full=" ".join(texts)
        if '恢复' in full or '未正确关闭' in full:
            click_btn(w,['否'])
        elif '损坏' in full:
            click_btn(w,['是'])  # continue opening to inspect
        else:
            click_btn(w,['确定','是'])
    time.sleep(1.2)

# final main window title
titles=[]
def cb(w,ctx):
    if not win32gui.IsWindowVisible(w):return
    t=win32gui.GetWindowText(w);cls=win32gui.GetClassName(w)
    try:pid=win32process.GetWindowThreadProcessId(w)[1]
    except:pid=0
    if pid==p.pid and 'McgsPro' in t:titles.append((cls,t))
win32gui.EnumWindows(cb,None)
print("=== %s ==="%path)
for s in seen:print("  dialog:",s)
for t in titles:print("  main:",t)
print("VERDICT: DAMAGED" if any('损坏' in " ".join(x[1]) for x in seen) else "CLEAN")
subprocess.run(['taskkill','/F','/PID',str(p.pid)],capture_output=True)
