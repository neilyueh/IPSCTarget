import struct,sys
b=open(sys.argv[1],'rb').read();p=0
def u32():
    global p;v=struct.unpack_from('<I',b,p)[0];p+=4;return v
def u64():
    global p;v=struct.unpack_from('<Q',b,p)[0];p+=8;return v
def f32(n):
    global p;v=struct.unpack_from('<%df'%n,b,p);p+=4*n;return v
def ustr():
    global p;l=u32();s=b[p:p+l].rstrip(b'\0').decode();p+=l;return s
assert b[:4]==b'RSRC';p=4
be,r64,ma,mi,fmt=[u32() for _ in range(5)]
typ=ustr();md5=u64();flags=u32()
if flags&2: u64()
if flags&4: ustr()
p+=11*4
strs=[ustr() for _ in range(u32())]
ext=[]
for _ in range(u32()):
    t=ustr();path=ustr()
    if flags&2: u64()
    ext.append((t,path))
ints=[(ustr(),u64()) for _ in range(u32())]
def var():
    global p
    t=u32()
    if t==1: return None
    if t==2: return bool(u32())
    if t==3: return struct.unpack('<i',struct.pack('<I',u32()))[0]
    if t==40: return struct.unpack('<q',struct.pack('<Q',u64()))[0]
    if t==4: return f32(1)[0]
    if t==41: v=struct.unpack_from('<d',b,p)[0];p+=8;return v
    if t in(5,44): return ustr()
    if t==10: return ('V2',)+f32(2)
    if t==45: return ('V2i',u32(),u32())
    if t==11: return ('R2',)+f32(4)
    if t==20: return ('Col',)+f32(4)
    if t==24:
        k=u32()
        if k==0: return None
        if k==2: return ('int',u32())
        if k==3: return ('ext',ext[u32()])
        raise Exception('obj %d'%k)
    if t==22:
        nn=u32();sn=u32();fl=0
        if nn&0x80000000: nn&=0x7fffffff
        names=[strs[u32()] for _ in range(nn)];subs=[strs[u32()] for _ in range(sn)]
        return 'NP:'+'/'.join(names)+(':'+':'.join(subs) if subs else '')
    if t==26:
        n=u32()&0x7fffffff;return {var():var() for _ in range(n)}
    if t==30:
        n=u32()
        if n&0x80000000: raise Exception('typed')
        return [var() for _ in range(n)]
    if t==32:
        n=u32();v=struct.unpack_from('<%di'%n,b,p);p+=4*n;return list(v)
    if t==34:
        return [ustr() for _ in range(u32())]
    raise Exception('type %d at %d'%(t,p))
for path,off in ints:
    p=off;t=ustr();n=u32()
    props={}
    for _ in range(n):
        k=u32();name=strs[k] if not k&0x80000000 else '?'
        props[name]=var()
    if t=='PackedScene':
        B=props['_bundled'];names=B['names'];vs=B['variants'];nodes=B['nodes']
        i=0;out=[]
        for nidx in range(B['node_count']):
            parent,owner,ty,nm,inst=nodes[i:i+5];i+=5
            npr=nodes[i];i+=1;pr={}
            for _ in range(npr): pr[names[nodes[i]&0xffffff]]=vs[nodes[i+1]];i+=2
            ng=nodes[i];i+=1+ng
            tn=names[ty] if ty<0x7fffffff else 'inst'
            print(nidx,'parent',parent,tn,names[nm],{k:v for k,v in pr.items() if k not in('theme','texture','icon','script')})
