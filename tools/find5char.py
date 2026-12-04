"""Search ALL sample projects for a CAniOutput display object with a 5-char variable name."""
import re,glob,os
import win32com.client as wc
MARK=b"\xff\xfe\xff"
for path in glob.glob("D:/McgsPro/Samples/*.MCP")+glob.glob("D:/McgsPro/Samples/*.mcp"):
    try:
        c=wc.Dispatch("ADODB.Connection")
        c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%path)
        rs=c.Execute("select [strName],[lbObjects] from [WndUser]")[0]
        found=[]
        while not rs.EOF:
            wn=str(rs.Fields.Item(0).Value)
            try:b=bytes(rs.Fields.Item(1).Value)
            except:b=b""
            if b"CAniOutput" in b:
                # find CAniOutput positions, look for 5-char var marker after it
                for m in re.finditer(b"CAniOutput",b):
                    seg=b[m.start():m.start()+150]
                    for mm in re.finditer(re.escape(MARK)+b"\x05",seg):
                        o=m.start()+mm.start()
                        if o+9<=len(b):
                            s=b[o+4:o+14].decode("utf-16le","replace")
                            if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{4}",s):found.append((wn,s))
            rs.MoveNext()
        c.Close()
        if found:print(os.path.basename(path),found[:10])
    except Exception as e:pass
