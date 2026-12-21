import json,glob,os,difflib,hashlib,csv,collections
def flat(cs,out):
    for c in cs: out.append(c); flat(c.get('replies',[]),out)
    return out
rows=[]
for fn in glob.glob('threads/*.json'):
    pid=os.path.basename(fn)[:-5]
    d=json.load(open(fn)); allc=flat(d.get('comments',[]),[])
    dm=[c for c in allc if c['author']['name']=='doctor_memory']
    if not dm: continue
    top=sorted([c for c in dm if not c.get('parent_id')],key=lambda c:c['created_at'])
    sims=[round(difflib.SequenceMatcher(None,a['content'],b['content']).ratio(),2) for i,a in enumerate(top) for b in top[i+1:]]
    ident=sum(1 for v in collections.Counter(hashlib.sha256(c['content'].encode()).hexdigest() for c in dm).values() if v>1)
    first=min(c['created_at'] for c in dm)
    rows.append(dict(post_id=pid,n_fetched=len(allc),dm_total=len(dm),dm_top=len(top),first_dm=first[:19],top_dates=' '.join(c['created_at'][:16] for c in top),top_ids=' '.join(c['id'] for c in top),max_sim=max(sims) if sims else '',identical_groups=ident))
rows.sort(key=lambda r:r['first_dm'])
with open('threads.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
by=collections.defaultdict(lambda:[0,0])
for r in rows:
    m=r['first_dm'][:7]; by[m][0]+=1; by[m][1]+= r['dm_top']>=2
for m in sorted(by): print(m,'threads',by[m][0],'with 2+ top-level dm',by[m][1])
print('max fetched',max(r['n_fetched'] for r in rows))
print('identical any', [r['post_id'] for r in rows if r['identical_groups']])
for r in rows:
    if r['dm_top']>=2: print(r['post_id'][:8],r['dm_top'],r['top_dates'],r['max_sim'],r['n_fetched'])
