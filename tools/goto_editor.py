"""Open test project and navigate to window1 animation editor using mouse only."""
import subprocess,time,win32gui,win32process,psutil,win32api,win32con

def click(x,y,dbl=False):
    win32api.SetCursorPos((x,y));time.sleep(0.15)
    for _ in range(2 if dbl else 1):
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN,0,0,0,0);time.sleep(0.06)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP,0,0,0,0);time.sleep(0.1)
    time.sleep(0.3)

for p in psutil.process_iter(['name','pid']):
    if p.info['name']=='McgsSetPro.exe':
        subprocess.run(['taskkill','/F','/PID',str(p.info['pid'])],capture_output=True)
time.sleep(0.5)
path=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_pad.MCP"
p=subprocess.Popen([r"D:/McgsPro/Program/McgsSetPro.exe",path],cwd=r"D:/McgsPro/Program")
time.sleep(7)
# handle dialogs with mouse
for step in range(8):
    ds=[]
    def cb(w,ctx):
        if win32gui.IsWindowVisible(w):
            t=win32gui.GetWindowText(w);cls=win32gui.GetClassName(w)
            try:pid=win32process.GetWindowThreadProcessId(w)[1]
            except:pid=0
            if pid==p.pid and cls=='#32770':ds.append((w,t))
    win32gui.EnumWindows(cb,None)
    if not ds:break
    for w,t in ds:
        texts=[]
        def cb2(c,ctx):
            if win32gui.GetClassName(c)=='Static' and win32gui.GetWindowText(c):texts.append(win32gui.GetWindowText(c))
        win32gui.EnumChildWindows(w,cb2,None)
        btns=[]
        def cb3(c,ctx):
            if win32gui.GetClassName(c)=='Button':btns.append((win32gui.GetWindowText(c),c))
        win32gui.EnumChildWindows(w,cb3,None)
        full=" ".join(texts)
        target=None
        for txt,c in btns:
            if ('恢复' in full or '未正确关闭' in full) and txt.startswith('否'):target=c;break
            if txt.startswith('确定') or txt.startswith('是'):target=c;break
        if '组态检查' in t:
            # just close via 确定
            for txt,c in btns:
                if txt.startswith('确定'):target=c;break
        if target:
            r=win32gui.GetWindowRect(target)
            click((r[0]+r[2])//2,(r[1]+r[3])//2)
    time.sleep(0.8)
# now find workbench and click window1 icon + 动画组态
main=[]
def cb4(w,ctx):
    if win32gui.IsWindowVisible(w) and 'McgsPro组态环境' in win32gui.GetWindowText(w) and win32gui.GetWindowRect(w)[2]>1000:main.append(w)
win32gui.EnumWindows(cb4,None)
print("main",[hex(x) for x in main])
if main:
    m=main[0]
    btn=None
    def findbtn(w,ctx):
        global btn
        if win32gui.GetClassName(w)=='Button' and win32gui.GetWindowText(w)=='动画组态':btn=w
    win32gui.EnumChildWindows(m,findbtn,None)
    print("btn",hex(btn) if btn else None)
    # click window1 icon then 动画组态 button
    click(799,500)
    time.sleep(0.3)
    if btn:
        r=win32gui.GetWindowRect(btn)
        click((r[0]+r[2])//2,(r[1]+r[3])//2)
        time.sleep(1.5)
def cb5(w,ctx):
    if win32gui.IsWindowVisible(w) and 'McgsPro' in win32gui.GetWindowText(w):print("title",win32gui.GetWindowText(w))
win32gui.EnumWindows(cb5,None)

# take screenshot within same process
import win32ui
w=win32api.GetSystemMetrics(0);h=win32api.GetSystemMetrics(1)
dc=win32gui.GetWindowDC(win32gui.GetDesktopWindow())
src=win32ui.CreateDCFromHandle(dc);mem=src.CreateCompatibleDC()
bmp=win32ui.CreateBitmap();bmp.CreateCompatibleBitmap(src,w,h);mem.SelectObject(bmp)
mem.BitBlt((0,0),(w,h),src,(0,0),win32con.SRCCOPY)
bmp.SaveBitmapFile(mem,"editor_pad2.bmp")
print("screenshot saved")
