"""Import device-channel variable names as MCGS real-time data objects."""
import re
import win32com.client as wc

MARK = b"\xff\xfe\xff"
MCP = r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\output\TPC1031_离心机监控.MCP"
BLOB = r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\tmp_pdf\dev_semantic.bin"

b = open(BLOB, "rb").read()
names = []
for m in re.finditer(re.escape(MARK), b):
    o = m.start()
    if o + 4 > len(b):
        continue
    n = b[o + 3]
    if 0 < n < 120 and o + 4 + 2 * n <= len(b):
        s = b[o + 4:o + 4 + 2 * n].decode("utf-16le", "ignore")
        if s and re.match(r"^[A-Za-z]+\d+[_A-Za-z0-9]*$", s):
            names.append(s)
seen = set()
uniq = []
for x in names:
    if x not in seen:
        seen.add(x)
        uniq.append(x)
print("unique variable names", len(uniq), "sample", uniq[:5], uniq[-3:])

c = wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % MCP)
c.Execute("delete from [Data]")
rs = wc.Dispatch("ADODB.Recordset")
rs.Open("select * from [Data]", c, 1, 3)
for i, name in enumerate(uniq):
    rs.AddNew()
    rs.Fields.Item("strName").Value = name
    rs.Update()
    if (i + 1) % 500 == 0:
        print("inserted", i + 1)
rs.Close()
cnt = c.Execute("select count(*) from [Data]")[0].Fields.Item(0).Value
print("total data objects", cnt)
c.Close()
