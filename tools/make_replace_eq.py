"""Copy real window blob and do equal-length variable name substitution in place."""
import shutil,re
import win32com.client as wc
MARK=b"\xff\xfe\xff"
SRC=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/output/TPC1031_离心机监控.MCP"
DST=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/test_repl_eq.MCP"
shutil.copy(SRC,DST)
c1=wc.Dispatch("ADODB.Connection")
c1.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP")
r1=c1.Execute("select [lbObjects] from [WndUser] where strName='状态监控'")[0]
blob=bytearray(bytes(r1.Fields.Item(0).Value));c1.Close()
# replace all marker units whose text is tmp1..tmp8 with 4-char names M000..M007
repl={"tmp1":"M000","tmp2":"M001","tmp3":"M002","tmp4":"M003","tmp5":"M004","tmp6":"M005","tmp7":"M006","tmp8":"M007"}
count=0
for m in list(re.finditer(re.escape(MARK),bytes(blob))):
    o=m.start()
    if o+4>len(blob):continue
    n=blob[o+3]
    if 0<n<60 and o+4+2*n<=len(blob):
        s=bytes(blob[o+4:o+4+2*n]).decode("utf-16le","replace")
        if s in repl:
            new=repl[s].encode("utf-16le")
            blob[o+4:o+4+2*n]=new  # same length (4 chars)
            count+=1
print("replaced",count,"units")
c2=wc.Dispatch("ADODB.Connection")
c2.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%DST)
rs=wc.Dispatch("ADODB.Recordset");rs.Open("select * from [WndUser] where strName='窗口1'",c2,1,3)
rs.Fields.Item("lbObjects").Value=bytes(blob);rs.Update();rs.Close();c2.Close()
print("written")
