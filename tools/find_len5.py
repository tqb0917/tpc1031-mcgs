import re,glob,os
import win32com.client as wc
MARK=b"\xff\xfe\xff"
for path in ["D:/McgsPro/Samples/N系列样例演示工程1024x600.MCP","D:/McgsPro/Samples/G系列样例演示工程1024x600.mcp"]:
    c=wc.Dispatch("ADODB.Connection")
    c.Open("Provider=Microsoft.ACE.OLEDB.12.0;Data Source=%s;"%path)
    rs=c.Execute("select [strName],[lbObjects] from [WndUser]")[0]
    found=[]
    while not rs.EOF:
        wn=str(rs.Fields.Item(0).Value)
        try:b=bytes(rs.Fields.Item(1).Value)
        except:b=b""
        # find CAniOutput objects
        for m in re.finditer(b"CAniOutput".decode().encode("ascii"),b):
            o=m.start()
            # search backwards for object start
            st=b.rfind(MARK,max(0,o-400),o)
            if st<0:continue
            # find variable after CAniOutput: pattern ff fe ff <n> <utf16>
            seg=b[o:o+120]
            vm=re.search(re.escape(MARK)+b"(\x04|\x05|\x06|\x07)",seg)
            if vm:
                vo=o+vm.start(); n=seg[vm.start()+3]
                if 4<=n<=7 and vo+4+2*n<=len(b):
                    s=b[vo+4:vo+4+2*n].decode("utf-16le","replace")
                    if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*",s):
                        found.append((wn,st,o,s,n))
        rs.MoveNext()
    c.Close()
    print("FILE",path,"CAniOutput objects",len(found))
    from collections import Counter
    print("by len",Counter(x[4] for x in found))
    print("samples",[(x[0],x[3]) for x in found[:20]])
