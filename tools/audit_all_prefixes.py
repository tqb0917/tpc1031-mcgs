"""Audit all 7 windows against the original DB real variable numbering.

Standard (same as the N002 investigation):
  - real numbering comes from original device-window dump dev_work0.MCP.bin
  - each window's bound vars must exist in real DB, be contiguous, no gaps/dupes/out-of-range
"""
import re
import os
import win32com.client as wc

ROOT = r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44"
MCP = os.path.join(ROOT, "output", "TPC1031_离心机监控.MCP")
ORIG = os.path.join(ROOT, "tmp_pdf", "dev_work0.MCP.bin")
MARK = b"\xff\xfe\xff"
NAMERE = re.compile(r"(?:M|TB|DRY|N|WZ|AC|CX|C)\d{3}")

# window -> (prefix, expected start, count) from build scripts
WIN_EXPECT = {
    "窗口1": ("M", 0),
    "窗口2": ("TB", 0),
    "窗口3": ("DRY", 0),
    "窗口4": ("N", 2),
    "窗口5": ("WZ", 0),
    "窗口6": ("AC", 0),
    "窗口7": ("C", 0),
}
COUNT = 28


def parse_names(blob):
    names = set()
    for m in re.finditer(re.escape(MARK), blob):
        o = m.start()
        if o + 4 > len(blob):
            continue
        n = blob[o + 3]
        if 1 <= n < 80 and o + 4 + 2 * n <= len(b := blob):
            s = blob[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace")
            if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", s):
                names.add(s)
    return names


def window_vars(wname):
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % MCP)
    rs = c.Execute("select [lbObjects] from [WndUser] where strName='%s'" % wname)[0]
    b = bytes(rs.Fields.Item(0).Value)
    rs.Close()
    c.Close()
    seen = []
    for m in re.finditer(re.escape(MARK), b):
        o = m.start()
        if o + 4 > len(b):
            continue
        n = b[o + 3]
        if 0 < n < 40 and o + 4 + 2 * n <= len(b):
            s = b[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace").split("\x00")[0]
            if NAMERE.fullmatch(s) and s not in seen:
                seen.append(s)
    return seen


def main():
    real = parse_names(open(ORIG, "rb").read())
    # build real number sets per prefix
    byprefix = {}
    for s in real:
        m = re.fullmatch(r"([A-Za-z]+)(\d+)", s)
        if m:
            byprefix.setdefault(m.group(1), set()).add(int(m.group(2)))

    print("=== real DB numbering (from dev_work0.MCP.bin) ===")
    for p in sorted(byprefix):
        v = sorted(byprefix[p])
        print("  %-4s count=%3d  %s%03d .. %s%03d" % (p, len(v), p, v[0], p, v[-1]))

    print()
    print("=== per-window audit ===")
    all_bound = []
    problems = []
    for w, (pfx, start) in WIN_EXPECT.items():
        vs = window_vars(w)
        all_bound.extend(vs)
        nums = sorted(int(re.search(r"(\d+)$", x).group(1)) for x in vs)
        expected = list(range(start, start + COUNT))
        exists = all(x in real for x in vs)
        contiguous = nums == expected
        wrong_prefix = [x for x in vs if not re.match(r"^%s\d{3}$" % pfx, x)]
        missing = [i for i in expected if i not in nums]
        outofrange = [i for i in nums if i not in byprefix.get(pfx, set())]
        status = "OK" if (exists and contiguous and not wrong_prefix and not outofrange) else "ISSUE"
        if status != "OK":
            problems.append(w)
        print("  %s [%s] %s  %s..%s (%d pts)" % (
            w, status, pfx,
            vs[0] if vs else "-", vs[-1] if vs else "-", len(vs)))
        if missing:
            print("      missing numbers: %s" % missing)
        if wrong_prefix:
            print("      wrong prefix vars: %s" % wrong_prefix)
        if outofrange:
            print("      out-of-DB-range numbers: %s" % outofrange)

    print()
    dup = sorted({x for x in all_bound if all_bound.count(x) > 1})
    print("total bound points:", len(all_bound))
    print("cross-window duplicates:", dup if dup else "NONE")


if __name__ == "__main__":
    main()
