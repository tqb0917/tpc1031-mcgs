"""V2 fix: expand n=4 variable slots in-place by compressing the paired comment slot.

Each CAniOutput object has (in order):
  variable slot  : ff fe ff <n> <UTF16 name*n>          n in {4,6,8}
  two 1-char slots (on/off)
  ... CAniVisible ...
  comment slot   : ff fe ff <m> <UTF16 "<name> >thr"*m>  m in {8,9,13,14}

For a 5/6-char target we expand the variable slot n->6 and shrink the comment
slot by the same number of BYTES, so the object (and whole blob) length is
unchanged -> the trailing object-offset table stays valid.

Usage: python build_fix_v2.py <mcp_path> [--dry]
"""
import re, sys, shutil
import win32com.client as wc

MARK = b"\xff\xfe\xff"
SAMPLE = "D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP"
WINDOWS = {
    "窗口1": ["M%03d" % i for i in range(28)],
    "窗口2": ["TB%03d" % i for i in range(28)],
    "窗口3": ["DRY%03d" % i for i in range(28)],
    "窗口4": ["N%03d" % i for i in range(2, 30)],
    "窗口5": ["WZ%03d" % i for i in range(28)],
    "窗口6": ["AC%03d" % i for i in range(28)],
    "窗口7": ["C%03d" % i for i in range(28)],
}
SRC4 = ["tmp1", "tmp2", "tmp3", "tmp4", "tmp5", "tmp6"]


def get_native():
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % SAMPLE)
    rs = c.Execute("select [lbObjects] from [WndUser] where strName='状态监控'")[0]
    b = bytes(rs.Fields.Item(0).Value)
    c.Close()
    return b


def units(b):
    """List all marker units as (off, n, content_bytes, raw_total_len)."""
    out = []
    for m in re.finditer(re.escape(MARK), b):
        o = m.start()
        if o + 4 > len(b):
            continue
        n = b[o + 3]
        if 0 < n < 100 and o + 4 + 2 * n <= len(b):
            out.append((o, n, b[o + 4:o + 4 + 2 * n], 4 + 2 * n))
    return out


def get_windows(path):
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % path)
    rs = c.Execute("select [strName],[lbObjects] from [WndUser]")[0]
    out = {}
    while not rs.EOF:
        out[str(rs.Fields.Item(0).Value)] = bytes(rs.Fields.Item(1).Value)
        rs.MoveNext()
    c.Close()
    return out


def build(native, targets):
    """Rebuild blob with all variable slots able to hold targets.
    Strategy: keep total length; for n=4 var slots expand to needed n, and
    shrink that object's comment slot by the same byte count.
    """
    us = units(native)
    # classify variable slots and comment slots
    var_idx = []
    cmt_idx = []
    for i, (o, n, raw, ln) in enumerate(us):
        s = raw.decode("utf-16le", "replace").split("\x00")[0]
        if s in SRC4 or s == "depth1" or re.fullmatch(r"speedon\d", s):
            var_idx.append(i)
        elif ">" in s and any(k in s for k in SRC4 + ["depth1", "speedon"]):
            cmt_idx.append(i)
    # object boundaries by 控件 marker
    tops = [(o, i) for i, (o, n, raw, ln) in enumerate(us)
            if raw.decode("utf-16le", "replace").startswith("控件")]

    def obj_of(idx):
        o = us[idx][0]
        cur = None
        for topo, topi in tops:
            if topi <= idx:
                cur = topi
            else:
                break
        return cur

    # map each var slot to a comment slot in the same object
    cmt_by_obj = {}
    for ci in cmt_idx:
        cmt_by_obj.setdefault(obj_of(ci), []).append(ci)

    edits = []  # (idx, new_content_bytes, new_n)
    ti = 0
    for vi in var_idx:
        o, n, raw, ln = us[vi]
        t = targets[ti % len(targets)]
        ti += 1
        need = len(t)
        if n >= need:
            edits.append((vi, t + "\x00" * (n - need), n))
            continue
        # need to grow slot by (need-n) chars = 2*(need-n) bytes
        grow_b = 2 * (need - n)
        grow_ch = need - n
        # find a comment slot in same object with enough slack; shrink ONLY
        # by exactly grow_ch chars so total byte length is conserved.
        cands = cmt_by_obj.get(obj_of(vi), [])
        pick = None
        for ci in cands:
            co, cn, craw, cln = us[ci]
            txt = craw.decode("utf-16le", "replace").split("\x00")[0]
            min_n = 4  # keep at least 4 chars
            if cn - min_n >= grow_ch:
                new_cn = cn - grow_ch
                new_txt = txt[:new_cn]
                pick = (ci, new_txt, new_cn)
                break
        if pick is None:
            # cannot grow: keep original name in this slot (no edit)
            continue
        ci, new_txt, new_cn = pick
        edits.append((vi, t, need))
        edits.append((ci, new_txt + "\x00" * (new_cn - len(new_txt)), new_cn))

    # apply edits by rebuilding each affected unit in reverse order
    # Since lengths changed, rebuild whole blob by splicing units sequentially.
    edit_map = {idx: (nc, nn) for idx, nc, nn in edits}
    out = bytearray()
    prev = 0
    for i, (o, n, raw, ln) in enumerate(us):
        out.extend(native[prev:o])
        if i in edit_map:
            nc, nn = edit_map[i]
            out.extend(MARK)
            out.append(nn)
            out.extend(nc.encode("utf-16le"))
        else:
            out.extend(native[o:o + ln])
        prev = o + ln
    out.extend(native[prev:])
    return bytes(out), ti, len(edit_map)


def main():
    path = sys.argv[1]
    dry = "--dry" in sys.argv
    native = get_native()
    wins = get_windows(path)
    for wname, targets in WINDOWS.items():
        if wname not in wins:
            print("MISSING", wname)
            continue
        nb, used, ne = build(native, targets)
        print("%s target=%s slots=%d edits=%d len %d->%d" %
              (wname, targets[0], used, ne, len(native), len(nb)))
        if not dry:
            c = wc.Dispatch("ADODB.Connection")
            c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % path)
            rs = wc.Dispatch("ADODB.Recordset")
            rs.Open("select * from [WndUser] where strName='%s'" % wname, c, 1, 3)
            rs.Fields.Item("lbObjects").Value = nb
            rs.Update()
            rs.Close()
            c.Close()
    print("DONE dry=%s" % dry)


if __name__ == "__main__":
    main()
