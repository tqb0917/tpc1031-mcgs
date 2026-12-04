import re,struct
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
def getobj(sname):
    for i,(s,o) in enumerate(tops):
        if s==sname:
            e=tops[i+1][1] if i+1<len(tops) else len(b)
            return b[o:e]
    return None
# candidates from find_display: 控件82 tmp5, 控件81 tmp6, 控件90 tmp1, 控件47 tmp2, 控件86 speedon3
for name in ["控件82","控件81","控件90","控件47","控件134","控件67","控件71","控件105","控件106"]:
    obj=getobj(name)
    if not obj: continue
    # find variable name via ff fe ff <n> <utf16>
    vars=[]
    for m in re.finditer(re.escape(MARK),obj):
        o=m.start()
        if o+4>len(obj):continue
        n=obj[o+3]
        if 0<n<40 and o+4+2*n<=len(obj):
            s=obj[o+4:o+4+2*n].decode("utf-16le","replace")
            if re.fullmatch(r"[a-z]+\d+",s):vars.append((o,n,s))
    # find coordinate-looking int32 pairs >=50 <=1000
    coords=[]
    for off in range(0,len(obj)-16,4):
        a=struct.unpack_from("<i",obj,off)[0]
        bb=struct.unpack_from("<i",obj,off+4)[0]
        if 0<a<1100 and 0<bb<700: coords.append((off,a,bb))
    print(name,"len",len(obj),"vars",vars,"coords",coords[:8])
