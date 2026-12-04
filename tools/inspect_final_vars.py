"""Read the FINAL MCP and list the variable names bound in each of the 7 windows."""
import re
import win32com.client as wc

PATH = r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\output\TPC1031_离心机监控.MCP"
MARK = b"\xff\xfe\xff"
NAMES = re.compile(r"(?:M|TB|DRY|N|WZ|AC|C)\d{3}")

c = wc.Dispatch("ADODB.Connection")
c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % PATH)
total = 0
for i in range(1, 8):
    w = "窗口%d" % i
    rs = c.Execute("select [lbObjects] from [WndUser] where strName='%s'" % w)[0]
    b = bytes(rs.Fields.Item(0).Value)
    seen = []
    for m in re.finditer(re.escape(MARK), b):
        o = m.start()
        if o + 4 > len(b):
            continue
        n = b[o + 3]
        if 0 < n < 40 and o + 4 + 2 * n <= len(b):
            s = b[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace").split("\x00")[0]
            if NAMES.fullmatch(s) and s not in seen:
                seen.append(s)
    total += len(seen)
    print("%s [%d] %s" % (w, len(seen), " ".join(seen)))
c.Close()
print("TOTAL", total)
