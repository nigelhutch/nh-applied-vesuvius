from statistics import median
from itertools import product
from fractions import Fraction
N=[n for n in product((-1,0,1),repeat=3) if any(n) and next(v for v in n if v)!=-1]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def ablation(c,mask,ct,method):
 q=c.Q
 assert q in mask
 pts=[p for p in mask if p!=q and max(abs(a-b) for a,b in zip(p,q))<=2]
 m=len(pts)
 if m<6:return None,'few_points'
 def fit(n):
  vs=[dot(p,n) for p in pts]; total=sum(vs); k=dot(n,n)
  return Fraction(m*sum(v*v for v in vs)-total*total,m*m*k),total
 scores={n:fit(n) for n in N}
 best=min(v[0] for v in scores.values())
 ns=[n for n in N if scores[n][0]==best]
 if len(ns)!=1 or best>Fraction(1,2):return None,'normal_ambiguous'
 n=ns[0]; total=scores[n][1]
 def dist(p):return (m*dot(p,n)-total)**2
 opts=[q]+[c.add(q,d) for d in c.D if c.add(q,d) not in mask]
 low=min(map(dist,opts)); winners=[p for p in opts if dist(p)==low]
 if low>=dist(q) or len(winners)!=1:return None,'plane'
 t=winners[0]
 if method=='robust_ct':
  tangent=[v for v in product((-1,0,1),repeat=3) if dot(v,n)==0]
  def curvature(p):
   return abs(ct[c.add(p,n)]+ct[c.add(p,tuple(-v for v in n))]-2*ct[p])
  def robust(p):return median(curvature(c.add(p,v)) for v in tangent)
  if robust(t)<robust(q):return None,'robust_ct'
 elif method!='plane_only':raise ValueError(method)
 if not c.gate(mask,(mask-{q})|{t},q,t):return None,'topology'
 return t,method+'_edit'
