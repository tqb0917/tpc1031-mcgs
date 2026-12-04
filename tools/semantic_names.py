"""Rebuild MCGS device channels from the original imp_*.csv files.

For each device channel we replace two marker-delimited objects:
  * variable name object : ff fe ff <char_count> <UTF16 name>
  * register note object : ff fe ff <char_count> <UTF16 "读写DB9:WB014">
with the semantic name and the real PLC address taken from the CSV.

Both objects are delimited by markers and have no enclosing length field, so
rewriting them in place (from the end backwards) is safe.
"""
import re
import os

MARK = b"\xff\xfe\xff"
WORK = r"D:\McgsPro\Work"
BLOB_IN = r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\tmp_pdf\dev_work0.MCP.bin"
BLOB_OUT = r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\tmp_pdf\dev_semantic.bin"

# device index -> (short prefix, csv file)
DEV_MAP = {
    0: ("TB",  "imp_tb.csv"),
    1: ("AC",  "imp_ac.csv"),
    2: ("N",   "imp_n2.csv"),
    3: ("DRY", "imp_dry.csv"),
    5: ("M",   "imp_meter.csv"),
    6: ("WZ",  "imp_wz3.csv"),
    7: ("C",   "imp_chl_a.csv"),
    8: ("CX",  "imp_chl_b.csv"),
}


def load_csv(fn):
    raw = open(os.path.join(WORK, fn), "rb").read().decode("gbk", "ignore")
    rows = [l.split(",") for l in raw.splitlines()[5:] if l.strip()]
    out = []
    for r in rows:
        if len(r) < 8 or not r[1].strip():
            continue
        name = r[1].strip()
        rw = r[4].strip()
        dtype = r[6].strip()
        addr = r[7].strip()
        out.append((name, rw, dtype, addr))
    return out


def parse_objects(blob):
    objs = []
    for m in re.finditer(re.escape(MARK), blob):
        o = m.start()
        if o + 4 > len(blob):
            continue
        n = blob[o + 3]
        if 0 < n < 120 and o + 4 + 2 * n <= len(blob):
            s = blob[o + 4:o + 4 + 2 * n].decode("utf-16le", "ignore")
            if s and all(32 <= ord(ch) < 0xfff0 for ch in s):
                objs.append((o, n, s))
    return objs


def make_note(rw, dtype, addr):
    m = re.fullmatch(r"(\d+)\.(\d+)", addr)
    if not m:
        raise ValueError("bad address " + addr)
    db, off = m.group(1), m.group(2)
    kind = "DF" if "浮点" in dtype else "WB"
    return rw + "DB" + db + ":" + kind + off.zfill(3)


def build():
    blob = open(BLOB_IN, "rb").read()
    objs = parse_objects(blob)
    devoffs = [o for o, n, s in objs if re.fullmatch(r"设备\d+", s)]

    edits = []  # (offset, old_char_count, new_bytes_utf16, new_char_count, label)
    report = []
    for dev, (prefix, csvfile) in DEV_MAP.items():
        lo = devoffs[dev]
        hi = devoffs[dev + 1] if dev + 1 < len(devoffs) else len(blob)
        seg = [(o, n, s) for o, n, s in objs if lo <= o < hi]
        var_objs = [x for x in seg if re.fullmatch(re.escape(prefix) + r"\d+", x[2])]
        note_objs = [x for x in seg if x[2].startswith("读写DB") or x[2].startswith("只读DB")]
        csvrows = load_csv(csvfile)
        n = min(len(var_objs), len(note_objs), len(csvrows))
        report.append((dev, prefix, len(var_objs), len(note_objs), len(csvrows), n))
        for i in range(n):
            vo, vn, vold = var_objs[i]
            no, nn, nold = note_objs[i]
            name, rw, dtype, addr = csvrows[i]
            newname_b = name.encode("utf-16le")
            newnote = make_note(rw, dtype, addr)
            newnote_b = newnote.encode("utf-16le")
            edits.append((vo, vn, newname_b, len(name), "name:" + vold + "->" + name))
            edits.append((no, nn, newnote_b, len(newnote), "note:" + nold + "->" + newnote))

    print("=== channel counts (blob_var / blob_note / csv / used) ===")
    for r in report:
        print("dev %d %-4s %4d / %4d / %4d / %4d" % r)
    print("total edits", len(edits))

    out = bytearray(blob)
    for off, oldn, newb, newn, label in sorted(edits, reverse=True):
        end = off + 4 + 2 * oldn
        if newn > 255:
            raise ValueError("too long " + label)
        out[off:end] = MARK + bytes([newn]) + newb
    open(BLOB_OUT, "wb").write(bytes(out))
    print("written", BLOB_OUT, len(out), "delta", len(out) - len(blob))

    # verify sample
    v = parse_objects(bytes(out))
    for dev, prefix in [(0, "TB"), (5, "M"), (7, "C")]:
        lo = devoffs[dev]
        hi = devoffs[dev + 1] if dev + 1 < len(devoffs) else len(out)
        names = [s for o, n, s in v if lo <= o < hi and re.match(r"^[A-Za-z]+\d+[_A-Za-z0-9]*$", s)]
        notes = [s for o, n, s in v if lo <= o < hi and (s.startswith("读写DB") or s.startswith("只读DB"))]
        print("verify dev", dev, prefix, "names", names[:3], notes[:3])


if __name__ == "__main__":
    build()
