"""Test: take sample blob, replace ALL its object area with ONE verbatim object, keep sample header/tail."""
import shutil,re,struct
import win32com.client as wc
MARK=b"\xff\xfe\xff"
SRC=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/output/TPC1031_离心机监控.MCP"
DST=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_head.MCP"
shutil.copy(SRC,DST)
c=wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP")
r=c.Execute("select [lbObjects] from [WndUser] where strName='状态监控'")[0]
b=bytes(r.Fields.Item(0).Value);c.Close()
# first 控件 object starts @299; find where object area ends (tail). Last 控件 @70739
# Extract one verbatim object: 控件82 region. Find its exact boundaries via CAniOutput object
tops=[]
for m in re.finditer(re.escape(MARK),b):
    o=m.start()
    if o+4>len(b):continue
    n=b[o+3]
    if 0<n<100 and o+4+2*n<=len(b):
        s=b[o+4:o+4+2*n].decode("utf-16le","replace")
        if s.startswith("控件"):tops.append((s,o))
# take object 控件82 @? find index
idx=[i for i,(s,o) in enumerate(tops) if s=="控件82"][0]
st=tops[idx][1]; en=tops[idx+1][1]
obj=b[st:en]
print("object",st,en,"len",len(obj))
# rebuild blob: sample header[:299] + 1 object + sample tail[a certain point]
# Need to know tail start. Use last object end as tail start approx. Let's find tail by taking b from a late offset.
# Simplest: keep everything but replace object area [299 : last_obj_start] with our object
laststart=tops[-1][1]
newb=b[:299]+obj+b[laststart:]
# update count @78
struct.pack_into("<I",bytearray(newb),78,1) if False else None
nb=bytearray(newb);struct.pack_into("<I",nb,78,1)
print("new blob len",len(nb))
c2=wc.Dispatch("ADODB.Connection")
c2.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%DST)
rs=wc.Dispatch("ADODB.Recordset");rs.Open("select * from [WndUser] where strName='窗口1'",c2,1,3)
rs.Fields.Item("lbObjects").Value=bytes(nb);rs.Update();rs.Close();c2.Close()
