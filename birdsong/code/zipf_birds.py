"""L89: rank-frequency (Zipf) and brevity law, per bird, Bengalese finch + Java sparrow, English control.
Method fixed in why-log-3 09:17 ET PRE. Decisions written before running (14:4xZ):
 - types used = those with count >=5 (both tests); a bird needs >=4 such types to be fit, else excluded and counted.
 - Sober labels: keep a-z only (drops '-', '0', '@' = non-syllable marks). Koumura: all labels kept.
 - brevity null: primary = type-level permutation (shuffle which type gets which median duration), 1000x, seed 20261221;
   also reported: token-level shuffle (durations shuffled across tokens), which is anti-conservative.
 - scoring: G1,G2 on Bengalese finch birds (cluster BF-fit); G3 on all birds of both species pooled; G4 on Moby Dick.
"""
import glob, json, math, os, random, re, sys, statistics as st, xml.etree.ElementTree as ET
from collections import Counter, defaultdict
DL, OUT = sys.argv[1], sys.argv[2]
SEED = 20261221; NPERM = 1000

def ols(x, y):
    n=len(x); mx=sum(x)/n; my=sum(y)/n
    sxx=sum((a-mx)**2 for a in x); sxy=sum((a-mx)*(b-my) for a,b in zip(x,y)); syy=sum((b-my)**2 for b in y)
    slope=sxy/sxx; r2=(sxy*sxy)/(sxx*syy) if syy>0 else 1.0
    return slope, r2
def rankdata(v):
    o=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v); i=0
    while i<len(o):
        j=i
        while j+1<len(o) and v[o[j+1]]==v[o[i]]: j+=1
        for k in range(i,j+1): r[o[k]]=(i+j)/2+1
        i=j+1
    return r
def spearman(a,b):
    ra,rb=rankdata(a),rankdata(b); n=len(a); ma=sum(ra)/n; mb=sum(rb)/n
    num=sum((x-ma)*(y-mb) for x,y in zip(ra,rb)); den=math.sqrt(sum((x-ma)**2 for x in ra)*sum((y-mb)**2 for y in rb))
    return num/den if den else 0.0

def analyse(tokens, name, rng, maxrank=None, token_null=True):
    """tokens: list of (type, duration)."""
    cnt=Counter(t for t,_ in tokens)
    types=[t for t,c in cnt.most_common() if c>=5]
    res={'name':name,'n_tokens':len(tokens),'n_types_all':len(cnt),'K':len(types)}
    if len(types)<4: res['excluded']=True; return res
    f=[cnt[t] for t in types]; R=list(range(1,len(f)+1))
    if maxrank: f=f[:maxrank]; R=R[:maxrank]
    lr=[math.log10(r) for r in R]; lf=[math.log10(x) for x in f]
    s,r2p=ols(lr,lf); _,r2e=ols(R,lf)
    res.update(slope=round(s,3), r2_power=round(r2p,3), r2_exp=round(r2e,3), exp_beats_power=r2e>r2p,
               zipf_like=(-1.3<=s<=-0.7) and r2p>r2e, top_share=round(f[0]/sum(cnt.values()),3), fit_ranks=len(f))
    # brevity
    tset=set(types); dur=defaultdict(list)
    for t,d in tokens:
        if t in tset: dur[t].append(d)
    med=[st.median(dur[t]) for t in types]; c=[cnt[t] for t in types]
    rho=spearman(c,med); res['rho']=round(rho,3)
    le=0
    for _ in range(NPERM):
        m2=med[:]; rng.shuffle(m2)
        if spearman(c,m2)<=rho: le+=1
    res['p_type']=round(le/NPERM,4); res['brevity_sig']=rho<0 and le/NPERM<0.05
    if token_null:
        toks=[(t,d) for t,d in tokens if t in tset]; ds=[d for _,d in toks]; le=0
        for _ in range(200):
            rng.shuffle(ds); dd=defaultdict(list)
            for (t,_),d in zip(toks,ds): dd[t].append(d)
            if spearman(c,[st.median(dd[t]) for t in types])<=rho: le+=1
        res['p_token']=round(le/200,4)
    return res

