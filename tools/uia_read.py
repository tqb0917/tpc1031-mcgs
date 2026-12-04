"""Read dialog text using UIAutomation via ctypes/COM (no external libs)."""
import subprocess,time,win32gui,win32process,psutil,sys
import pythoncom
from win32com.client import Dispatch

for p in psutil.process_iter(['name','pid']):
    if p.info['name']=='McgsSetPro.exe':
        subprocess.run(['taskkill','/F','/PID',str(p.info['pid'])],capture_output=True)
time.sleep(0.5)
path=sys.argv[1]
p=subprocess.Popen([r"D:/McgsPro/Program/McgsSetPro.exe",path],cwd=r"D:/McgsPro/Program")
time.sleep(7)
pythoncom.CoInitialize()
try:
    uia=Dispatch("UIAutomationClient.CUIAutomation")
    root=uia.GetRootElement()
    # find windows with name containing 组态检查
    cond=uia.CreatePropertyCondition(30003,0)  # ControlType.Window
    wins=uia.FindAll(2,cond)  # TreeScope.Children
    for w in wins:
        try:
            nm=w.Current.Name
            if '组态检查' in nm or 'McgsPro' in nm:
                print("WINDOW:",nm)
                # find all Text controls
                tc=uia.CreatePropertyCondition(30003,50004)  # Text control type? using ControlTypeProperty
                txts=w.FindAll(2,tc)
                for t in txts:
                    try:
                        v=t.Current.Name
                        if v:print("   TEXT:",repr(v))
                    except:pass
        except Exception as e:pass
except Exception as e:
    print("UIA error",e)
pythoncom.CoUninitialize()
subprocess.run(['taskkill','/F','/PID',str(p.pid)],capture_output=True)
