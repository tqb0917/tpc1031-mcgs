"""Build final MCP: 7 device windows each with native numeric-display blobs.

Strategy (validated):
  - Use a complete, MCGS-native window blob (状态监控) as the base - structure is guaranteed intact.
  - Replace ONLY marker-delimited monitor variable strings with equal byte length,
    so the blob length never changes (length changes => 'project damaged').
  - 4-char source tmpN  -> 4-char target (M/C/N)
  - 6-char source depth1 -> 6-char target (DRY)
  - 6-char source depth1 -> 5-char target padded with NUL (TB/AC/WZ/CX):
    byte length preserved; MCGS holds it as a 6-char string whose C-string value
    terminates at the NUL, i.e. the real variable name.
"""
import re, shutil, sys
import win32com.client as wc

MARK = b"\xff\xfe\xff"
SRC = r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\output\TPC1031_离心机监控.MCP"
DST = r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\output\TPC1031_离心机监控.MCP"
SAMPLE = "D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP"
BACKUP = SRC + ".bak_before_controls"

# window index -> (device prefix, list of real DB variable names)
WINDOWS = {
    "窗口1": ("M",   ["M%03d" % i for i in range(28)]),
    "窗口2": ("TB",  ["TB%03d" % i for i in range(28)]),
    "窗口3": ("DRY", ["DRY%03d" % i for i in range(28)]),
    "窗口4": ("N",   ["N%03d" % i for i in range(2, 30)]),
    "窗口5": ("WZ",  ["WZ%03d" % i for i in range(28)]),
    "窗口6": ("AC",  ["AC%03d" % i for i in range(28)]),
    "窗口7": ("C",   ["C%03d" % i for i in range(28)]),
}

# variable names present in the native template blob (in display-object order of appearance)
SRC_4 = ["tmp1", "tmp2", "tmp3", "tmp4", "tmp5", "tmp6"]
SRC_6 = "depth1"


def get_native_blob():
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % SAMPLE)
    rs = c.Execute("select [lbObjects] from [WndUser] where strName='状态监控'")[0]
    b = bytes(rs.Fields.Item(0).Value)
    c.Close()
    return b


def replace_unit(blob, old, new):
    """Replace marker unit text old->new, preserving the unit's BYTE length."""
    oldb = old.encode("utf-16le")
    newb = new.encode("utf-16le")
    if len(newb) != len(oldb):
        raise ValueError("length mismatch %r(%d) -> %r(%d)" % (old, len(oldb), new, len(newb)))
    cnt = 0
    pos = 0
    while True:
        i = blob.find(oldb, pos)
        if i < 0:
            break
        # ensure it is a marker unit with matching count byte
        if i >= 4 and blob[i - 4:i - 1] == MARK and blob[i - 1] == len(old):
            blob[i:i + len(oldb)] = newb
            cnt += 1
        pos = i + len(oldb)
    return cnt


def build_window_blob(native, targets):
    """Replace variable-name marker units, padding with NUL to keep byte length.

    Each source unit has a fixed char length; a target longer than the slot is
    never assigned there. Targets are distributed by matching slot length.
    """
    b = bytearray(native)
    units = []
    for m in re.finditer(re.escape(MARK), bytes(b)):
        o = m.start()
        if o + 4 > len(b):
            continue
        n = b[o + 3]
        if 0 < n < 40 and o + 4 + 2 * n <= len(b):
            s = bytes(b[o + 4:o + 4 + 2 * n]).decode("utf-16le", "replace")
            if s in SRC_4 or s == SRC_6 or re.fullmatch(r"speedon\d", s):
                units.append((o, n, s))
    # Also collect comment strings (old var name + threshold, e.g. "tmp5 >100")
    comment_units = []
    for m in re.finditer(re.escape(MARK), bytes(b)):
        o = m.start()
        if o + 4 > len(b):
            continue
        n = b[o + 3]
        if 0 < n < 60 and o + 4 + 2 * n <= len(b):
            s = bytes(b[o + 4:o + 4 + 2 * n]).decode("utf-16le", "replace")
            if ">" in s and any(k in s for k in SRC_4 + [SRC_6] + ["speedon"]):
                comment_units.append((o, n, s))
    # distribute targets round-robin, but only into slots that can hold them
    ti = 0
    edits = []
    for o, n, s in units:
        # find next target that fits (len <= n)
        chosen = None
        for _ in range(len(targets)):
            t = targets[ti % len(targets)]
            ti += 1
            if len(t) <= n:
                chosen = t
                break
        if chosen is None:
            continue  # leave original name for this unit
        new = chosen + "\x00" * (n - len(chosen))
        edits.append((o + 4, o + 4 + 2 * n, new))
    # rewrite comment strings with the same target names (padded), keeping length
    ci = 0
    for o, n, s in comment_units:
        t = targets[ci % len(targets)]
        ci += 1
        # keep the threshold suffix if present
        m = re.search(r"(>\s*\d+)", s)
        suffix = m.group(1) if m else " >100"
        cand = t + suffix
        if len(cand) <= n:
            new = cand + "\x00" * (n - len(cand))
        else:
            new = t + "\x00" * (n - len(t))
        edits.append((o + 4, o + 4 + 2 * n, new))
    for st, en, new in sorted(edits, reverse=True):
        nb = new.encode("utf-16le")
        if len(nb) != en - st:
            raise ValueError("byte length mismatch")
        b[st:en] = nb
    return bytes(b)

def main():
    native = get_native_blob()
    print("native blob len", len(native))
    shutil.copy(SRC, BACKUP)
    print("backup ->", BACKUP)
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % DST)
    for wname, (pfx, targets) in WINDOWS.items():
        nb = build_window_blob(native, targets)
        print(wname, pfx, "blob len", len(nb), "(must equal", len(native), ")")
        rs = wc.Dispatch("ADODB.Recordset")
        rs.Open("select * from [WndUser] where strName='%s'" % wname, c, 1, 3)
        if rs.EOF:
            print("  WARN window not found", wname)
            rs.Close()
            continue
        rs.Fields.Item("lbObjects").Value = nb
        rs.Update()
        rs.Close()
    c.Close()
    print("DONE", DST)


if __name__ == "__main__":
    main()
