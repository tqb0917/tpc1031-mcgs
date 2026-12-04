"""Create a test MCP with a few numeric display controls in window1."""
import re,struct,shutil
import win32com.client as wc
from build_display import get_template, make_display, marker_units, MARK

SRC=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/output/TPC1031_离心机监控.MCP"
DST=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_display.MCP"
shutil.copy(SRC,DST)

# build objects
tmpl=get_template()
objs=[make_display(tmpl,"tmp5",name,20+i*110,30,110+i*110,70,objname="控件%03d"%i)
      for i,name in enumerate(["TB000","M000","C000","AC000"])]
print("objs",[(len(o)) for o in objs])

c=wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%DST)
rs=c.Execute("select [lbObjects] from [WndUser] where strName='窗口1'")[0]
b=bytes(rs.Fields.Item(0).Value)
print("orig window len",len(b),"count@78",struct.unpack_from("<I",b,78)[0])
# find first control start (from template analysis: @154). Verify head structure.
tops=[]
for m in re.finditer(re.escape(MARK),b):
    o=m.start()
    if o+4>len(b):continue
    n=b[o+3]
    if 0<n<100 and o+4+2*n<=len(b):
        s=b[o+4:o+4+2*n].decode("utf-16le","replace")
        if s.startswith("控件"):tops.append((s,o))
print("existing tops",tops[:5])
# empty window: insert objects at 154, update count
start=154
newb=bytearray(b[:start])
for o in objs:newb+=o
newb+=b[start:]
struct.pack_into("<I",newb,78,len(objs))
print("new window len",len(newb),"count@78",struct.unpack_from("<I",newb,78)[0])
# write back
rs2=wc.Dispatch("ADODB.Recordset")
rs2.Open("select * from [WndUser] where strName='窗口1'",c,1,3)
rs2.Fields.Item("lbObjects").Value=bytes(newb)
rs2.Update()
rs2.Close()
c.Close()
print("written",DST)
