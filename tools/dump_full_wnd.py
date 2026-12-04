import sys,re
import win32com.client as wc
MARK=b"\xff\xfe\xff"
p=sys.argv[1]; name=sys.argv[2]
c=wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%p)
rs=c.Execute("select [strName],[lbObjects] from [WndUser]")[0]
b=None
while not rs.EOF:
    if str(rs.Fields.Item(0).Value)==name:
        b=bytes(rs.Fields.Item(1).Value);break
    rs.MoveNext()
c.Close()
print("len",len(b))
for o in range(0,len(b),16):
    ch=b[o:o+16]
    print("%04d: %-47s %s"%(o,ch.hex(" "),"".join(chr(x) if 32<=x<127 else "." for x in ch)))
