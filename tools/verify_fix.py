"""Verify variable distribution in a given MCP file (one connection per window)."""
import re, sys
import win32com.client as wc
PATH = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\output\_fixtest.MCP"
MARK = b"\xff\xfe\xff"
NAMES = re.compile(r"(?:M|TB|DRY|N|WZ|AC|C)\d{3}")
tot = 0
for i in range(1, 8):
    w = "窗口%d" % i
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % PATH)
    rs = c.Execute("select [lbObjects] from [WndUser] where strName='%s'" % w)[0]
    b = bytes(rs.Fields.Item(0).Value)
    c.Close()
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
    tot += len(seen)
    print("%s [%d] %s ... %s" % (w, len(seen), seen[0] if seen else "?", seen[-1] if seen else "?"))
print("TOTAL", tot)
