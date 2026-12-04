"""Dump ALL marker units in a window blob, including non-variable ones."""
import re, sys
import win32com.client as wc
MARK = b"\xff\xfe\xff"
path = sys.argv[1]
win = sys.argv[2] if len(sys.argv) > 2 else "状态监控"
c = wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % path)
rs = c.Execute("select [lbObjects] from [WndUser] where strName='%s'" % win)[0]
b = bytes(rs.Fields.Item(0).Value)
c.Close()
print("win=%s len=%d" % (win, len(b)))
for m in re.finditer(re.escape(MARK), b):
    o = m.start()
    if o + 4 > len(b):
        continue
    n = b[o + 3]
    if 0 < n < 80 and o + 4 + 2 * n <= len(b):
        s = b[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace")
        print("off=%-6d n=%-3d %r" % (o, n, s))
