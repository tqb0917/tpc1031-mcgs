"""Verify generated window blob structural integrity."""
import re,struct,sys
import win32com.client as wc
MARK=b"\xff\xfe\xff"
def read(path,name):
    c=wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%path)
    rs=c.Execute("select [lbObjects] from [WndUser] where strName='%s'"%name)[0]
    b=bytes(rs.Fields.Item(0).Value);c.Close();return b
path=sys.argv[1];name=sys.argv[2]
b=read(path,name)
cnt=struct.unpack_from("<I",b,78)[0]
print("blob len",len(b),"declared object count @78",cnt)
# parse top-level objects: CAniOutput objects identified by object-name marker '控件'
tops=[]
for m in re.finditer(re.escape(MARK),b):
    o=m.start()
    if o+4>len(b):continue
    n=b[o+3]
    if 0<n<100 and o+4+2*n<=len(b):
        s=b[o+4:o+4+2*n].decode("utf-16le","replace")
        if s.startswith("控件"):tops.append((s,o))
print("found 控件 objects",len(tops))
# each object must contain CAniOutput and variable marker
for i,(s,o) in enumerate(tops):
    e=tops[i+1][1] if i+1<len(tops) else len(b)
    obj=b[o:e]
    has_output=b"CAniOutput" in obj
    # variable = ff fe ff <n> <uppercase var>
    vars=[]
    for m in re.finditer(re.escape(MARK),obj):
        j=m.start()
        if j+4>len(obj):continue
        n=obj[j+3]
        if 0<n<40 and j+4+2*n<=len(obj):
            t=obj[j+4:j+4+2*n].decode("utf-16le","replace")
            if re.fullmatch(r"[A-Z][A-Z0-9]{3}",t):vars.append((j,t))
    # coords
    coords=[]
    for off in (186,190,194,198):
        if off+4<=len(obj):coords.append(struct.unpack_from("<i",obj,off)[0])
    print("  %-10s @%-5d len=%-4d CAniOutput=%s vars=%s coords=%s"%(s,o,len(obj),has_output,vars[:3],coords))
# check tail bytes are intact (last part of empty window)
print("tail 40:",b[-40:].hex(" "))
