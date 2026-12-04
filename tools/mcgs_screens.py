"""Utilities for generating MCGS Pro window objects in .MCP (Jet DB) projects."""
import struct

MARK = b"\xff\xfe\xff"


def u16(text):
    return text.encode("utf-16le")


def make_label(template, name, caption, left, top, right, bottom, idx=0):
    """Create a label control object from a 243-byte label template."""
    b = bytearray(template)
    # object name: template uses 3 UTF-16 chars "控件N"
    nm = u16(name)
    b[4:10] = nm[:6].ljust(6, b"\x00")
    b[3] = len(name)
    # caption field starts at 10: 0x00 + uint32 length + UTF16 text + null
    cap = u16(caption) + b"\x00\x00"
    field = b"\x00" + struct.pack("<I", len(cap) + 2) + cap
    b[10:25] = field
    # coordinates at 189,193,197,201 (four int32)
    struct.pack_into("<i", b, 189, int(left))
    struct.pack_into("<i", b, 193, int(top))
    struct.pack_into("<i", b, 197, int(right))
    struct.pack_into("<i", b, 201, int(bottom))
    return bytes(b)


def top_level_segments(blob):
    """Return [(name, start, end)] for top-level 控件 objects."""
    import re
    tops = []
    for m in re.finditer(re.escape(MARK), blob):
        o = m.start()
        if o + 4 > len(blob):
            continue
        n = blob[o + 3]
        if not n or o + 4 + 2 * n > len(blob):
            continue
        s = blob[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace")
        if s.startswith("控件"):
            tops.append((s, o))
    out = []
    for i, (s, o) in enumerate(tops):
        e = tops[i + 1][1] if i + 1 < len(tops) else len(blob)
        out.append((s, o, e))
    return out


def build_window(template, objects):
    """Build a window blob from a template, replacing its control list."""
    segs = top_level_segments(template)
    if not segs:
        raise ValueError("template has no controls")
    start = segs[0][1]
    end = segs[-1][2]
    out = bytearray(template[:start])
    struct.pack_into("<I", out, 78, len(objects))
    for obj in objects:
        out += obj
    out += template[end:]
    return bytes(out)
