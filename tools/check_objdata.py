"""Inspect the real-time database (System.ObjData) variable names."""
import re
import win32com.client as wc
MARK = b"\xff\xfe\xff"

def get_objdata(path):
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % path)
    rs = c.Execute("select lbContext from [System] where strName='ObjData'")[0]
    b = bytes(rs.Fields.Item(0).Value)
    c.Close()
    return b

def parse_names(b, minchars=1, maxchars=80):
    out=[]
    for m in re.finditer(re.escape(MARK), b):
        o=m.start()
        if o+4>len(b): continue
        n=b[o+3]
        if minchars<=n<maxchars and o+4+2*n<=len(b):
            s=b[o+4:o+4+2*n].decode("utf-16le","replace")
            if s and all(32<=ord(ch)<0xfff0 for ch in s):
                out.append((o,n,s))
    return out

if __name__=="__main__":
    import sys
    path=sys.argv[1] if len(sys.argv)>1 else r"C:\Users\Administrator\WorkBuddy\2026-12-04-13-38-44\output\TPC1031_离心机监控.MCP"
    b=get_objdata(path)
    print("ObjData len",len(b))
    names=parse_names(b)
    print("parsed name-like strings",len(names))
    # variable names typically match ^[A-Za-z][A-Za-z0-9_]*$
    vars_=[s for o,n,s in names if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*",s)]
    print("variable-like count",len(vars_))
    print("first 40:",vars_[:40])
    print("last 20:",vars_[-20:])
    from collections import Counter
    print("prefix counts:",Counter(re.match(r"[A-Za-z]+",x).group() for x in vars_).most_common(20))
