import struct,sys,os
data=open(sys.argv[1],'rb').read(); out=sys.argv[2]
sz=struct.unpack('<q',data[-12:-4])[0]; start=len(data)-12-sz
p=start+24; base=struct.unpack('<Q',data[p:p+8])[0]; p+=8
diroff=struct.unpack('<Q',data[p:p+8])[0]; p=start+diroff
n=struct.unpack('<I',data[p:p+4])[0];p+=4
for i in range(n):
    l=struct.unpack('<I',data[p:p+4])[0];p+=4
    name=data[p:p+l].rstrip(b'\0').decode();p+=l
    off,size=struct.unpack('<QQ',data[p:p+16]);p+=16+16+4
    if name.endswith(('.gdc','.remap','.binary','.cfg')):
        fp=os.path.join(out,name); os.makedirs(os.path.dirname(fp),exist_ok=True)
        open(fp,'wb').write(data[start+base+off:start+base+off+size])