rng=random.Random(SEED); birds=[]
# Bengalese finch, Koumura & Okanoya (32 kHz sample counts)
for f in sorted(glob.glob(f'{DL}/bf/koumura_Bird*.xml'), key=lambda p:int(re.findall(r'Bird(\d+)',p)[0])):
    root=ET.parse(f).getroot(); toks=[]
    for n in root.iter('Note'): toks.append((n.find('Label').text, int(n.find('Length').text)/32000))
    birds.append(('bengalese', 'koumura_'+re.findall(r'(Bird\d+)',f)[0], toks))
# Bengalese finch, Nicholson/Queen/Sober (one day each)
for d in sorted(glob.glob(f'{DL}/bf/sober_*')):
    toks=[]
    for f in sorted(glob.glob(d+'/**/*.csv', recursive=True)):
        for line in open(f).read().splitlines()[1:]:
            a,b,l=line.split(',')
            if re.fullmatch('[a-z]',l): toks.append((l,float(b)-float(a)))
    birds.append(('bengalese','sober_'+os.path.basename(d)[6:],toks))
# Java sparrow (ZLAvian package data, Lewis et al.)
js=json.load(open(f'{DL}/java_sparrow_notes.json')); per=defaultdict(list)
for d,n,i in zip(js['duration'],js['note'],js['ID']): per[i].append((n,d/1000))
for i in sorted(per): birds.append(('java_sparrow',i,per[i]))

rows=[]
for sp,name,toks in birds:
    r=analyse(toks,name,rng); r['species']=sp; rows.append(r)
pop=analyse([(n,d/1000) for d,n in zip(js['duration'],js['note'])],'java_sparrow_ALL_pooled',rng); pop['species']='java_sparrow_pooled'

# English control: Moby Dick (NLTK Gutenberg copy), words lowercased letters only, duration = letter count
txt=open(f'{DL}/moby.txt',encoding='utf-8').read().lower(); words=re.findall(r'[a-z]+',txt)
etoks=[(w,len(w)) for w in words]
eng=analyse(etoks,'moby_ranks_1_1000',rng,maxrank=1000,token_null=False)
bf_K=st.median([r['K'] for r in rows if r['species']=='bengalese' and not r.get('excluded')])
engK=analyse(etoks,f'moby_ranks_1_{int(bf_K)}',rng,maxrank=int(bf_K),token_null=False)
engall=analyse(etoks,'moby_all_ranks_count5plus',rng,token_null=False)

def summ(sp):
    R=[r for r in rows if r['species']==sp and not r.get('excluded')]
    return {'species':sp,'birds_fit':len(R),'birds_excluded':sum(1 for r in rows if r['species']==sp and r.get('excluded')),
            'median_K':st.median(r['K'] for r in R),'median_slope':round(st.median(r['slope'] for r in R),3),
            'slope_range':[min(r['slope'] for r in R),max(r['slope'] for r in R)],
            'exp_beats_power':sum(r['exp_beats_power'] for r in R),'zipf_like':sum(r['zipf_like'] for r in R),
            'median_rho':round(st.median(r['rho'] for r in R),3),'brevity_sig_type':sum(r['brevity_sig'] for r in R),
            'brevity_sig_token':sum(1 for r in R if r['rho']<0 and r['p_token']<0.05),'rho_negative':sum(r['rho']<0 for r in R)}
out={'birds':rows,'java_pooled':pop,'english':[eng,engK,engall],'summary':[summ('bengalese'),summ('java_sparrow')]}
json.dump(out,open(OUT,'w'),indent=1)
for s in out['summary']: print(s)
print('java pooled',{k:pop[k] for k in ('K','slope','r2_power','r2_exp','rho','p_type','p_token')})
for e in out['english']: print(e['name'],{k:e.get(k) for k in ('fit_ranks','slope','r2_power','r2_exp','rho','p_type','brevity_sig')})
for r in rows:
    if r['species']=='bengalese': print(r['name'],{k:r.get(k) for k in ('n_tokens','K','slope','r2_power','r2_exp','top_share','rho','p_type','p_token')})
