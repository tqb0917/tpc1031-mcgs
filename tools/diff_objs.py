import re
import win32com.client as wc
MARK=b"\xff\xfe\xff"
def read(path,name):
    c=wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%path)
    rs=c.Execute("select [strName],[lbObjects] from [WndUser]")[0]
    out=None
    while not rs.EOF:
        if str(rs.Fields.Item(0).Value)==name:
            out=bytes(rs.Fields.Item(1).Value);break
        rs.MoveNext()
    c.Close();return out
b=read("D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP","状态监控")
tops=[]
for m in re.finditer(re.escape(MARK),b):
    o=m.start()
    if o+4>len(b):continue
    n=b[o+3]
    if 0<n<100 and o+4+2*n<=len(b):
        s=b[o+4:o+4+2*n].decode("utf-16le","replace")
        if s.startswith("控件"):tops.append((s,o))
# find depth1 objects (6-char var), 控件105 @3457 len158, 控件106 @3615 len164
objs=[]
for i,(s,o) in enumerate(tops):
    e=tops[i+1][1] if i+1<len(tops) else len(b)
    obj=b[o:e]
    if b"\xff\xfe\xff\x06depth1" in obj.replace(b"\x00",b""): pass
    # simpler: check UTF16 depth1
    if "depth1".encode("utf-16le") in obj:
        objs.append((s,o,e,obj))
print("depth1 objects:",[(s,o,e-o) for s,o,e,obj in objs][:8])
# dump all with same length 158
same=[x for x in objs if len(x[3])==158]
print("len158 count",len(same))
for s,o,e,obj in same[:6]:
    print("\n=== %s @%d ==="%(s,o))
    for off in range(0,len(obj),16):
        ch=obj[off:off+16]
        print("%04d: %-47s %s"%(off,ch.hex(" "),"".join(chr(x) if 32<=x<127 else "." for x in ch)))
