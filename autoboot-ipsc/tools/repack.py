import struct,sys,hashlib
src,dst=sys.argv[1],sys.argv[2]
repl={k:open(v,'rb').read() for k,v in (a.split('=') for a in sys.argv[3:])}
data=open(src,'rb').read()
assert data[-4:]==b'GDPC'
sz=struct.unpack('<q',data[-12:-4])[0]; start=len(data)-12-sz
assert data[start:start+4]==b'GDPC'
flags,base,diroff=struct.unpack_from('<IQQ',data,start+20)
assert flags==2
p=start+diroff
n=struct.unpack_from('<I',data,p)[0];p+=4
entries=[]
for i in range(n):
    l=struct.unpack_from('<I',data,p)[0];p+=4
    nameraw=data[p:p+l];p+=l
    off,size=struct.unpack_from('<QQ',data,p);p+=16
    md5=data[p:p+16];p+=16
    fl=struct.unpack_from('<I',data,p)[0];p+=4
    entries.append([nameraw,off,size,md5,fl])
dirend=p
assert dirend==len(data)-12, (dirend,len(data)-12)
out=bytearray(data[:start+diroff])   # header + all original file data (old directory dropped)
done=set()
for e in entries:
    name=e[0].rstrip(b'\0').decode()
    if name in repl:
        while (len(out)-start-base)%32: out+=b'\0'
        e[1]=len(out)-start-base; e[2]=len(repl[name]); e[3]=hashlib.md5(repl[name]).digest()
        out+=repl[name]; done.add(name)
assert done==set(repl), set(repl)-done
while (len(out)-start)%32: out+=b'\0'
newdir=len(out)-start
out+=struct.pack('<I',n)
for nameraw,off,size,md5,fl in entries:
    out+=struct.pack('<I',len(nameraw))+nameraw+struct.pack('<QQ',off,size)+md5+struct.pack('<I',fl)
struct.pack_into('<Q',out,start+32,newdir)
out+=struct.pack('<q',len(out)-start)+b'GDPC'
open(dst,'wb').write(out)
print('ok',len(data),'->',len(out),'replaced',sorted(done))
