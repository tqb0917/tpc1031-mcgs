"""Find real numeric-display control objects bound to data-object names."""
import sys, re
import win32com.client as wc
MARK = b"\xff\xfe\xff"

def read_all(path):
    c=wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%path)
    rs=c.Execute("select [strName],[lbObjects] from [WndUser]")[0]
    out=[]
    while not rs.EOF:
        try: b=bytes(rs.Fields.Item(1).Value)
        except: b=b""
        out.append((str(rs.Fields.Item(0).Value),b)); rs.MoveNext()
    c.Close(); return out

def strs(b):
    out=[]
    for m in re.finditer(re.escape(MARK),b):
        o=m.start()
        if o+4>len(b): continue
        n=b[o+3]
        if 0<n<80 and o+4+2*n<=len(b):
            s=b[o+4:o+4+2*n].decode("utf-16le","replace")
            if s and all(32<=ord(ch)<0xfff0 for ch in s): out.append((o,n,s))
    return out

for path in sys.argv[1:]:
    print("#"*80); print("FILE",path)
    for wn,b in read_all(path):
        tops=[]
        for m in re.finditer(re.escape(MARK),b):
            o=m.start()
            if o+4>len(b): continue
            n=b[o+3]
            if 0<n<100 and o+4+2*n<=len(b):
                s=b[o+4:o+4+2*n].decode("utf-16le","replace")
                if s.startswith("控件"): tops.append((s,o))
        for i,(s,o) in enumerate(tops):
            e=tops[i+1][1] if i+1<len(tops) else len(b)
            obj=b[o:e]
            ss=strs(obj)
            names=[x[2] for x in ss if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*",x[2])]
            # a numeric display usually has a short variable-like name plus display formatting markers
            if names:
                print("WIN %-10s OBJ %-10s @%d len=%d names=%s"%(wn,s,o,len(obj),names[:12]))
