import subprocess,time,sys
path=sys.argv[1]
exe=r"D:/McgsPro/Program/McgsSetPro.exe"
p=subprocess.Popen([exe,path],cwd=r"D:/McgsPro/Program")
print("launched pid",p.pid)
time.sleep(5)
print("poll",p.poll())
