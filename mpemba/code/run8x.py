"""L129 primary run: n=3, scale 8, 100k systems (seeds 200-204 x 20k), float64; plus 4x side-by-side with same seeds."""
import sys,json; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, mpemba as M
T=M.temps(1000,300); out={}
for s in [8.0, 4.0]:
  k=ks=m=0
  for seed in range(200,205):
    rng=np.random.default_rng(seed); E,B=M.draw(rng,20000,3,s)
    a2,l2,_=M.float_a2(E,B,T); f,st=M.flags_from_a2(a2); k+=int(f.sum()); ks+=int(st.sum()); m+=20000
  lo,hi=M.wilson(k,m); slo,shi=M.wilson(ks,m)
  out[str(s)]=dict(m=m,mpemba=k,rate=k/m,ci=[float(lo),float(hi)],strong=ks,strong_rate=ks/m,strong_ci=[float(slo),float(shi)])
  print(s,out[str(s)])
json.dump(dict(note='n=3, seeds 200-204 x 20000, log grid 300 pts T in (1,1000], float64 eigh',results=out),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','results_8x_float.json'),'w'),indent=1)
