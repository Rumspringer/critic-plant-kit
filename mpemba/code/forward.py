"""Forward-in-time check (as in the Dec 22 comment, at 8x): for flagged 3-state systems, take the pair
(T_warm < T_hot) with the biggest |a2| reversal, evolve both exactly at 60 digits (full eigen expansion,
all modes) and compare L1 distance to the bath at t=0, 8 tau and 16 tau, tau = 1/|lambda2|."""
import sys,json; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, mpmath as mpm, mpemba as M
mpm.mp.dps=60
scale=float(sys.argv[1]); K=int(sys.argv[2]); seed=int(sys.argv[3])
T=M.temps(1000,300)
rng=np.random.default_rng(seed); E,B=M.draw(rng,20000,3,scale)
a2,_,_=M.float_a2(E,B,T); f,_=M.flags_from_a2(a2)
idx=np.where(f)[0][:K]
def boltz(Em,t):
  w=[mpm.exp(-e/t) for e in Em]; z=mpm.fsum(w); return [x/z for x in w]
res=dict(scale=scale,seed=seed,K=len(idx),start_farther=0,closer_8=0,closer_16=0)
for i in idx:
  A=np.abs(a2[i]); rm=np.maximum.accumulate(A)
  j=int(np.argmax(rm-A))            # hot index with biggest drop below running max
  w_=int(np.argmax(A[:j+1]))        # warm index = where that running max was set
  Tw,Th=T[w_],T[j]
  n=3; Em=[mpm.mpf(float(x)) for x in E[i]]
  S=mpm.matrix(n,n)
  for a in range(n):
    tot=0
    for b in range(n):
      if a==b: continue
      bb=mpm.mpf(float(B[i,a,b])); S[a,b]=mpm.exp(-(bb-(Em[a]+Em[b])/2)); tot+=mpm.exp(-(bb-Em[a]))
    S[a,a]=-tot
  lam,V=mpm.eigsy(S)
  pi=boltz(Em,1); sq=[mpm.sqrt(x) for x in pi]
  order=sorted(range(n),key=lambda k:lam[k]); tau=1/abs(lam[order[-2]])
  def dist(p,t):
    x=[p[a]/sq[a] for a in range(n)]
    c=[mpm.fsum(V[a,k]*x[a] for a in range(n)) for k in range(n)]
    y=[mpm.fsum(c[k]*mpm.exp(lam[k]*t)*V[a,k] for k in range(n)) for a in range(n)]
    q=[y[a]*sq[a] for a in range(n)]
    return mpm.fsum(abs(q[a]-pi[a]) for a in range(n))
  pw,ph=boltz(Em,mpm.mpf(Tw)),boltz(Em,mpm.mpf(Th))
  res['start_farther']+=int(dist(ph,0)>dist(pw,0))
  res['closer_8']+=int(dist(ph,8*tau)<dist(pw,8*tau))
  res['closer_16']+=int(dist(ph,16*tau)<dist(pw,16*tau))
print(json.dumps(res))
json.dump(res,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',f'forward_s{int(scale)}.json'),'w'),indent=1)
