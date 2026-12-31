import numpy as np
from itertools import product,combinations
D=((-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def dist(a,b):return max(abs(x-y) for x,y in zip(a,b))
def boundary(p):return any(x in (0,8) for x in p)
def interior(p):return all(0<x<8 for x in p)
def pairs(mask):
    remaining=set(mask); result=set()
    while remaining:
        start=remaining.pop(); stack=[start]; edge=[]
        while stack:
            p=stack.pop()
            if boundary(p):edge.append(p)
            for d in D:
                n=add(p,d)
                if n in remaining:remaining.remove(n);stack.append(n)
        result.update(combinations(sorted(edge),2))
    return result
def valid(mask,qs,ts):
    if len(qs)!=2 or len(set(qs))!=2 or len(set(ts))!=2:return False
    if not all(q in mask and interior(q) for q in qs):return False
    if not all(interior(t) and (t==q or (t not in mask and sum(abs(a-b) for a,b in zip(q,t))==1)) for q,t in zip(qs,ts)):return False
    return pairs(mask)==pairs((mask-set(qs))|set(ts))
def support(mask,qs,ts):
    fixed=mask-set(qs)
    return sum(add(t,d) in fixed for t in ts for d in D)
def propose(mask,qs):
    qs=tuple(qs)
    if len(qs)!=2 or len(set(qs))!=2 or sum(abs(a-b) for a,b in zip(*qs))!=1:return qs,'invalid_group'
    pts=np.array(sorted(p for p in mask-set(qs) if min(dist(p,q) for q in qs)<=2),dtype=float)
    if len(pts)<8:return qs,'few_support'
    m=pts.mean(axis=0);v=pts-m
    eig,axes=np.linalg.eigh(v.T@v/len(v))
    if eig[0]>.5 or eig[1]-eig[0]<.2:return qs,'ambiguous_normal'
    n=axes[:,0];k=int(np.argmin(abs(n)));u=np.eye(3)[k]-n*n[k];u/=np.linalg.norm(u);w=np.cross(n,u)
    def features(v):
        a=v@u;b=v@w
        return np.stack((np.ones_like(a),a,b,a*a,a*b,b*b),axis=-1)
    X=features(v)
    if np.linalg.matrix_rank(X)<6:return qs,'rank'
    coef=np.linalg.solve(X.T@X+np.diag([0,.1,.1,2,2,2]),X.T@(v@n))
    def residual(t):
        v=np.asarray(t,dtype=float)-m
        return float(abs(v@n-features(v)@coef))
    options=[[q]+[add(q,d) for d in D if add(q,d) not in mask and interior(add(q,d))] for q in qs]
    ident=sum(map(residual,qs))/2; oldsupport=support(mask,qs,qs)
    ranked=[]
    for ts in product(*options):
        if not valid(mask,qs,ts):continue
        if ts!=qs and support(mask,qs,ts)<=oldsupport:continue
        ranked.append((sum(map(residual,ts))/2,ts))
    ranked.sort()
    if len(ranked)<2:return qs,'no_alternative'
    s,ts=ranked[0]
    if ts==qs or ident-s<.20 or ranked[1][0]-s<.08:return qs,'ambiguous_score'
    return ts,'joint_edit'
def baseline(mask,qs,base,ridge):
    ts=[]
    for q in qs:
        crop={tuple(p[i]-q[i]+3 for i in range(3)) for p in mask if dist(p,q)<=3}
        ct=dict.fromkeys(product(range(7),repeat=3),0)
        t,reason=ridge.proposal(base,crop,ct)
        ts.append(q if t is None else tuple(q[i]+t[i]-3 for i in range(3)))
    ts=tuple(ts)
    if ts==tuple(qs):return tuple(qs),'individual_abstain'
    if not valid(mask,qs,ts) or support(mask,qs,ts)<=support(mask,qs,qs):return tuple(qs),'joint_gate'
    return ts,'individual_proposals'
