"""NH Applied: read-only TIFF / dense uncompressed Zarr v2 ZipStore review.
The three frozen research methods remain unchanged. ZYX coordinates.
"""
import argparse, hashlib, json, math, os, zipfile
from pathlib import Path
from contextlib import ExitStack
from itertools import product
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("OMP_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1")
import numpy as np
from PIL import Image
import topology_frozen as base
import plane_frozen as plane
import ridge_frozen as ridge
import ridge_zero_frozen as ridge_zero
import group_frozen as group
import hybrid_frozen as hybrid

PINS = {
    "topology_frozen.py":"e9244072fb569dc9c843f8bffb5317e195dee05c9b98c9927982c9e3db5cd758",
    "plane_frozen.py":"366791a200367dbe390ae396c4fd2829a3d9f9b34cc8da72b9e15a3bd5e4410c",
    "ridge_frozen.py":"93f3505e18a20ac91bca90b3db99779fc4b319ccf556ddb769d12a1a612b267a",
    "ridge_zero_frozen.py":"c80d162e5ddb46a2c39ffc00d44075b8619b4dc51002e74d34f35e899a09889f",
    "group_frozen.py":"f710eb76f5864540ec0b64737d979ac05bc54cb5bb7f0e59fd8b10621c49e5d5",
    "hybrid_frozen.py":"d65fabf577f0d5cc9a9249b06df87469521daeb1d4933119e62ec8acab73c6de",
}
def digest(raw):
    return hashlib.sha256(raw).hexdigest()
