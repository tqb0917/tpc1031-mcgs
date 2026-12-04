"""Copy a complete real window blob from sample into test project, no edits."""
import shutil
import win32com.client as wc
SRC=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/output/TPC1031_离心机监控.MCP"
DST=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_copyblob.MCP"
shutil.copy(SRC,DST)
# read sample blob
c1=wc.Dispatch("ADODB.Connection")
c1.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP")
r1=c1.Execute("select [lbObjects] from [WndUser] where strName='状态监控'")[0]
blob=bytes(r1.Fields.Item(0).Value);c1.Close()
print("sample blob len",len(blob))
c2=wc.Dispatch("ADODB.Connection")
c2.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%DST)
rs=wc.Dispatch("ADODB.Recordset");rs.Open("select * from [WndUser] where strName='窗口1'",c2,1,3)
rs.Fields.Item("lbObjects").Value=blob
rs.Update();rs.Close();c2.Close()
print("written")
