"""Pull named members out of a remote zip with HTTP range requests (curl), without downloading the whole file."""
import io, subprocess, sys, zipfile
class RF(io.RawIOBase):
    def __init__(s,url,size): s.url=url; s.size=size; s.pos=0
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.pos
    def seek(s,o,w=0):
        s.pos = o if w==0 else (s.pos+o if w==1 else s.size+o); return s.pos
    def read(s,n=-1):
        if n<0: n=s.size-s.pos
        if n==0 or s.pos>=s.size: return b''
        e=min(s.size,s.pos+n)-1
        b=subprocess.run(['curl','-sL','-r',f'{s.pos}-{e}',s.url],capture_output=True,check=True).stdout
        s.pos+=len(b); return b
    def readinto(s,b):
        d=s.read(len(b)); b[:len(d)]=d; return len(d)
url,size,pat,out=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
z=zipfile.ZipFile(io.BufferedReader(RF(url,size),buffer_size=1<<20))
names=z.namelist(); print(len(names),'members; sample',names[:5])
for n in names:
    if pat in n:
        data=z.read(n); open(out,'wb').write(data); print('got',n,len(data))
