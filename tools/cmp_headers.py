import win32com.client as wc,struct
def read(name):
    c=wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=C://Users//Administrator//WorkBuddy//2026-12-04-13-38-44//output//TPC1031_离心机监控.MCP")
    rs=c.Execute("select [lbObjects] from [WndUser] where strName='%s'"%name)[0]
    b=bytes(rs.Fields.Item(0).Value);c.Close();return b
w0=read("窗口0");w1=read("窗口1")
print("w0 len",len(w0),"w1 len",len(w1))
# compare header 0..154
for off in range(0,154,4):
    a=struct.unpack_from("<I",w0,off)[0]
    bb=struct.unpack_from("<I",w1,off)[0]
    if a!=bb:
        print("@%-4d w0=%-12d(0x%x) w1=%-12d(0x%x)"%(off,a,a,bb,bb))
