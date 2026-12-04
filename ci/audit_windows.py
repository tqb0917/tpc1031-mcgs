#!/usr/bin/env python3
"""CI audit: verify the 7 MCGS user windows bind valid, contiguous variables.

Self-contained: reads ONLY the .MCP file. Uses pure-Python `access_parser`,
so it runs on any OS with no Access ODBC/OLEDB driver required.

Checks (per window):
  1. bound variable names match the expected prefix + 3-digit number
  2. every bound name exists in the project's real-time database (System.ObjData)
  3. the 28 numbers are contiguous starting at the expected offset
  4. no number is out of the prefix's real numbering range
  5. no variable is bound in more than one window

Exit code 0 = all checks pass, 1 = at least one check failed.
"""
import re
import sys
from pathlib import Path

from access_parser import AccessParser

MARK = b"\xff\xfe\xff"
VAR_RE = re.compile(r"^(M|TB|DRY|N|WZ|AC|CX|C)(\d{3})$")

# window -> (expected prefix, expected first number, expected point count)
# N002 is the real first N-series variable in the source project (N000/N001 do not exist).
WINDOWS = {
    "窗口1": ("M", 0, 28),
    "窗口2": ("TB", 0, 28),
    "窗口3": ("DRY", 0, 28),
    "窗口4": ("N", 2, 28),
    "窗口5": ("WZ", 0, 28),
    "窗口6": ("AC", 0, 28),
    "窗口7": ("C", 0, 28),
}


def marker_strings(blob):
    """Yield strings from ff fe ff <char_count> <UTF-16LE> marker units."""
    out = []
    for m in re.finditer(re.escape(MARK), blob):
        o = m.start()
        if o + 4 > len(blob):
            continue
        n = blob[o + 3]
        if 0 < n < 80 and o + 4 + 2 * n <= len(blob):
            s = blob[o + 4:o + 4 + 2 * n].decode("utf-16le", "replace")
            out.append(s)
    return out


def parse_db(path):
    """Return (real_numbers_by_prefix, window_blobs)."""
    db = AccessParser(str(path))

    # Real variable numbering from the real-time database
    system = db.parse_table("System")
    real = {}
    for i, name in enumerate(system["strName"]):
        if name != "ObjData":
            continue
        blob = system["lbContext"][i]
        if not isinstance(blob, bytes):
            continue
        for s in marker_strings(blob):
            core = s.split("\x00")[0]
            m = VAR_RE.fullmatch(core)
            if m:
                real.setdefault(m.group(1), set()).add(int(m.group(2)))

    # Bound variables from each user window's object blob
    wnd = db.parse_table("WndUser")
    blobs = {}
    for i, name in enumerate(wnd["strName"]):
        blobs[name] = wnd["lbObjects"][i]
    return real, blobs


def bound_vars(blob):
    """Ordered unique variable names bound in a window blob."""
    seen = []
    for s in marker_strings(blob):
        core = s.split("\x00")[0]
        if VAR_RE.fullmatch(core) and core not in seen:
            seen.append(core)
    return seen


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("output/TPC1031_离心机监控.MCP")
    if not path.exists():
        print("FAIL: project file not found: %s" % path)
        return 1

    real, blobs = parse_db(path)
    print("Project: %s" % path)
    print("Real DB numbering: " + ", ".join(
        "%s%03d..%s%03d (%d)" % (p, min(v), p, max(v), len(v))
        for p, v in sorted(real.items())))
    print()

    failures = []
    all_bound = {}

    for win, (pfx, first, count) in WINDOWS.items():
        blob = blobs.get(win)
        if not isinstance(blob, bytes):
            failures.append("%s: window not found" % win)
            print("[FAIL] %-6s window not found" % win)
            continue
        vars_ = bound_vars(blob)
        expected = ["%s%03d" % (pfx, i) for i in range(first, first + count)]

        issues = []
        if len(vars_) != count:
            issues.append("expected %d points, got %d" % (count, len(vars_)))
        if vars_ != expected:
            missing = [x for x in expected if x not in vars_]
            extra = [x for x in vars_ if x not in expected]
            if missing:
                issues.append("missing: %s" % ",".join(missing))
            if extra:
                issues.append("unexpected: %s" % ",".join(extra))
        for v in vars_:
            m = VAR_RE.fullmatch(v)
            if not m or m.group(2) and int(m.group(2)) not in real.get(pfx, set()):
                issues.append("not in DB: %s" % v)

        all_bound[win] = vars_
        tag = "PASS" if not issues else "FAIL"
        print("[%s] %-6s %s (%d pts)%s" % (
            tag, win, pfx, len(vars_),
            "" if not issues else "  <- " + "; ".join(issues)))
        if issues:
            failures.append("%s: %s" % (win, "; ".join(issues)))

    # cross-window duplicates
    seen = {}
    dupes = []
    for win, vars_ in all_bound.items():
        for v in vars_:
            if v in seen and seen[v] != win:
                dupes.append("%s(%s & %s)" % (v, seen[v], win))
            seen[v] = win
    if dupes:
        failures.append("cross-window duplicates: %s" % ", ".join(dupes))
    print()
    print("Total bound points: %d" % sum(len(v) for v in all_bound.values()))
    print("Cross-window duplicates: %s" % (", ".join(dupes) if dupes else "NONE"))

    if failures:
        print("\n=== AUDIT FAILED (%d issue(s)) ===" % len(failures))
        for f in failures:
            print("  - " + f)
        return 1
    print("\n=== AUDIT PASSED: all 7 windows valid, %d points, no duplicates ===" %
          sum(len(v) for v in all_bound.values()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
