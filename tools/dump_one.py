import re,sys
import win32com.client as wc
MARK=b"\xff\xfe\xff"
c=wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP")
rs=c.Execute("select [lbObjects] from [WndUser] where strName='状态监控'")[0]
b=bytes(rs.Fields.Item(0).Value);c.Close()
tops=[]
for m in re.finditer(re.escape(MARK),b):
    o=m.start()
    if o+4>len(b):continue
    n=b[o+3]
    if 0<n<100 and o+4+2*n<=len(b):
        s=b[o+4:o+4+2*n].decode("utf-16le","replace")
        if s.startswith("控件"):tops.append((s,o))
target=sys.argv[1] if len(sys.argv)>1 else "控件82"
for i,(s,o) in enumerate(tops):
    if s==target:
        e=tops[i+1][1] if i+1<len(tops) else len(b)
        obj=b[o:e]
        print("OBJ",s,"len",len(obj))
        for off in range(0,len(obj),16):
            ch=obj[off:off+16]
            print("%04d: %-47s %s"%(off,ch.hex(" "),"".join(chr(x) if 32<=x<127 else "." for x in ch)))
        break
