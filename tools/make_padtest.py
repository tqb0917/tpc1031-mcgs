"""Test: 6-char source depth1 -> 5-char var TB000 + null padding, keep 6-char unit length."""
import shutil
import win32com.client as wc
MARK=b"\xff\xfe\xff"
SRC=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/output/TPC1031_离心机监控.MCP"
DST=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_pad.MCP"
shutil.copy(SRC,DST)
c=wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP")
r=c.Execute("select [lbObjects] from [WndUser] where strName='状态监控'")[0]
b=bytearray(bytes(r.Fields.Item(0).Value));c.Close()
# find all marker units with 'depth1' (6 chars) and replace with 'TB000\0' (6 chars, same byte length)
old="depth1".encode("utf-16le")  # 12 bytes
new=("TB000\x00").encode("utf-16le")  # 6 chars = 12 bytes, same length!
cnt=0
pos=0
while True:
    i=b.find(old,pos)
    if i<0:break
    b[i:i+12]=new
    cnt+=1
    pos=i+12
print("replaced depth1->TB000\\0 units:",cnt,"blob len",len(b))
c2=wc.Dispatch("ADODB.Connection")
c2.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%DST)
rs=wc.Dispatch("ADODB.Recordset");rs.Open("select * from [WndUser] where strName='窗口1'",c2,1,3)
rs.Fields.Item("lbObjects").Value=bytes(b);rs.Update();rs.Close();c2.Close()
