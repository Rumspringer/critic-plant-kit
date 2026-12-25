"""How deep does the |a2| reversal have to be? Rate by minimum relative dip below running max, n=3, seeds 200-204 x 20k."""
import sys,json; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, mpemba as M
T=M.temps(1000,300); rts=[1e-9,1e-3,1e-2,1e-1]; out={}
for s in [1.0,2.0,4.0,8.0]:
  cnt={r:0 for r in rts}; m=0
  for seed in range(200,205):
    rng=np.random.default_rng(seed); E,B=M.draw(rng,20000,3,s)
    a2,_,_=M.float_a2(E,B,T)
    for r in rts: cnt[r]+=int(M.flags_from_a2(a2,r)[0].sum())
    m+=20000
  out[str(s)]={str(r):cnt[r]/m for r in rts}; print(s,out[str(s)])
json.dump(dict(note='rate with reversal depth at least rtol (relative to running max); n=3, seeds 200-204 x 20k',results=out),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','depth.json'),'w'),indent=1)
