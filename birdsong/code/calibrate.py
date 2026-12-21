"""L90 calibration (after critic): can the L89 test detect a true Zipf source at bird sizes? And English letters as a second control.
For each fit bird: draw n_tokens from a finite Zipf (s=1) over that bird's total type count, 20 draws, same analyse()."""
import json, random, re, sys, importlib.util
spec=importlib.util.spec_from_file_location('z', __import__('os').path.join(__import__('os').path.dirname(__file__),'zipf_lib.py')); z=importlib.util.module_from_spec(spec); spec.loader.exec_module(z)
res=json.load(open(sys.argv[1])); rng=random.Random(20261221)
out={'zipf_source':[], 'letters':None}
passes=tot=0; slopes=[]
for b in res['birds']:
    if b.get('excluded'): continue
    K=b['n_types_all']; N=b['n_tokens']; w=[1/r for r in range(1,K+1)]
    for d in range(20):
        toks=[(str(t),1.0) for t in rng.choices(range(K),weights=w,k=N)]
        r=z.analyse(toks,'sim',rng,brevity=False)
        if r.get('excluded'): continue
        tot+=1; passes+=r['zipf_like']; slopes.append(r['slope'])
    out['zipf_source'].append({'bird':b['name'],'K':K,'N':N})
slopes.sort()
out['zipf_summary']={'draws':tot,'pass':passes,'pass_rate':round(passes/tot,3),'median_slope':slopes[len(slopes)//2]}
txt=open(sys.argv[2],encoding='utf-8').read().lower()
out['letters']=z.analyse([(c,1.0) for c in re.findall('[a-z]',txt)],'moby_letters',rng,brevity=False)
json.dump(out,open(sys.argv[3],'w'),indent=1)
print(out['zipf_summary']); print({k:out['letters'][k] for k in ('K','slope','r2_power','r2_exp','zipf_like')})
