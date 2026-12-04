"""Minimal: copy template object verbatim, just 1 object, only change @78."""
import shutil,struct
import win32com.client as wc
from build_display import get_template
SRC=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/output/TPC1031_离心机监控.MCP"
DST=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_min.MCP"
shutil.copy(SRC,DST)
tmpl=get_template()  # verbatim 348 bytes
c=wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%DST)
rs=wc.Dispatch("ADODB.Recordset");rs.Open("select * from [WndUser] where strName='窗口1'",c,1,3)
b=bytes(rs.Fields.Item("lbObjects").Value)
nb=bytearray(b[:154]+tmpl+b[154:]);struct.pack_into("<I",nb,78,1)
rs.Fields.Item("lbObjects").Value=bytes(nb);rs.Update();rs.Close();c.Close()
print("written verbatim template, len",len(nb))
