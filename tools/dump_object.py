"""Dump a top-level control object and the window trailing bytes."""
import sys, struct, re
import win32com.client as wc
MARK = b"\xff\xfe\xff"

def read_wnd(path, name):
    c = wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;" % path)
    rs = c.Execute("select [strName],[lbObjects] from [WndUser]")[0]
    out = None
    while not rs.EOF:
        if str(rs.Fields.Item(0).Value) == name:
            out = bytes(rs.Fields.Item(1).Value); break
        rs.MoveNext()
    c.Close(); return out

def utf16strings(b, minlen=2):
    out=[]; cur=[]; i=0
    while i+1 < len(b):
        c = b[i] | (b[i+1]<<8)
        if 0x20 <= c < 0x7f or 0x4e00 <= c <= 0x9fff or 0x3000 <= c <= 0x303f:
            cur.append(chr(c)); i+=2
        else:
            if len(cur)>=minlen: out.append("".join(cur))
            cur=[]; i+=1
    if len(cur)>=minlen: out.append("".join(cur))
    return out

def hexdump(b, base=0, width=16):
    for o in range(0,len(b),width):
        ch=b[o:o+width]
        print("  %04d: %-47s %s"%(base+o,ch.hex(" "),"".join(chr(c) if 32<=c<127 else "." for c in ch)))

def main(path,name,objidx):
    b=read_wnd(path,name)
    tops=[]
    for m in re.finditer(re.escape(MARK),b):
        o=m.start()
        if o+4>len(b): continue
        n=b[o+3]
        if not (0<n<100) or o+4+2*n>len(b): continue
        s=b[o+4:o+4+2*n].decode("utf-16le","replace")
        if s.startswith("控件"): tops.append((s,o))
    print("total len",len(b),"tops",tops)
    s,o=tops[objidx]
    e=tops[objidx+1][1] if objidx+1<len(tops) else len(b)
    obj=b[o:e]
    print("\n=== OBJECT %d %r @%d..%d len=%d ==="%(objidx,s,o,e,len(obj)))
    hexdump(obj[:600])
    print("\nSTRINGS:",utf16strings(obj,2))
    if objidx+1==len(tops):
        tail=b[e:]
        print("\n=== TAIL after last object len=%d ==="%len(tail))
        hexdump(tail[:400],base=e)
        print("TAIL strings:",utf16strings(tail,2))

if __name__=="__main__":
    main(sys.argv[1],sys.argv[2],int(sys.argv[3]))
