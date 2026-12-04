"""Diagnose marker slots in final windows and native sample template."""
import re
import win32com.client as wc

MARK = b"\xff\xfe\xff"
FINAL = r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\output\TPC1031_离心机监控.MCP"
SAMPLE = "D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP"
NAMES = re.compile(r"(?:M|TB|DRY|N|WZ|AC|C)\d{3}")


def markers(b):
    out = []
    for m in re.finditer(re.escape(MARK), b):
        o = m.start()
        if o + 4 > len(b):
            continue
        n = b[o + 3]
        if 0 < n < 80 and o + 4 + 2 * n <= len(b):
            s = b[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace")
            out.append((o, n, s))
    return out


def dump(path, win):
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % path)
    rs = c.Execute("select [lbObjects] from [WndUser] where strName='%s'" % win)[0]
    b = bytes(rs.Fields.Item(0).Value)
    c.Close()
    print("=== %s %s len=%d ===" % (path.split("/")[-1], win, len(b)))
    ms = markers(b)
    var_slots = [(o, n, s) for o, n, s in ms
                 if NAMES.fullmatch(s.split("\x00")[0])
                 or s.split("\x00")[0] in ("tmp1", "tmp2", "tmp3", "tmp4", "tmp5", "tmp6", "depth1")
                 or re.fullmatch(r"speedon\d", s.split("\x00")[0])]
    print("variable-like slots:", len(var_slots))
    from collections import Counter
    print("slot length histogram:", Counter(n for _, n, _ in var_slots))
    for o, n, s in var_slots:
        print("  off=%-6d n=%d  %r" % (o, n, s))
    return b


dump(FINAL, "窗口2")
dump(SAMPLE, "状态监控")
