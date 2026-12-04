"""Check whether N000/N001 exist in the real-time database and in the source data."""
import re
import win32com.client as wc

PATH = r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\output\TPC1031_离心机监控.MCP"
MARK = b"\xff\xfe\xff"

c = wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % PATH)
rs = c.Execute("select lbContext from [System] where strName='ObjData'")[0]
b = bytes(rs.Fields.Item(0).Value)
c.Close()

names = set()
for m in re.finditer(re.escape(MARK), b):
    o = m.start()
    if o + 4 > len(b):
        continue
    n = b[o + 3]
    if 1 <= n < 80 and o + 4 + 2 * n <= len(b):
        s = b[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace")
        if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", s):
            names.add(s)

ns = sorted([s for s in names if re.fullmatch(r"N\d{3}", s)])
print("N-series (Nxxx) count:", len(ns))
for k in ["N000", "N001", "N002", "N029", "N030"]:
    print("  %s in ObjData: %s" % (k, k in names))
print("first 12:", ns[:12])
print("last 5:", ns[-5:])

# also any variable starting with N (longer names)
nlong = sorted([s for s in names if s.startswith("N") and not re.fullmatch(r"N\d{3}", s)])
print("other N-prefixed names (%d):" % len(nlong), nlong[:40])
