"""Build MCGS numeric-display objects from a real CAniOutput template.

The template is a marker-delimited binary object. Variable name appears in
several marker units; we replace every unit whose decoded text contains the
old variable name, recomputing each unit's 1-byte char count. Object units are
self-delimiting (marker + count + UTF16), so changing one unit's length is safe
as long as we rebuild the whole object without absolute-offset dependencies.
"""
import re
import struct
import win32com.client as wc

MARK = b"\xff\xfe\xff"
SAMPLE = "D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP"


def marker_units(b):
    """Return list of (start, end, count, text) for every marker string unit."""
    out = []
    for m in re.finditer(re.escape(MARK), b):
        o = m.start()
        if o + 4 > len(b):
            continue
        n = b[o + 3]
        if 0 < n < 60 and o + 4 + 2 * n <= len(b):
            s = b[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace")
            out.append((o, o + 4 + 2 * n, n, s))
    return out


def get_template(wnd="状态监控", ctrl="控件82"):
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % SAMPLE)
    rs = c.Execute("select [lbObjects] from [WndUser] where strName='%s'" % wnd)[0]
    blob = bytes(rs.Fields.Item(0).Value)
    c.Close()
    tops = []
    for m in re.finditer(re.escape(MARK), blob):
        o = m.start()
        if o + 4 > len(blob):
            continue
        n = blob[o + 3]
        if 0 < n < 100 and o + 4 + 2 * n <= len(blob):
            s = blob[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace")
            if s.startswith("控件"):
                tops.append((s, o))
    for i, (s, o) in enumerate(tops):
        if s == ctrl:
            e = tops[i + 1][1] if i + 1 < len(tops) else len(blob)
            return blob[o:e]
    raise ValueError("template control not found: " + ctrl)


def make_display(template, old_var, new_var, left, top, right, bottom, objname=None):
    b = bytearray(template)
    units = marker_units(b)
    edits = []
    for st, en, n, s in units:
        if old_var in s:
            new_s = s.replace(old_var, new_var)
            newb = new_s.encode("utf-16le")
            if len(new_s) > 255:
                raise ValueError("string too long")
            newunit = MARK + bytes([len(new_s)]) + newb
            edits.append((st, en, newunit, "var:" + s + "->" + new_s))
    if not edits:
        raise ValueError("no variable field found for " + old_var)
    for st, en, unit, label in sorted(edits, reverse=True):
        b[st:en] = unit
    # object name field (first unit starting 控件)
    if objname:
        first = units[0]
        nb = objname.encode("utf-16le")
        b[first[0]:first[1]] = MARK + bytes([len(objname)]) + nb
    # coordinates: fixed offsets before variable field
    for off, val in zip((186, 190, 194, 198), (left, top, right, bottom)):
        struct.pack_into("<i", b, off, int(val))
    return bytes(b)


if __name__ == "__main__":
    tmpl = get_template()
    print("template len", len(tmpl))
    for name in ("M000", "TB000", "DRY000"):
        o = make_display(tmpl, "tmp5", name, 10, 20, 110, 60)
        print("%s -> len %d delta %+d" % (name, len(o), len(o) - len(tmpl)))
        for st, en, n, s in marker_units(o):
            if any(k in s for k in (name, "AniOutput", "AniVisible")):
                print("   @%d n=%d %r" % (st, n, s))
