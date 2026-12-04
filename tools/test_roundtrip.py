"""Control experiment: read then write back the SAME blob bytes, no content change."""
import shutil
import win32com.client as wc
SRC=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/output/TPC1031_离心机监控.MCP"
DST=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/rt_test.MCP"
shutil.copy(SRC,DST)
c=wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%DST)
rs=wc.Dispatch("ADODB.Recordset")
rs.Open("select * from [WndUser] where strName='窗口1'",c,1,3)
b=bytes(rs.Fields.Item("lbObjects").Value)
print("read len",len(b))
rs.Fields.Item("lbObjects").Value=b   # write identical bytes
rs.Update();rs.Close();c.Close()
print("roundtrip written",DST)
