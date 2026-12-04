"""A/B test: A=all 4-char vars; B=same but one 5-char var. Only difference is one var length."""
import shutil,struct
import win32com.client as wc
from build_display import get_template,make_display
SRC=r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/output/TPC1031_离心机监控.MCP"
tmpl=get_template()
def build(dst,names):
    shutil.copy(SRC,dst)
    objs=[make_display(tmpl,"tmp5",n,20+i*110,30,110+i*110,70) for i,n in enumerate(names)]
    c=wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%dst)
    rs=wc.Dispatch("ADODB.Recordset")
    rs.Open("select * from [WndUser] where strName='窗口1'",c,1,3)
    b=bytes(rs.Fields.Item("lbObjects").Value)
    nb=bytearray(b[:154]+b"".join(objs)+b[154:])
    struct.pack_into("<I",nb,78,len(objs))
    rs.Fields.Item("lbObjects").Value=bytes(nb);rs.Update();rs.Close();c.Close()
    print(dst,"lens",[len(o) for o in objs])
build(r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/testA.MCP",["M000","M001"])
build(r"C:/Users/Administrator/WorkBuddy/2026-12-04-13-38-44/tmp_pdf/testB.MCP",["M000","TB00"])
