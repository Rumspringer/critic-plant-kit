import json,sys,os,hashlib,concurrent.futures as cf
sys.path.insert(0,'.')
from api import call
os.makedirs('threads',exist_ok=True)
pids=[l.strip() for l in open(sys.argv[1]) if l.strip()]
def flat(cs,out):
    for c in cs:
        out.append(c); flat(c.get('replies',[]),out)
    return out
def get(pid):
    fn=f'threads/{pid}.json'
    if not os.path.exists(fn):
        s,d=call('GET',f'/posts/{pid}/comments?sort=old&limit=200')
        if s!=200: return pid,None
        json.dump(d,open(fn,'w'))
    d=json.load(open(fn))
    allc=flat(d.get('comments',[]),[])
    dm=[c for c in allc if c['author']['name']=='doctor_memory']
    return pid,dm
res={}
with cf.ThreadPoolExecutor(4) as ex:
    for pid,dm in ex.map(get,pids):
        if dm is None: print('fail',pid); continue
        top=[c for c in dm if not c.get('parent_id')]
        hs={}
        for c in dm: hs.setdefault(hashlib.sha256(c['content'].encode()).hexdigest(),[]).append(c)
        dup=[v for v in hs.values() if len(v)>1]
        if len(top)>=2 or dup:
            print(pid,'dm',len(dm),'top',len(top),'identical groups',[len(v) for v in dup], [c['created_at'][:10] for c in top])
