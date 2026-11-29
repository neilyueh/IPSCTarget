import struct,sys,subprocess
T="EMPTY ANNOTATION IDENTIFIER LITERAL < <= > >= == != and or not && || ! & | ~ ^ << >> + - * ** / % = += -= *= **= /= %= <<= >>= &= |= ^= if elif else for while break continue pass return match when as assert await breakpoint class class_name const enum extends func in is namespace preload self signal static super trait var void yield [ ] { } ( ) , ; . .. ... : $ -> _ NEWLINE INDENT DEDENT PI TAU INF NAN VCS ` ? ERROR EOF".split()
def u32(b,p): return struct.unpack_from('<I',b,p)[0]
def var(b,p):
    h=u32(b,p);p+=4;t=h&0xffff;f64=h&(1<<16)
    if t==0: return None,p
    if t==1: return bool(u32(b,p)),p+4
    if t==2:
        if f64: return struct.unpack_from('<q',b,p)[0],p+8
        return struct.unpack_from('<i',b,p)[0],p+4
    if t==3:
        if f64: return struct.unpack_from('<d',b,p)[0],p+8
        return struct.unpack_from('<f',b,p)[0],p+4
    if t in(4,21):
        l=u32(b,p);p+=4;s=b[p:p+l].decode();p+=(l+3)&~3
        return s if t==4 else '&'+repr(s),p
    if t in(5,6):
        fmt='<dd' if f64 else ('<ff' if t==5 else '<ii');n=struct.calcsize(fmt)
        return ('Vector2' if t==5 else 'Vector2i')+str(struct.unpack_from(fmt,b,p)),p+n
    if t==20: return 'Color'+str(struct.unpack_from('<4f',b,p)),p+16
    if t==9:
        fmt='<ddd' if f64 else '<fff';return 'Vector3'+str(struct.unpack_from(fmt,b,p)),p+struct.calcsize(fmt)
    raise Exception('variant type %d at %d'%(t,p))
def dec(path):
    raw=open(path,'rb').read()
    b=subprocess.run(['zstd','-d','-q','-c'],input=raw[12:],capture_output=True).stdout
    ni,nc,nl,nt=struct.unpack_from('<4I',b,0);p=16
    ids=[]
    for i in range(ni):
        l=u32(b,p);p+=4
        ids.append(''.join(chr(u32(b,p+4*k)^0xb6b6b6b6) for k in range(l)));p+=4*l
    cs=[]
    for i in range(nc):
        v,p=var(b,p);cs.append(v)
    LM={};CM={}
    for i in range(nl):
        LM[u32(b,p)]=u32(b,p+4);p+=8
    for i in range(nl):
        CM[u32(b,p)]=u32(b,p+4);p+=8
    out=[];ind=0;line=''
    for i in range(nt):
        if b[p]&0x80:
            v=u32(b,p);p+=4;tt=v&0x7f;idx=v>>8
        else:
            tt=b[p];p+=1;idx=None
        p+=4  # start line
        name=T[tt]
        if i in LM:
            if line: out.append(line)
            line=' '*(CM.get(i,1)-1)
        if name=='NEWLINE': out.append('    '*ind+line);line='';continue
        if name=='INDENT': ind+=1;continue
        if name=='DEDENT': ind-=1;continue
        if name=='IDENTIFIER': s=ids[idx]
        elif name=='ANNOTATION': s=ids[idx]
        elif name=='LITERAL': s=repr(cs[idx]) if isinstance(cs[idx],str) else str(cs[idx])
        else: s=name
        if line.strip() and not (s in ('.','(',')','[',']',',',':') or line.endswith(('.','(','[','$','@'))): line+=' '
        line+=s
    out.append(line)
    assert p==len(b),(p,len(b))
    return '\n'.join(out)
if __name__=="__main__": print(dec(sys.argv[1]))
