"""Copy real blob; do VARIABLE-LENGTH substitution of marker string units in place."""
import shutil,re
import win32com.client as wc
MARK=b"\xff\xfe\xff"
SRC=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/output/TPC1031_离心机监控.MCP"
DST=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_repl_var.MCP"
shutil.copy(SRC,DST)
c1=wc.Dispatch("ADODB.Connection")
c1.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP")
r1=c1.Execute("select [lbObjects] from [WndUser] where strName='状态监控'")[0]
b=bytearray(bytes(r1.Fields.Item(0).Value));c1.Close()
# replace tmp5 (4ch) -> TB000 (5ch) in ALL marker units, recomputing count byte
units=[]
for m in re.finditer(re.escape(MARK),bytes(b)):
    o=m.start()
    if o+4>len(b):continue
    n=b[o+3]
    if 0<n<80 and o+4+2*n<=len(b):
        s=bytes(b[o+4:o+4+2*n]).decode("utf-16le","replace")
        if "tmp5" in s:units.append((o,o+4+2*n,s))
print("units with tmp5:",units)
# edit from end so offsets stay valid
for st,en,s in sorted(units,reverse=True):
    new=s.replace("tmp5","TB000")
    newunit=MARK+bytes([len(new)])+new.encode("utf-16le")
    b[st:en]=newunit
print("blob len",len(b))
c2=wc.Dispatch("ADODB.Connection")
c2.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%DST)
rs=wc.Dispatch("ADODB.Recordset");rs.Open("select * from [WndUser] where strName='窗口1'",c2,1,3)
rs.Fields.Item("lbObjects").Value=bytes(b);rs.Update();rs.Close();c2.Close()
print("written")
