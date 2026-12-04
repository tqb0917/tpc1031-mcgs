"""Create test MCP with ONLY equal-length (4-char) variable name controls."""
import shutil
import win32com.client as wc
from build_display import get_template, make_display
import struct
SRC=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/output/TPC1031_离心机监控.MCP"
DST=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_eq.MCP"
shutil.copy(SRC,DST)
tmpl=get_template()
names=["M000","M001","C000","C001"]  # all 4-char, delta=0
objs=[make_display(tmpl,"tmp5",name,20+i*110,30,110+i*110,70,objname="控件%03d"%i) for i,name in enumerate(names)]
print("lens",[len(o) for o in objs],"template",len(tmpl))
c=wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%DST)
rs=wc.Dispatch("ADODB.Recordset")
rs.Open("select * from [WndUser] where strName='窗口1'",c,1,3)
b=bytes(rs.Fields.Item("lbObjects").Value)
newb=bytearray(b[:154]+b"".join(objs)+b[154:])
struct.pack_into("<I",newb,78,len(objs))
rs.Fields.Item("lbObjects").Value=bytes(newb);rs.Update();rs.Close();c.Close()
print("written",DST)
