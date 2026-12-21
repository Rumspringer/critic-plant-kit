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

def analyse(tokens, name, rng, maxrank=None, token_null=True, brevity=True):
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
    if not brevity: return res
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

