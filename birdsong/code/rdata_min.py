"""Minimal reader for R .RData (RDX3, XDR) holding plain vectors/lists/data.frames."""
import gzip, struct, sys
class R:
    def __init__(s,b): s.b=b; s.i=0; s.refs=[]
    def int(s): v=struct.unpack('>i',s.b[s.i:s.i+4])[0]; s.i+=4; return v
    def dbl(s,n): v=struct.unpack('>%dd'%n,s.b[s.i:s.i+8*n]); s.i+=8*n; return list(v)
    def item(s):
        f=s.int(); t=f&0xFF; hasattr_=f&(1<<9); hastag=f&(1<<10)
        if t==254: return None          # NILVALUE
        if t==242: return None          # EMPTYENV
        if t==253: return '<globalenv>'
        if t==255: return s.refs[(f>>8)-1]
        if t==1:   # SYMSXP
            v=s.item(); s.refs.append(('sym',v)); return ('sym',v)
        if t==9:   # CHARSXP
            n=s.int()
            if n==-1: return None
            v=s.b[s.i:s.i+n].decode('utf-8','replace'); s.i+=n; return v
        if t in (2,6,17):  # pairlist
            attr=s.item() if hasattr_ else None
            tag=s.item() if hastag else None
            car=s.item(); cdr=s.item()
            out=[(tag[1] if tag else None,car)]
            if isinstance(cdr,list): out+=cdr
            return out
        if t in (10,13):
            n=s.int(); v=list(struct.unpack('>%di'%n,s.b[s.i:s.i+4*n])); s.i+=4*n
        elif t==14: n=s.int(); v=s.dbl(n)
        elif t in (16,19,20):
            n=s.int(); v=[s.item() for _ in range(n)]
        else: raise ValueError('type %d at %d'%(t,s.i))
        a=s.item() if hasattr_ else None
        return {'type':t,'v':v,'attr':dict(a) if a else {}}
def load(path):
    b=gzip.decompress(open(path,'rb').read()); assert b[:5]==b'RDX3\n'
    r=R(b); r.i=5; assert b[r.i:r.i+2]==b'X\n'; r.i+=2
    r.int(); r.int(); r.int()
    n=r.int(); enc=r.b[r.i:r.i+n]; r.i+=n
    return dict(r.item())
def col(x):
    """factor -> labels, else raw values"""
    if x['type']==13 and 'levels' in x['attr']:
        lv=x['attr']['levels']['v']; return [lv[i-1] if i>0 else None for i in x['v']]
    return x['v']
if __name__=='__main__':
    d=load(sys.argv[1])
    for k,v in d.items():
        print(k, v['type'], v['attr'].keys() if isinstance(v,dict) else '')
