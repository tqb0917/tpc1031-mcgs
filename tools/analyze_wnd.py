"""Deep analysis of WndUser.lbObjects binary structure."""
import sys
import re
import struct
import win32com.client as wc

MARK = b"\xff\xfe\xff"

def dump(path, want_names=None):
    print("=" * 80)
    print("FILE:", path)
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % path)
    # list fields
    rs = wc.Dispatch("ADODB.Recordset")
    rs.Open("select * from [WndUser]", c, 0, 1)
    print("FIELDS:", [rs.Fields.Item(i).Name for i in range(rs.Fields.Count)])
    rs.Close()
    rs = c.Execute("select * from [WndUser]")[0]
    rows = []
    while not rs.EOF:
        d = {}
        for i in range(rs.Fields.Count):
            f = rs.Fields.Item(i)
            v = f.Value
            if f.Name == "lbObjects":
                try:
                    d[f.Name] = bytes(v) if v is not None else b""
                except Exception:
                    d[f.Name] = b"<unreadable:%s>" % str(type(v)).encode()
            elif isinstance(v, bytes):
                d[f.Name] = v
            else:
                d[f.Name] = str(v)
        rows.append(d)
        rs.MoveNext()
    print("WND COUNT:", len(rows))
    for idx, d in enumerate(rows):
        nm = str(d.get("strName", "?"))
        if want_names and nm not in want_names:
            continue
        b = d.get("lbObjects") or b""
        if not isinstance(b, bytes):
            b = str(b).encode("latin1", "ignore")
        print("-" * 70)
        print("[%d] name=%r len=%d" % (idx, nm, len(b)))
        print("  head128:", b[:128].hex(" "))
        # all MARK positions
        marks = [m.start() for m in re.finditer(re.escape(MARK), b)]
        print("  mark count:", len(marks), "first20:", marks[:20])
        for o in marks[:12]:
            if o + 4 > len(b):
                continue
            n = b[o + 3]
            s = ""
            if 0 < n < 120 and o + 4 + 2 * n <= len(b):
                s = b[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace")
            # bytes before mark: possible length field (4 bytes)
            pre = b[max(0, o - 8):o].hex(" ")
            print("    mark@%-6d pre8=%-23s n=%-4d name=%r" % (o, pre, n, s))
    c.Close()

if __name__ == "__main__":
    for p in sys.argv[1:]:
        try:
            dump(p)
        except Exception as e:
            print("ERR", p, repr(e))
