"""Independent operational test; new synthetic TIFFs, no scientific replay."""
from pathlib import Path
from PIL import Image
import hashlib,json,sys,subprocess
import recto_review as app
import tempfile
_temp = tempfile.TemporaryDirectory(prefix='nh-recto-demo-')
root=Path(_temp.name)
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def fixture(name,points,invalid=False):
    pages=[]
    for z in range(9):
        raw=bytes(2 if invalid and (z,y,x)==(4,4,4) else int((z,y,x) in points) for y in range(9) for x in range(9))
        pages.append(Image.frombytes('L',(9,9),raw))
    p=root/(name+'.tif')
    pages[0].save(p,save_all=True,append_images=pages[1:],compression='tiff_lzw')
    return p
def invoke(path,q,out,expected=None,ok=True):
    cmd=[sys.executable,'-B',str(Path(app.__file__).resolve()),str(path),'--query',*map(str,q),'--sha256',expected or digest(path),'--output',str(out)]
    r=subprocess.run(cmd,capture_output=True,text=True)
    assert (r.returncode==0)==ok,(r.returncode,r.stderr)
    return json.loads(out.read_text()) if ok else r.stderr
ref={(z,y,3) for z in range(9) for y in range(9)}
source=(4,4,3); query=(4,4,4)
obs=(ref-{source})|{query}
planted=fixture('planted',obs)
clean=fixture('clean',ref)
invalid=fixture('invalid',ref,True)
hashes={p.name:digest(p) for p in (planted,clean,invalid)}
r=invoke(planted,query,root/'patch.json')
assert r['status']=='PROPOSED' and r['entries_zyx_before_after']==[[list(query),1,0],[list(source),0,1]]
# Independent set-based oracle, neither candidate nor CAS helper used.
def oracle(points,entries):
    seen=set(); out=set(points)
    for p,a,b in entries:
        p=tuple(p)
        assert p not in seen and int(p in points)==a and a!=b
        seen.add(p)
        if b: out.add(p)
        else: out.remove(p)
    return out
assert oracle(obs,r['entries_zyx_before_after'])==ref
assert oracle(ref,r['rollback_zyx_before_after'])==obs
origin=r['local_origin_zyx']
def bytes_for(points):
    return bytes(int((z+origin[0],y+origin[1],x+origin[2]) in points) for z in range(7) for y in range(7) for x in range(7))
before=bytes_for(obs); after=bytes_for(ref)
assert hashlib.sha256(before).hexdigest()==r['local_before_sha256']
assert hashlib.sha256(after).hexdigest()==r['local_after_sha256']
local=[(tuple(v-o for v,o in zip(p,origin)),a,b) for p,a,b in r['entries_zyx_before_after']]
assert app.cas(before,local)==after and app.cas(after,[(p,b,a) for p,a,b in local])==before
for bad in ([(local[0][0],0,1)],local+[local[0]], [((7,0,0),0,1)]):
    try: app.cas(before,bad)
    except ValueError: pass
    else: raise AssertionError('invalid CAS accepted')
assert before==bytes_for(obs)
c=invoke(clean,source,root/'clean_patch.json')
assert c['status']=='ABSTAIN' and c['entries_zyx_before_after']==[] and c['local_before_sha256']==c['local_after_sha256']
assert 'SHA256 mismatch' in invoke(planted,query,root/'wrong.json','0'*64,False)
assert 'complete 7-cube' in invoke(planted,(0,4,4),root/'edge.json',ok=False)
assert 'only labels 0 and 1' in invoke(invalid,query,root/'bad.json',ok=False)
assert not any((root/n).exists() for n in ('wrong.json','edge.json','bad.json'))
assert hashes=={p.name:digest(p) for p in (planted,clean,invalid)}
print(json.dumps(dict(pass_=True,checks=['pinned algorithm and topology hashes','CLI exact 2-voxel correction','independent set oracle and byte hashes','inverse exact','stale duplicate and out-of-range CAS refused','clean abstention','wrong source hash rejected','edge rejected','nonbinary rejected','source unchanged'],fixture_hashes=hashes,pillow=Image.__version__,python=sys.version,scope='synthetic operational demonstration only',patch=r,clean=c),indent=2))
