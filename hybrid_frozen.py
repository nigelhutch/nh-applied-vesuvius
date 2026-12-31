# Conservative partial-preserving union of frozen proposals.
from itertools import product
def propose(mask,qs,group,base,ridge):
    b,br=group.baseline(mask,qs,base,ridge)
    j,jr=group.propose(mask,qs)
    if j==qs:return b,'baseline_fallback'
    if any(t!=q and t!=u for q,t,u in zip(qs,b,j)):
        return b,'baseline_conflict'
    if not group.valid(mask,qs,j):return b,'baseline_gate'
    # Preserve all baseline moves; never adopt a contradictory joint assignment.
    return j,'joint_extension'
