"""Directional ridge / quadratic normal surface proposal, 7^3 ZYX."""
import numpy as np
from itertools import combinations,product
def boundary_pairs(base,points):
    groups=base.components(points)
    b=sorted(p for p in points if base.boundary(p))
    return {(x,y) for x,y in combinations(b,2) if groups[x]==groups[y]}
def proposal(base,mask,ct):
    q=base.Q
    pts=np.array(sorted(p for p in mask if p!=q and max(abs(a-b) for a,b in zip(p,q))<=2),dtype=float)
    if len(pts)<8:return None,"few_support"
    m=pts.mean(axis=0); v=pts-m
    eig,axes=np.linalg.eigh(v.T@v/len(v))
    if eig[0]>0.5 or eig[1]-eig[0]<0.2:return None,"ambiguous_normal"
    n=axes[:,0]; tangent=axes[:,1:]
    # Deterministic tangent frame: project least-aligned coordinate axis.
    k=int(np.argmin(abs(n))); u=np.eye(3)[k]-n*n[k];u/=np.linalg.norm(u)
    w=np.cross(n,u); tangent=np.column_stack((u,w))
    def features(v):
        a,b=(v@tangent).T
        return np.stack((np.ones_like(a),a,b,a*a,a*b,b*b),axis=-1)
    X=features(v); coef=np.linalg.solve(X.T@X+np.diag([0,.1,.1,2,2,2]),X.T@(v@n))
    def interp(p):
        lo=np.floor(p).astype(int); f=p-lo; val=0.
        for d in product((0,1),repeat=3):
            weight=float(np.prod(np.where(d,f,1-f)))
            if weight: val+=weight*ct[tuple(lo+np.array(d))]
        return val
    def score(p):
        x=np.array(p,dtype=float); v=x-m
        geom=abs(v@n-features(v)@coef)
        ridge=abs(interp(x+n)+interp(x-n)-2*ct[p])/510.
        return float(geom-.15*ridge)
    opts=[q]+[base.add(q,d) for d in base.D if base.add(q,d) not in mask]
    ordered=sorted((score(p),p) for p in opts)
    s,t=ordered[0]
    if t==q or score(q)-s<.20 or ordered[1][0]-s<.08:return None,"ambiguous_score"
    def support(p):return sum(base.add(p,d) in mask and base.add(p,d)!=q for d in base.D)
    if support(t)<=support(q):return None,"support"
    after=(mask-{q})|{t}
    if not base.gate(mask,after,q,t) or boundary_pairs(base,mask)!=boundary_pairs(base,after):return None,"topology"
    return t,"ridge_quadratic_edit"
