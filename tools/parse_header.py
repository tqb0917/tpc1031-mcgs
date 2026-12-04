"""Precisely parse WndUser.lbObjects header and object-offset table."""
import sys, struct, re
import win32com.client as wc

MARK = b"\xff\xfe\xff"

def read_wnd(path, name_filter):
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % path)
    rs = c.Execute("select [strName],[lbObjects] from [WndUser]")[0]
    out = {}
    while not rs.EOF:
        nm = str(rs.Fields.Item(0).Value)
        if nm in name_filter:
            try:
                out[nm] = bytes(rs.Fields.Item(1).Value)
            except Exception:
                pass
        rs.MoveNext()
    c.Close()
    return out

def hexdump(b, start=0, end=240, width=16):
    for o in range(start, min(end, len(b)), width):
        chunk = b[o:o+width]
        print("  %04d: %-47s  %s" % (o, chunk.hex(" "),
              "".join(chr(c) if 32 <= c < 127 else "." for c in chunk)))

def analyze(name, b):
    print("=" * 80)
    print("WINDOW", repr(name), "len", len(b))
    hexdump(b, 0, 200)
    print("  u32@70..110:")
    for o in range(70, 112, 4):
        if o + 4 <= len(b):
            print("    @%-3d = %-10d (0x%08x)" % (o, struct.unpack_from("<I", b, o)[0], struct.unpack_from("<I", b, o)[0]))
    # find all top-level control marks: MARK + len byte + name starting 控件
    tops = []
    for m in re.finditer(re.escape(MARK), b):
        o = m.start()
        if o + 4 > len(b): continue
        n = b[o+3]
        if n == 0 or o + 4 + 2*n > len(b): continue
        s = b[o+4:o+4+2*n].decode("utf-16le", "replace")
        if s.startswith("控件"):
            tops.append((s, o, n))
    print("  TOP control marks:", len(tops))
    for s, o, n in tops[:40]:
        print("    %-10s mark@%-6d" % (s, o))

if __name__ == "__main__":
    path = sys.argv[1]
    names = set(sys.argv[2:]) or {"报警浏览", "首页", "参数设置"}
    d = read_wnd(path, names)
    for nm, b in d.items():
        analyze(nm, b)
