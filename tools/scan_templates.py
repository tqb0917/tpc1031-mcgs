"""Scan all windows in sample + final MCP for variable-slot length distribution."""
import re
import win32com.client as wc
from collections import Counter

MARK = b"\xff\xfe\xff"
FILES = [
    ("SAMPLE", "D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP"),
    ("FINAL", r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\output\TPC1031_离心机监控.MCP"),
]
for tag, path in FILES:
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % path)
    rs = c.Execute("select strName,lbObjects from [WndUser]")[0]
    while not rs.EOF:
        name = str(rs.Fields.Item(0).Value)
        b = bytes(rs.Fields.Item(1).Value)
        slots = []
        for m in re.finditer(re.escape(MARK), b):
            o = m.start()
            if o + 4 > len(b):
                continue
            n = b[o + 3]
            if 3 <= n <= 12 and o + 4 + 2 * n <= len(b):
                s = b[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace").split("\x00")[0]
                if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", s):
                    slots.append(n)
        cnt = Counter(slots)
        long6 = sum(v for k, v in cnt.items() if k >= 6)
        print("%-6s %-14s len=%6d slots=%3d long>=6=%3d dist=%s"
              % (tag, name, len(b), len(slots), long6, dict(sorted(cnt.items()))))
        rs.MoveNext()
    c.Close()
