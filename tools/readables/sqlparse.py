import re
ESC={'n':'\n','r':'\r','t':'\t','0':'\0','\\':'\\',"'":"'",'"':'"','Z':'\x1a','b':'\b'}
def tuples(body):
    """Decoupe 'VALUES (...),(...)' en listes de valeurs (chaines MySQL decodees)."""
    i=0; n=len(body); out=[]
    while i<n:
        c=body[i]
        if c=='(':
            i+=1; vals=[]; cur=''; inq=False; isstr=False
            while i<n:
                c=body[i]
                if inq:
                    if c=='\\' and i+1<n: cur+=ESC.get(body[i+1],body[i+1]); i+=2; continue
                    if c=="'":
                        if i+1<n and body[i+1]=="'": cur+="'"; i+=2; continue
                        inq=False; i+=1; continue
                    cur+=c; i+=1; continue
                if c=="'": inq=True; isstr=True; i+=1; continue
                if c==',': vals.append(cur if isstr else cur.strip()); cur=''; isstr=False; i+=1; continue
                if c==')': vals.append(cur if isstr else cur.strip()); i+=1; break
                cur+=c; i+=1
            out.append(vals)
        else: i+=1
    return out
def rows(path, table):
    s=open(path,encoding='utf-8',errors='replace').read()
    a=s.index("CREATE TABLE `%s`"%table)
    cols=re.findall(r'^\s+`(\w+)`', s[a:s.index(') ENGINE',a)], re.M)
    out=[]
    pos=0
    key="INSERT INTO `%s` VALUES"%table
    while True:
        k=s.find(key,pos)
        if k<0: break
        # fin de l'instruction : ';' hors chaine
        i=k+len(key); inq=False
        while i<len(s):
            c=s[i]
            if inq:
                if c=='\\': i+=2; continue
                if c=="'": inq=False
            elif c=="'": inq=True
            elif c==';': break
            i+=1
        for v in tuples(s[k+len(key):i]):
            if len(v)==len(cols): out.append(dict(zip(cols,v)))
        pos=i
    return out
