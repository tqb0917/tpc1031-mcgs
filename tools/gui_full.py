"""Full GUI flow in ONE process: open project, dismiss dialogs, find window1 icon pos, open editor."""
import subprocess,time,win32gui,win32process,psutil,win32api,win32con,commctrl,struct

def click(x,y,dbl=False):
    win32api.SetCursorPos((x,y));time.sleep(0.12)
    for _ in range(2 if dbl else 1):
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);time.sleep(0.05)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0);time.sleep(0.1)
    time.sleep(0.3)

def screenshot(path):
    import win32ui
    w=win32api.GetSystemMetrics(0);h=win32api.GetSystemMetrics(1)
    dc=win32gui.GetWindowDC(win32gui.GetDesktopWindow())
    src=win32ui.CreateDCFromHandle(dc);mem=src.CreateCompatibleDC()
    bmp=win32ui.CreateBitmap();bmp.CreateCompatibleBitmap(src,w,h);mem.SelectObject(bmp)
    mem.BitBlt((0,0),(w,h),src,(0,0),win32con.SRCCOPY)
    bmp.SaveBitmapFile(mem,path)

for p in psutil.process_iter(['name','pid']):
    if p.info['name']=='McgsSetPro.exe':
        subprocess.run(['taskkill','/F','/PID',str(p.info['pid'])],capture_output=True)
time.sleep(0.5)
path=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_pad.MCP"
p=subprocess.Popen([r"D:/McgsPro/Program/McgsSetPro.exe",path],cwd=r"D:/McgsPro/Program")
time.sleep(7)
# dismiss initial dialogs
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
    for d in ds:
        t=win32gui.GetWindowText(d)
        btns=[]
        def cb3(c,ctx):
            if win32gui.GetClassName(c)=='Button':btns.append((win32gui.GetWindowText(c),c))
        win32gui.EnumChildWindows(d,cb3,None)
        for txt,c in btns:
            if txt.startswith('确定') or txt.startswith('是'):
                r=win32gui.GetWindowRect(c);click((r[0]+r[2])//2,(r[1]+r[3])//2);break
    time.sleep(0.7)
# find workbench ListView with 8 items
main=[]
def cb4(w,ctx):
    if win32gui.IsWindowVisible(w) and 'McgsPro组态环境' in win32gui.GetWindowText(w) and win32gui.GetWindowRect(w)[2]>1000:main.append(w)
win32gui.EnumWindows(cb4,None)
m=main[0]
lst=None
def findlv(w,ctx):
    global lst
    if win32gui.GetClassName(w)=='SysListView32':
        cnt=win32gui.SendMessage(w,commctrl.LVM_GETITEMCOUNT,0,0)
        if cnt==8:lst=w
win32gui.EnumChildWindows(m,findlv,None)
print("listview",hex(lst) if lst else None)
# get item positions (use SendMessageTimeout to avoid hang)
if lst:
    for i in range(8):
        # RECT = 4 ints, left/top part is what we need; use LVIR_ICON=1
        rect=struct.pack('iiii',0,0,0,0)
        param=struct.pack('ii',i,1)  # iItem, lIr
        win32gui.SendMessage(lst,commctrl.LVM_GETITEMRECT,0,param+rect)
        l,t,rr,b=struct.unpack('iiii',rect)
        print("item",i,"rect",l,t,rr,b)
screenshot("gui_full.bmp")
subprocess.run(['taskkill','/F','/PID',str(p.pid)],capture_output=True)
