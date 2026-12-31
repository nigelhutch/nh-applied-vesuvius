# Candidate and matched comparator; local 7^3 coordinates ZYX.
D=((-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1))
Q=(3,3,3)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def boundary(p):return 0 in p or 6 in p
def components(points):
    left=set(points); groups={}
    while left:
        seed=min(left); left.remove(seed); stack=[seed]; groups[seed]=seed
        while stack:
            p=stack.pop()
            for d in D:
                n=add(p,d)
                if n in left:
                    left.remove(n);groups[n]=seed;stack.append(n)
    return groups
def gate(before,after,q,t):
    if q not in before or t in before or q==t:return False
    if before^after!={q,t} or boundary(q) or boundary(t):return False
    a,b=components(before),components(after)
    seen={}
    for p in before:
        if boundary(p):
            old,new=a[p],b[p]
            if new in seen and seen[new]!=old:return False
            seen[new]=old
    return True
def proposal(mask,ct,method):
    assert Q in mask
    options=[Q]+[add(Q,d) for d in D if add(Q,d) not in mask]
    def edge(p):
        return sum(abs(ct[add(p,D[i])]-ct[add(p,D[i+1])]) for i in (0,2,4))
    if method=='identity':return None,'identity'
    if method=='nearest':
        t=max(options,key=edge)
    elif method=='candidate':
        def support(p):return sum(add(p,d) in mask and add(p,d)!=Q for d in D)
        best=max(map(support,options)); winners=[p for p in options if support(p)==best]
        if best<=support(Q) or len(winners)!=1:return None,'support'
        t=winners[0]
        if edge(t)<edge(Q):return None,'edge'
    else:raise ValueError(method)
    if t==Q:return None,'identity'
    after=(mask-{Q})|{t}
    if not gate(mask,after,Q,t):return None,'topology'
    return t,'edit'
