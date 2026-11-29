import struct,subprocess,re
from dec import T,u32,var
TI={n:i for i,n in enumerate(T)}
class G:
    def __init__(s,path):
        raw=open(path,'rb').read(); s.ver=u32(raw,4)
        b=subprocess.run(['zstd','-d','-q','-c'],input=raw[12:],capture_output=True).stdout
        assert len(b)==u32(raw,8)
        ni,nc,nl,nt=struct.unpack_from('<4I',b,0);p=16
        s.ids=[]
        for i in range(ni):
            l=u32(b,p);p+=4
            s.ids.append(''.join(chr(u32(b,p+4*k)^0xb6b6b6b6) for k in range(l)));p+=4*l
        cp=p;s.cs=[]
        for i in range(nc):
            v,p=var(b,p);s.cs.append(v)
        s.craw=b[cp:p]
        s.LM={};s.CM={}
        for i in range(nl): s.LM[u32(b,p)]=u32(b,p+4);p+=8
        for i in range(nl): s.CM[u32(b,p)]=u32(b,p+4);p+=8
        s.toks=[]
        for i in range(nt):
            if b[p]&0x80: v=u32(b,p);p+=4;tt=v&0x7f;idx=v>>8
            else: tt=b[p];p+=1;idx=0
            s.toks.append([tt,idx,u32(b,p)]);p+=4
        assert p==len(b)
    def ident(s,name):
        if name in s.ids: return s.ids.index(name)
        s.ids.append(name);return len(s.ids)-1
    def const(s,v):
        for i,c in enumerate(s.cs):
            if type(c)==type(v) and (c==v or c is None): return i
        if v is None: s.craw+=struct.pack('<I',0)
        elif isinstance(v,bool): s.craw+=struct.pack('<II',1,int(v))
        elif isinstance(v,float): s.craw+=struct.pack('<Id',3|(1<<16),v)
        elif isinstance(v,int): s.craw+=struct.pack('<Ii',2,v)
        elif isinstance(v,str):
            e=v.encode();s.craw+=struct.pack('<II',4,len(e))+e+b'\0'*((-len(e))%4)
        else: raise Exception(v)
        s.cs.append(v);return len(s.cs)-1
    def find_line(s,text):
        # returns token index of first token of the logical line whose rendering starts with text
        starts=sorted(s.LM)
        for k,st in enumerate(starts):
            en=starts[k+1] if k+1<len(starts) else len(s.toks)
            if s.render(st,en).startswith(text): return st
        raise Exception('not found: '+text)
    def render(s,a,b):
        out=[]
        for tt,idx,_ in s.toks[a:b]:
            n=T[tt]
            out.append(s.ids[idx] if n in('IDENTIFIER','ANNOTATION') else repr(s.cs[idx]) if n=='LITERAL' else n)
        return ' '.join(out)
    def lex(s,code):
        toks=[]
        for m in re.finditer(r"\s*('(?:[^'\\]|\\.)*'|[A-Za-z_][A-Za-z_0-9]*|\d+\.\d+|\d+|==|!=|<=|>=|->|\S)",code):
            w=m.group(1)
            if w[0]=="'": toks.append((TI['LITERAL'],s.const(w[1:-1])))
            elif w in('true','false'): toks.append((TI['LITERAL'],s.const(w=='true')))
            elif w=='null': toks.append((TI['LITERAL'],s.const(None)))
            elif re.fullmatch(r'\d+\.\d+',w): toks.append((TI['LITERAL'],s.const(float(w))))
            elif re.fullmatch(r'\d+',w): toks.append((TI['LITERAL'],s.const(int(w))))
            elif w in TI and not w[0].isupper(): toks.append((TI[w],0))
            else: toks.append((TI['IDENTIFIER'],s.ident(w)))
        return toks
    def insert_before(s,at,lines):
        """lines: list of (column, code). Inserted before token index `at` (which must start a line)."""
        assert at in s.LM
        new=[];nLM={};nCM={};base=s.LM[at]
        for k,(col,code) in enumerate(lines):
            t=s.lex(code)
            nLM[at+len(new)]=base+k;nCM[at+len(new)]=col
            new+= [[tt,idx,base+k] for tt,idx in t]
        n=len(new);dl=len(lines)
        LM={};CM={}
        for i,l in s.LM.items():
            if i<at: LM[i]=l;CM[i]=s.CM[i]
            else: LM[i+n]=l+dl;CM[i+n]=s.CM[i]
        for t in s.toks[at:]: t[2]+=dl
        LM.update(nLM);CM.update(nCM)
        s.toks=s.toks[:at]+new+s.toks[at:];s.LM=LM;s.CM=CM
    def append(s,lines):
        base=max(t[2] for t in s.toks)+2
        for k,(col,code) in enumerate(lines):
            t=s.lex(code);i=len(s.toks)
            s.LM[i]=base+k;s.CM[i]=col
            s.toks+=[[tt,idx,base+k] for tt,idx in t]
    def save(s,path):
        b=struct.pack('<4I',len(s.ids),len(s.cs),len(s.LM),len(s.toks))
        for x in s.ids:
            b+=struct.pack('<I',len(x))+b''.join(struct.pack('<I',ord(c)^0xb6b6b6b6) for c in x)
        b+=s.craw
        for i in sorted(s.LM): b+=struct.pack('<II',i,s.LM[i])
        for i in sorted(s.CM): b+=struct.pack('<II',i,s.CM[i])
        for tt,idx,line in s.toks:
            v=tt|(idx<<8)
            b+=struct.pack('<I',v|0x80)
            b+=struct.pack('<I',line)
        z=subprocess.run(['zstd','-q','-19','-c','--no-check'],input=b,capture_output=True).stdout
        open(path,'wb').write(b'GDSC'+struct.pack('<II',s.ver,len(b))+z)
