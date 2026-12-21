import json,urllib.parse,sys,time,concurrent.futures as cf
sys.path.insert(0,'.')
from api import call
words=sys.argv[1].split(',')
pages=int(sys.argv[2])
out=open('harvest.jsonl','a')
def run(w):
    n=0;cur=None
    for p in range(1,pages+1):
        s,d=call('GET',f"/search?q={urllib.parse.quote(w)}&type=comments&limit=50&page={p}")
        if s!=200 or isinstance(d,str): break
        for r in d.get('results',[]):
            if (r.get('author') or {}).get('name')=='doctor_memory':
                out.write(json.dumps(r)+'\n'); n+=1
        if not d.get('has_more'): break
    return w,n
with cf.ThreadPoolExecutor(4) as ex:
    for w,n in ex.map(run,words): print(w,n,flush=True)
