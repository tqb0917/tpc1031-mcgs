"""FIXED builder: window3 -> DRY, windows 2/5/6 -> full 28 unique names.

Root cause of the 21-point bug in build_final.py:
  its per-unit loop consumed a target (ti += 1) even for n=4 slots that could
  NOT hold a 5-char name, so the target sequence got skewed and repeated.
Fix: skip slots that cannot hold the target WITHOUT consuming the target index;
     distribute all 28 targets evenly across the 42 slots that can hold them.
Byte length is preserved (equal-length replacement + NUL padding), so the
MCGS object offset table stays valid.
"""
import re
import shutil
import win32com.client as wc

MARK = b"\xff\xfe\xff"
SRC = r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\output\TPC1031_离心机监控.MCP"
DST = SRC
SAMPLE = "D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP"
BACKUP = SRC + ".bak_before_v2fix"

WINDOWS = {
    "窗口1": ["M%03d" % i for i in range(28)],
    "窗口2": ["TB%03d" % i for i in range(28)],
    "窗口3": ["DRY%03d" % i for i in range(28)],
    "窗口4": ["N%03d" % i for i in range(2, 30)],
    "窗口5": ["WZ%03d" % i for i in range(28)],
    "窗口6": ["AC%03d" % i for i in range(28)],
    "窗口7": ["C%03d" % i for i in range(28)],
}
SRC_4 = ["tmp1", "tmp2", "tmp3", "tmp4", "tmp5", "tmp6"]


def get_native_blob():
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % SAMPLE)
    rs = c.Execute("select [lbObjects] from [WndUser] where strName='状态监控'")[0]
    b = bytes(rs.Fields.Item(0).Value)
    c.Close()
    return b


def build_window_blob(native, targets):
    b = bytearray(native)
    tlen = len(targets[0])
    edits = []
    ti = 0
    for m in re.finditer(re.escape(MARK), bytes(b)):
        o = m.start()
        if o + 4 > len(b):
            continue
        n = b[o + 3]
        if not (0 < n < 60 and o + 4 + 2 * n <= len(b)):
            continue
        s = bytes(b[o + 4:o + 4 + 2 * n]).decode("utf-16le", "replace")
        core = s.split("\x00")[0]
        is_var = core in SRC_4 or core == "depth1" or re.fullmatch(r"speedon\d", core) is not None
        is_comment = ">" in s and any(k in s for k in SRC_4 + ["depth1", "speedon"])
        if not (is_var or is_comment):
            continue
        if n < tlen:
            continue  # cannot hold target: skip WITHOUT consuming target index
        t = targets[ti % len(targets)]
        ti += 1
        if is_comment:
            mm = re.search(r"(>\s*\d+)", s)
            suffix = mm.group(1) if mm else ""
            cand = t + suffix
            new = cand + "\x00" * (n - len(cand)) if len(cand) <= n else t + "\x00" * (n - len(t))
        else:
            new = t + "\x00" * (n - len(t))
        edits.append((o + 4, o + 4 + 2 * n, new))
    for st, en, new in sorted(edits, reverse=True):
        nb = new.encode("utf-16le")
        if len(nb) != en - st:
            raise ValueError("byte length mismatch at %d" % st)
        b[st:en] = nb
    return bytes(b), ti


def main():
    native = get_native_blob()
    print("native blob len", len(native))
    shutil.copy(SRC, BACKUP)
    print("backup ->", BACKUP)
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % DST)
    for wname, targets in WINDOWS.items():
        nb, used = build_window_blob(native, targets)
        print("%s prefix=%s slots_used=%d blob_len=%d" % (wname, targets[0][:3], used, len(nb)))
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