def filehash(path):
    with open(path,"rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()
def check_source(path,expected):
    if filehash(path)!=expected:
        raise ValueError("source SHA-256 mismatch")
def verify_modules():
    for name,expected in PINS.items():
        check_source(Path(__file__).resolve().parent/name,expected)
def bounds(shape,origin,side):
    if len(shape)!=3 or len(origin)!=3 or any(a<0 or a+side>n for a,n in zip(origin,shape)):
        raise ValueError("complete local context required")
class TiffReader:
    def __init__(self,path):
        self.im=Image.open(path)
        try:
            if self.im.format!="TIFF" or self.im.mode!="L":
                raise ValueError("expected uint8 grayscale TIFF")
            self.shape=(self.im.n_frames,self.im.height,self.im.width)
        except BaseException:
            self.im.close()
            raise
    def __enter__(self): return self
    def __exit__(self,*args): self.im.close()
    def cube(self,origin,side):
        bounds(self.shape,origin,side)
        z,y,x=origin
        pages=[]
        for k in range(z,z+side):
            self.im.seek(k)
            if self.im.mode!="L" or self.im.size!=(self.shape[2],self.shape[1]):
                raise ValueError("inconsistent TIFF pages")
            pages.append(np.asarray(self.im.crop((x,y,x+side,y+side)),dtype=np.uint8))
        return np.stack(pages)
class ZarrZip:
    """A deliberately restricted, codec-free subset of the Zarr v2 specification."""
    def __init__(self,path):
        self.zf=zipfile.ZipFile(path,"r")
        try:
            names=self.zf.namelist()
            self.names=set(names)
            if len(names)!=len(self.names):
                raise ValueError("duplicate ZIP members")
            if json.loads(self.zf.read(".zgroup")).get("zarr_format")!=2:
                raise ValueError("expected Zarr v2 root group")
        except BaseException:
            self.zf.close()
            raise
    def __enter__(self): return self
    def __exit__(self,*args): self.zf.close()
    def array(self,name):
        return ZarrArray(self,name)
class ZarrArray:
    def __init__(self,store,name):
        if not name or any(p in ("",".","..") for p in name.split("/")) or "\\" in name:
            raise ValueError("invalid array path")
        self.store,self.name=store,name
        m=json.loads(store.zf.read(name+"/.zarray"))
        if (m.get("zarr_format")!=2 or m.get("dtype")!="|u1" or m.get("order")!="C"
            or m.get("compressor") is not None or m.get("filters") is not None
            or m.get("fill_value")!=0 or m.get("dimension_separator",".")!="."):
            raise ValueError("unsupported Zarr metadata: require dense uint8 C-order, no codec/filter, zero fill, dot keys")
        self.shape=tuple(m["shape"]); self.chunks=tuple(m["chunks"])
        if len(self.shape)!=3 or len(self.chunks)!=3 or any(type(x)!=int or x<=0 for x in self.shape+self.chunks):
            raise ValueError("expected positive three-dimensional shape/chunks")
        attrs=json.loads(store.zf.read(name+"/.zattrs")) if name+"/.zattrs" in store.names else {}
        if "_ARRAY_DIMENSIONS" in attrs and attrs["_ARRAY_DIMENSIONS"]!=["z","y","x"]:
            raise ValueError("array axes are not ZYX")
        # The interface explicitly declares ZYX. Require full dense chunk coverage.
        grid=tuple(math.ceil(n/c) for n,c in zip(self.shape,self.chunks))
        if math.prod(grid)>len(store.names):
            raise ValueError("missing chunks")
        expected={name+"/"+".".join(map(str,p)) for p in product(*(range(n) for n in grid))}
        actual={n for n in store.names if n.startswith(name+"/") and n not in {name+"/",name+"/.zarray",name+"/.zattrs"}}
        if expected!=actual:
            raise ValueError("missing or unexpected array chunks")
    def cube(self,origin,side):
        bounds(self.shape,origin,side)
        stop=tuple(a+side for a in origin)
        out=np.empty((side,)*3,dtype=np.uint8)
        ranges=[range(a//c,(b-1)//c+1) for a,b,c in zip(origin,stop,self.chunks)]
        for coord in product(*ranges):
            key=self.name+"/"+".".join(map(str,coord))
            expected=math.prod(self.chunks)
            if self.store.zf.getinfo(key).file_size!=expected:
                raise ValueError("incorrect chunk byte length")
            raw=self.store.zf.read(key)
            if len(raw)!=expected:
                raise ValueError("incorrect chunk bytes")
            ch=np.frombuffer(raw,dtype=np.uint8).reshape(self.chunks)
            basepos=tuple(a*c for a,c in zip(coord,self.chunks))
            lo=tuple(max(a,b) for a,b in zip(origin,basepos))
            hi=tuple(min(a,b+c) for a,b,c in zip(stop,basepos,self.chunks))
            dest=tuple(slice(a-o,b-o) for a,b,o in zip(lo,hi,origin))
            src=tuple(slice(a-o,b-o) for a,b,o in zip(lo,hi,basepos))
            out[dest]=ch[src]
        return out
def cas(raw,side,entries):
    if len(raw)!=side**3 or set(raw)-{0,1}:
        raise ValueError("invalid binary local buffer")
    idx=[];seen=set()
    for p,a,b in entries:
        if len(p)!=3 or any(type(v)!=int or not 0<=v<side for v in p):
            raise ValueError("invalid patch coordinates")
        i=(p[0]*side+p[1])*side+p[2]
        if i in seen or type(a)!=int or type(b)!=int or {a,b}!={0,1} or raw[i]!=a:
            raise ValueError("CAS refused")
        idx.append((i,b));seen.add(i)
    out=bytearray(raw)
    for i,b in idx:out[i]=b
    return bytes(out)
def review(path,expected,method,queries,fmt="tiff",ct_path=None,ct_sha=None,label_array="labels",ct_array="ct"):
    verify_modules()
    path=Path(path)
    qs=tuple(tuple(q) for q in queries)
    if method not in ("plane","ridge","hybrid"):
        raise ValueError("unknown method")
    if any(len(q)!=3 or any(type(v)!=int for v in q) for q in qs):
        raise ValueError("query must be integer ZYX")
    if method=="hybrid":
        if len(qs)!=2 or sum(abs(a-b) for a,b in zip(*qs))!=1:
            raise ValueError("hybrid requires two distinct axially adjacent queries")
        side=9
    else:
        if len(qs)!=1:raise ValueError("single query required")
        side=7
    origin=tuple(v-side//2 for v in qs[0])
    local=tuple(tuple(v-o for v,o in zip(q,origin)) for q in qs)
    check_source(path,expected)
    with ExitStack() as stack:
        if fmt=="tiff":
            labels=stack.enter_context(TiffReader(path))
            if method=="ridge":
                if ct_path is None or ct_sha is None:
                    raise ValueError("ridge TIFF needs paired CT and its SHA-256")
                check_source(ct_path,ct_sha)
                ct=stack.enter_context(TiffReader(ct_path))
        elif fmt=="zarr-zip":
            store=stack.enter_context(ZarrZip(path))
            labels=store.array(label_array)
            if method=="ridge":ct=store.array(ct_array)
        else: raise ValueError("unknown format")
        if method=="ridge" and ct.shape!=labels.shape:
            raise ValueError("CT/label dimensions differ")
        arr=labels.cube(origin,side)
        raw=arr.tobytes()
        if set(raw)-{0,1}:raise ValueError("labels must be binary in local context")
        mask={tuple(int(x) for x in p) for p in np.argwhere(arr==1)}
        if not all(q in mask for q in local):
            targets=local;reason="query_not_foreground"
        elif method=="plane":
            t,reason=plane.ablation(base,mask,None,"plane_only")
            targets=(local[0] if t is None else t,)
        elif method=="ridge":
            c=ct.cube(origin,side)
            values={p:int(c[p]) for p in product(range(side),repeat=3)}
            t,reason=ridge.proposal(base,mask,values)
            targets=(local[0] if t is None else t,)
        else:
            targets,reason=hybrid.propose(mask,local,group,base,ridge_zero)
            if not group.valid(mask,local,targets):
                raise ValueError("hybrid target gate refused")
        shape=labels.shape
    entries=[]
    for q,t in zip(local,targets):
        if q!=t: entries.extend([(q,1,0),(t,0,1)])
    after=cas(raw,side,entries)
    inverse=[(p,b,a) for p,a,b in entries]
    if cas(after,side,inverse)!=raw:raise ValueError("inverse mismatch")
    check_source(path,expected)
    if method=="ridge" and fmt=="tiff":check_source(ct_path,ct_sha)
    def coords(es):return [[list(tuple(v+o for v,o in zip(p,origin))),a,b] for p,a,b in es]
    return dict(schema="NH_APPLIED_RECTO_REVIEW_PATCH_V2",method=method,format=fmt,axes="zyx",
        status="PROPOSED" if entries else "ABSTAIN",reason=reason,
        shape_zyx=list(shape),query_zyx=[list(q) for q in qs],local_origin_zyx=list(origin),
        local_shape_zyx=[side]*3,source_sha256=expected,source_ct_sha256=ct_sha if method=="ridge" and fmt=="tiff" else None,
        label_array=label_array if fmt=="zarr-zip" else None,ct_array=ct_array if fmt=="zarr-zip" and method=="ridge" else None,
        local_before_sha256=digest(raw),local_after_sha256=digest(after),
        entries_zyx_before_after=coords(entries),rollback_zyx_before_after=coords(inverse),source_modified=False)
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("source",type=Path)
    a.add_argument("--format",choices=("tiff","zarr-zip"),default="tiff")
    a.add_argument("--method",choices=("plane","ridge","hybrid"),required=True)
    a.add_argument("--query",nargs=3,type=int,action="append",required=True,metavar=("Z","Y","X"))
    a.add_argument("--sha256",required=True)
    a.add_argument("--ct",type=Path);a.add_argument("--ct-sha256")
    a.add_argument("--label-array",default="labels");a.add_argument("--ct-array",default="ct")
    a.add_argument("--axes",choices=("zyx",),required=True,help="explicit source axis declaration")
    a.add_argument("--output",type=Path,required=True)
    args=a.parse_args()
    result=review(args.source,args.sha256,args.method,args.query,args.format,args.ct,args.ct_sha256,args.label_array,args.ct_array)
    with args.output.open("x") as f:json.dump(result,f,indent=2);f.write("\n")
if __name__=="__main__": main()
