"""Read 组态检查列表 tree/list content by selecting all and copying to clipboard."""
import subprocess,time,win32gui,win32process,psutil,win32api,win32con,win32clipboard
for p in psutil.process_iter(['name','pid']):
    if p.info['name']=='McgsSetPro.exe':
        subprocess.run(['taskkill','/F','/PID',str(p.info['pid'])],capture_output=True)
time.sleep(0.5)
path=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_pad.MCP"
p=subprocess.Popen([r"D:/McgsPro/Program/McgsSetPro.exe",path],cwd=r"D:/McgsPro/Program")
time.sleep(7)
# find checklist dialog (keep it open, don't close)
d=None
def cb(w,ctx):
    global d
    if win32gui.IsWindowVisible(w) and '组态检查' in win32gui.GetWindowText(w):d=w
win32gui.EnumWindows(cb,None)
print("checklist dlg",hex(d) if d else None)
if d:
    # enumerate all child controls with class and text
    ctrls=[]
    def cb2(c,ctx):
        cls=win32gui.GetClassName(c);t=win32gui.GetWindowText(c)
        ctrls.append((cls,t,win32gui.GetWindowRect(c)))
    win32gui.EnumChildWindows(d,cb2,None)
    for c in ctrls:print("  ",c[:2])
    # find SysTreeView32 or SysListView32 and dump visible text via WM_GETTEXT won't give items; use UIA via IAccessible
subprocess.run(['taskkill','/F','/PID',str(p.pid)],capture_output=True)
