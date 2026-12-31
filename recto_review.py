"""Private V-001 review adapter: single suspected site, binary recto TIFF, ZYX."""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image
import plane_frozen as plane
import topology_frozen as topology

def sha(data): return hashlib.sha256(data).hexdigest()
def filehash(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def check_modules():
    base=Path(__file__).resolve().parent
    for name,expected in [('plane_frozen.py','366791a200367dbe390ae396c4fd2829a3d9f9b34cc8da72b9e15a3bd5e4410c'),('topology_frozen.py','e9244072fb569dc9c843f8bffb5317e195dee05c9b98c9927982c9e3db5cd758')]:
        if filehash(base/name)!=expected: raise ValueError('frozen module hash mismatch')
def neighborhood(path,q,expected):
    if filehash(path)!=expected: raise ValueError('source SHA256 mismatch')
    z,y,x=q
    buf=bytearray()
    with Image.open(path) as im:
        if im.format!='TIFF' or im.mode!='L': raise ValueError('expected 8-bit grayscale TIFF')
        w,h=im.size; n=im.n_frames
        if not (3<=z<n-3 and 3<=y<h-3 and 3<=x<w-3): raise ValueError('query requires complete 7-cube')
        for k in range(z-3,z+4):
            im.seek(k)
            if im.mode!='L' or im.size!=(w,h): raise ValueError('inconsistent page layout')
            buf.extend(im.crop((x-3,y-3,x+4,y+4)).tobytes())
    if set(buf)-{0,1}: raise ValueError('neighborhood must contain only labels 0 and 1')
    if filehash(path)!=expected: raise ValueError('source changed')
    return bytes(buf),(n,h,w)
def index(p): return (p[0]*7+p[1])*7+p[2]
def cas(raw,entries):
    if len(raw)!=343 or set(raw)-{0,1}: raise ValueError('invalid local buffer')
    seen=set()
    for p,a,b in entries:
        if len(p)!=3 or any(type(v)!=int or not 0<=v<7 for v in p): raise ValueError('invalid address')
        i=index(p)
        if i in seen or type(a)!=int or type(b)!=int or {a,b}!={0,1} or raw[i]!=a: raise ValueError('CAS refused')
        seen.add(i)
    out=bytearray(raw)
    for p,a,b in entries: out[index(p)]=b
    return bytes(out)
def propose(path,q,expected):
    check_modules()
    raw,shape=neighborhood(path,q,expected)
    mask={(z,y,x) for z in range(7) for y in range(7) for x in range(7) if raw[index((z,y,x))]}
    if topology.Q not in mask: t,reason=None,'query_not_foreground'
    else: t,reason=plane.ablation(topology,mask,None,'plane_only')
    entries=[] if t is None else [(topology.Q,1,0),(t,0,1)]
    after=cas(raw,entries)
    assert cas(after,[(p,b,a) for p,a,b in entries])==raw
    origin=tuple(v-3 for v in q)
    global_entries=[[list(tuple(a+b for a,b in zip(p,origin))),old,new] for p,old,new in entries]
    return dict(schema='NH_APPLIED_RECTO_REVIEW_PATCH_V1',status='ABSTAIN' if t is None else 'PROPOSED',reason=reason,shape_zyx=shape,query_zyx=q,local_origin_zyx=origin,source_sha256=expected,local_before_sha256=sha(raw),local_after_sha256=sha(after),entries_zyx_before_after=global_entries,rollback_zyx_before_after=[[p,b,a] for p,a,b in global_entries],source_modified=False)
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('label_tiff',type=Path)
    a.add_argument('--query',nargs=3,type=int,required=True,metavar=('Z','Y','X'))
    a.add_argument('--sha256',required=True)
    a.add_argument('--output',type=Path,required=True)
    args=a.parse_args()
    result=propose(args.label_tiff,tuple(args.query),args.sha256)
    with args.output.open('x') as f: json.dump(result,f,indent=2);f.write('\n')
if __name__=='__main__': main()
