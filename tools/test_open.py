"""Launch MCGS with a project, capture dialog texts, then kill it. No screenshots."""
import subprocess, time, win32gui, win32process, psutil, sys

# kill any leftover MCGS first
for p in psutil.process_iter(['name','pid']):
    if p.info['name']=='McgsSetPro.exe':
        subprocess.run(['taskkill','/F','/PID',str(p.info['pid'])],capture_output=True)
time.sleep(0.5)

path=sys.argv[1]
exe=r"D:/McgsPro/Program/McgsSetPro.exe"
p=subprocess.Popen([exe,path],cwd=r"D:/McgsPro/Program")
time.sleep(6)

found=[]
def cb(w,ctx):
    if not win32gui.IsWindowVisible(w):return
    t=win32gui.GetWindowText(w);cls=win32gui.GetClassName(w)
    try:pid=win32process.GetWindowThreadProcessId(w)[1]
    except:pid=0
    if pid==p.pid and t:
        texts=[]
        if cls=='#32770':
            def cb2(c,c2):
                cn=win32gui.GetClassName(c);ct=win32gui.GetWindowText(c)
                if ct and cn in ('Static','Button'):texts.append(cn+':'+ct)
            win32gui.EnumChildWindows(w,cb2,None)
        found.append((cls,t[:60],texts[:8]))
win32gui.EnumWindows(cb,None)
print("=== %s ==="%path)
for f in found:print("  ",f)
# verdict
bad=any('损坏' in x[1] or any('损坏' in z for z in x[2]) for x in found)
print("VERDICT:", "DAMAGED" if bad else ("OPENED_OK" if any('McgsPro' in x[1] and '组态' in x[1] for x in found) else "UNKNOWN"))
subprocess.run(['taskkill','/F','/PID',str(p.pid)],capture_output=True)
