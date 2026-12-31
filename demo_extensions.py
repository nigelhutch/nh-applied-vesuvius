"""Independent operational tests on new synthetic fixtures, not scroll evaluation."""
import os
os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
import json, tempfile, hashlib, zipfile, subprocess, sys
from pathlib import Path
from itertools import product
import numpy as np
from PIL import Image
import recto_extensions as app
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def tiff(path,a):
    pages=[Image.fromarray(x) for x in a]
    pages[0].save(path,save_all=True,append_images=pages[1:],compression="tiff_lzw")
def zarrzip(path,arrays,missing=False,bad_axes=False):
    chunks=(4,5,6)
    with zipfile.ZipFile(path,"x",compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr(".zgroup",json.dumps({"zarr_format":2}))
        z.writestr(".zattrs","{}")
        for name,a in arrays.items():
            z.writestr(name+"/.zarray",json.dumps(dict(zarr_format=2,shape=list(a.shape),chunks=list(chunks),dtype="|u1",order="C",compressor=None,filters=None,fill_value=0,dimension_separator=".")))
            z.writestr(name+"/.zattrs",json.dumps({"_ARRAY_DIMENSIONS":["x","y","z"] if bad_axes else ["z","y","x"]}))
            for coord in product(*(range((n+c-1)//c) for n,c in zip(a.shape,chunks))):
                if missing and name=="labels" and coord==(0,0,0):continue
                start=tuple(v*c for v,c in zip(coord,chunks))
                src=tuple(slice(v,min(v+c,n)) for v,c,n in zip(start,chunks,a.shape))
                ch=np.zeros(chunks,dtype=np.uint8); block=a[src]
                ch[tuple(slice(0,v) for v in block.shape)]=block
                z.writestr(name+"/"+".".join(map(str,coord)),ch.tobytes())
def oracle(a,entries):
    out=a.copy();seen=set()
    for p,old,new in entries:
        p=tuple(p)
        assert p not in seen and int(a[p])==old and old!=new
        seen.add(p);out[p]=new
    return out
def check(r,observed,reference,expect_edit):
    assert r["status"]==("PROPOSED" if expect_edit else "ABSTAIN"),r
    after=oracle(observed,r["entries_zyx_before_after"])
    assert np.array_equal(after,reference),r
    assert np.array_equal(oracle(after,r["rollback_zyx_before_after"]),observed)
    o=r["local_origin_zyx"];s=r["local_shape_zyx"];sl=tuple(slice(a,a+b) for a,b in zip(o,s))
    assert hashlib.sha256(observed[sl].tobytes()).hexdigest()==r["local_before_sha256"]
    assert hashlib.sha256(after[sl].tobytes()).hexdigest()==r["local_after_sha256"]
    assert r["source_modified"] is False
def rejects(fn):
    try:fn()
    except (ValueError,KeyError):return
    raise AssertionError("expected refusal")
def main():
    ref=np.zeros((13,13,13),dtype=np.uint8);ref[:,:,5]=1
    ct=np.zeros_like(ref)
    q=(6,6,6);s=(6,6,5);q2=(6,7,6);s2=(6,7,5)
    one=ref.copy();one[s]=0;one[q]=1
    two=one.copy();two[s2]=0;two[q2]=1
    passed=[]
    with tempfile.TemporaryDirectory(prefix="nh-extensions-") as td:
        root=Path(td);ctp=root/"ct.tif";tiff(ctp,ct)
        sources={}
        for key,a in [("one",one),("two",two),("clean",ref)]:
            p=root/(key+".tif");tiff(p,a)
            z=root/(key+".zip");zarrzip(z,{"labels":a,"ct":ct})
            sources[key]=(p,z)
        hashes={p:h(p) for p in [ctp]+[p for pair in sources.values() for p in pair]}
        for method,key,queries,cleanqs in [("plane","one",[q],[s]),("ridge","one",[q],[s]),("hybrid","two",[q,q2],[s,s2])]:
            for i,fmt in enumerate(("tiff","zarr-zip")):
                p=sources[key][i];c=sources["clean"][i]
                kwargs={"ct_path":ctp,"ct_sha":hashes[ctp]} if fmt=="tiff" and method=="ridge" else {}
                r=app.review(p,hashes[p],method,queries,fmt,**kwargs)
                check(r,one if key=="one" else two,ref,True)
                passed.append(method+" "+fmt+" exact correction and inverse")
                r=app.review(c,hashes[c],method,cleanqs,fmt,**kwargs)
                check(r,ref,ref,False);passed.append(method+" "+fmt+" clean abstention")
        with app.ZarrZip(sources["one"][1]) as z:
            assert np.array_equal(z.array("labels").cube((3,3,3),7),one[3:10,3:10,3:10])
            assert np.array_equal(z.array("labels").cube((4,4,4),9),one[4:13,4:13,4:13])
        passed.append("cross-chunk and edge-chunk byte parity")
        for name,kw in [("missing",{"missing":True}),("axes",{"bad_axes":True})]:
            p=root/(name+".zip");zarrzip(p,{"labels":one,"ct":ct},**kw)
            rejects(lambda:app.review(p,h(p),"plane",[q],"zarr-zip"))
            passed.append(name+" metadata refused")
        p=sources["one"][1]
        rejects(lambda:app.review(p,"0"*64,"plane",[q],"zarr-zip"))
        rejects(lambda:app.review(p,h(p),"plane",[(0,0,0)],"zarr-zip"))
        rejects(lambda:app.review(p,h(p),"hybrid",[q,q],"zarr-zip"))
        rejects(lambda:app.cas(bytes(343),7,[((3,3,3),1,0)]))
        passed.extend(["bad source digest refused","incomplete context refused","duplicate pair refused","stale CAS refused"])
        bad=one.copy();bad[q]=2;p=root/"nonbinary.zip";zarrzip(p,{"labels":bad,"ct":ct})
        rejects(lambda:app.review(p,h(p),"plane",[q],"zarr-zip"));passed.append("nonbinary label refused")
        assert all(h(p)==v for p,v in hashes.items());passed.append("source bytes unchanged")
        # Check the public command-line interface, including exclusive output creation.
        p=sources["one"][1];out=root/"patch.json"
        args=[sys.executable,"-B",str(Path(app.__file__)) ,str(p),"--format","zarr-zip","--method","plane","--query",*map(str,q),"--axes","zyx","--sha256",h(p),"--output",str(out)]
        subprocess.run(args,check=True,capture_output=True)
        check(json.loads(out.read_text()),one,ref,True)
        saved=out.read_bytes();again=subprocess.run(args,capture_output=True)
        assert again.returncode!=0 and out.read_bytes()==saved;passed.append("CLI and no overwrite")
    print(json.dumps(dict(status="PASS",checks=len(passed),results=passed,python=sys.version,numpy=np.__version__,scope="new synthetic operational qualification; not a new scientific measurement; no external Zarr runtime"),indent=2))
if __name__=="__main__":main()
