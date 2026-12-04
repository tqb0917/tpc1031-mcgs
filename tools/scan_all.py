import re,glob,os
import win32com.client as wc
MARK=b"\xff\xfe\xff"
pat=re.compile(r"^(TB|M|C|AC|N|DRY|WZ|CX)\d{3,4}$")
files=glob.glob("output/*.MCP")+glob.glob("tmp_pdf/*.MCP")+glob.glob("D:/McgsPro/Work/*.MCP")
for path in files:
    if path.endswith(".bak"): continue
    try:
        c=wc.Dispatch("ADODB.Connection")
        c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%os.path.abspath(path))
        rs=c.Execute("select [strName],[lbObjects] from [WndUser]")[0]
        hits=[]
        while not rs.EOF:
            try: b=bytes(rs.Fields.Item(1).Value)
            except: b=b""
            for m in re.finditer(re.escape(MARK),b):
                o=m.start()
                if o+4>len(b): continue
                n=b[o+3]
                if 0<n<60 and o+4+2*n<=len(b):
                    s=b[o+4:o+4+2*n].decode("utf-16le","replace")
                    if pat.fullmatch(s): hits.append((str(rs.Fields.Item(0).Value),s))
            rs.MoveNext()
        c.Close()
        if hits: print(os.path.basename(path),len(hits),hits[:8])
    except Exception as e:
        pass
