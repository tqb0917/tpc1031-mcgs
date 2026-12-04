"""Append a cloned native object to the object area of a real blob, update @78."""
import shutil,re,struct
import win32com.client as wc
MARK=b"\xff\xfe\xff"
SRC=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/output/TPC1031_离心机监控.MCP"
DST=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_append.MCP"
shutil.copy(SRC,DST)
c=wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP")
r=c.Execute("select [lbObjects] from [WndUser] where strName='状态监控'")[0]
b=bytes(r.Fields.Item(0).Value);c.Close()
# find object boundaries: first control @299, need tail start.
tops=[]
for m in re.finditer(re.escape(MARK),b):
    o=m.start()
    if o+4>len(b):continue
    n=b[o+3]
    if 0<n<100 and o+4+2*n<=len(b):
        s=b[o+4:o+4+2*n].decode("utf-16le","replace")
        if s.startswith("控件"):tops.append((s,o))
# identify tail: objects end where non-object data begins. Last control starts at tops[-1][1].
# We'll insert cloned CAniOutput object (控件82 @6906..7254) right before last control start
obj_start=tops[[i for i,(s,o) in enumerate(tops) if s=='控件82'][0]][1]
idx=tops.index(('控件82',obj_start))
obj=b[obj_start:tops[idx+1][1]]
insert_at=tops[-1][1]  # before last object
nb=bytearray(b[:insert_at]+obj+b[insert_at:])
cnt=struct.unpack_from("<I",nb,78)[0]
struct.pack_into("<I",nb,78,cnt+1)
print("orig len",len(b),"new",len(nb),"cnt",cnt,"->",cnt+1)
c2=wc.Dispatch("ADODB.Connection")
c2.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%DST)
rs=wc.Dispatch("ADODB.Recordset");rs.Open("select * from [WndUser] where strName='窗口1'",c2,1,3)
rs.Fields.Item("lbObjects").Value=bytes(nb);rs.Update();rs.Close();c2.Close()
