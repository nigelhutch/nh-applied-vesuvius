"""Independent synthetic operational qualification. No official scroll data."""
import ctypes, ctypes.util, gzip, hashlib, json, tempfile, zlib, subprocess, sys
from itertools import product
from pathlib import Path
import numpy as np
import ome_review as app

# Produce standard Blosc1 buffers using the independent C implementation, if available.
def blosc1(raw):
    lib=ctypes.CDLL(ctypes.util.find_library('blosc'))
    f=lib.blosc_compress_ctx
    f.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_size_t,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_char_p,ctypes.c_size_t,ctypes.c_int]
    f.restype=ctypes.c_int
    dst=ctypes.create_string_buffer(len(raw)+16); src=ctypes.create_string_buffer(raw)
    n=f(5,1,1,len(raw),src,dst,len(dst),b'zstd',0,1)
    if n<=0: raise RuntimeError('Blosc1 compression failed')
    return dst.raw[:n]

def fixture(root,levels,codec=None,sep='.',unit='micrometer',scales=(2.,4.),translation=(10.,20.,30.),group=False,missing=False,axes='zyx'):
    root.mkdir(); dims=[{'name':a,'type':'space','unit':unit} for a in axes]
    def write(key,v): (root/key).write_text(json.dumps(v))
    write('.zgroup',{'zarr_format':2})
    ds=[]
    for i,arr in enumerate(levels):
        ds.append({'path':str(i),'coordinateTransformations':[{'type':'scale','scale':[scales[i]]*3},{'type':'translation','translation':list(translation)}]})
        a=root/str(i);a.mkdir(); chunks=(8,8,8) if codec and codec['id']=='blosc' else (4,5,6)
        write(str(i)+'/.zarray',dict(zarr_format=2,shape=list(arr.shape),chunks=list(chunks),dtype='|u1',order='C',compressor=codec,filters=None,fill_value=0,dimension_separator=sep))
        for c in product(*(range((n+k-1)//k) for n,k in zip(arr.shape,chunks))):
            if missing and i==0 and c==(1,1,1):continue
            block=np.zeros(chunks,np.uint8); p=tuple(x*k for x,k in zip(c,chunks)); src=arr[tuple(slice(v,min(n,v+k)) for v,n,k in zip(p,arr.shape,chunks))]
            block[tuple(slice(0,n) for n in src.shape)]=src; b=block.tobytes()
            if codec:
                b={'gzip':gzip.compress,'zlib':zlib.compress,'blosc':blosc1}[codec['id']](b)
            out=a/sep.join(map(str,c));out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b)
    ms={'version':'0.4','axes':dims,'datasets':ds}
    if group: ms['coordinateTransformations']=[{'type':'scale','scale':[2,2,2]},{'type':'translation','translation':[1,2,3]}]
    write('.zattrs',{'multiscales':[ms]})

def oracle(a,entries):
    out=a.copy();seen=set()
    for p,old,new in entries:
        p=tuple(p);assert p not in seen and int(a[p])==old and old!=new;seen.add(p);out[p]=new
    return out

def check(p,b,a,obs,ref):
    assert p['status']=='PROPOSED'; assert np.array_equal(oracle(obs,p['entries_zyx_before_after']),ref)
    assert np.array_equal(oracle(ref,p['rollback_zyx_before_after']),obs)
    o=p['local_origin_zyx'];s=p['local_shape_zyx'];sl=tuple(slice(x,x+n) for x,n in zip(o,s))
    assert np.array_equal(b,obs[sl]) and np.array_equal(a,ref[sl])
    assert hashlib.sha256(a.tobytes()).hexdigest()==p['local_after_sha256']

def reject(fn):
    try:fn()
    except (ValueError,IndexError,KeyError):return
    raise AssertionError('expected rejection')

def tree(p):return {str(f.relative_to(p)):hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob('*') if f.is_file()}

def main():
    checks=[]; ref=np.zeros((13,13,13),np.uint8);ref[:,:,5]=1; q=(6,6,6);s=(6,6,5);q2=(6,7,6);s2=(6,7,5)
    one=ref.copy();one[s]=0;one[q]=1;two=one.copy();two[s2]=0;two[q2]=1;ct=np.zeros_like(ref)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td); codecs=[None,{'id':'gzip','level':1},{'id':'zlib','level':1}]
        try:import blosc2
        except ImportError:pass
        else:
            if ctypes.util.find_library('blosc'):codecs.append({'id':'blosc','cname':'zstd','clevel':5,'shuffle':1,'blocksize':0})
        for i,codec in enumerate(codecs):
            name='raw' if codec is None else codec['id']; d=root/name;d.mkdir(); stores={}
            for key,arr in [('one',one),('two',two),('ref',ref),('ct',ct)]:
                p=d/key;fixture(p,[arr.repeat(2,0).repeat(2,1).repeat(2,2),arr],codec,sep='/' if i%2 else '.',scales=(1.,2.));stores[key]=p
            # The second level here is intentionally selected by index, not inferred from directory naming.
            originals={k:tree(v) for k,v in stores.items()}
            if name=='blosc':
                key=stores['ct']/'1/0/0/0'; payload=key.read_bytes();assert len(payload)<512 and int.from_bytes(payload[4:8],'little')==512
                checks.append('independent Blosc1 zstd-compressed chunk verified')
            for method,key,qs,cqs in [('plane','one',[q],[s]),('ridge','one',[q],[s]),('hybrid','two',[q,q2],[s,s2])]:
                c=app.Volume(stores['ct'],1) if method=='ridge' else None
                p,b,a,ctarr=app.review(app.Volume(stores[key],1),method,qs,'synthetic',c);check(p,b,a,one if key=='one' else two,ref);checks.append(name+' '+method+' exact and inverse')
                p2,b2,a2,_=app.review(app.Volume(stores['ref'],1),method,cqs,'synthetic',c)
                assert p2['status']=='ABSTAIN' and np.array_equal(b2,a2);checks.append(name+' '+method+' clean abstention')
                if name=='raw' and method=='ridge':
                    preview=d/'preview';app.export_preview(preview,p,b,a,ctarr)
                    for part,arr in [('before',b),('corrected',a),('ct',ctarr)]:
                        v=preview/(part+'.ome.zarr');meta=json.loads((v/'meta.json').read_text());m=json.loads((v/'0/.zarray').read_text())
                        assert [meta['slices'],meta['height'],meta['width']]==m['shape']==list(arr.shape) and meta['voxelsize']==2. and meta['format']=='zarr'
                        assert (v/'0/0.0.0').read_bytes()==arr.tobytes()
                        assert np.array_equal(app.Volume(v,0).cube((0,0,0),arr.shape[0]),arr)
                    frame=json.loads((preview/'frame.json').read_text());assert frame['preview_origin_in_source_um_zyx']==[16.,26.,36.];assert frame['source_level']==1;checks.append('VC3D-format preview, independent raw bytes and exact frame mapping')
            assert originals=={k:tree(v) for k,v in stores.items()};checks.append(name+' source tree unchanged')
            v=app.Volume(stores['one'],1);assert np.array_equal(v.cube((4,4,4),9),one[4:13,4:13,4:13]);checks.append(name+' edge and cross-chunk parity')
        p=root/'group';fixture(p,[one],unit='nanometer',scales=(1000,),translation=(1000,2000,3000),group=True);v=app.Volume(p,0);assert v.scale.tolist()==[2.,2.,2.] and np.allclose(v.translation,[2.001,4.002,6.003]);checks.append('group transform composition and nanometer conversion')
        p=root/'wronggrid';fixture(p,[ct],scales=(2,),translation=(0,0,0));reject(lambda:app.review(v,'ridge',[q],'synthetic',app.Volume(p,0)));checks.append('CT grid mismatch refused')
        p=root/'missing';fixture(p,[one],missing=True);reject(lambda:app.review(app.Volume(p,0),'plane',[q],'synthetic'));checks.append('missing accessed chunk refused')
        p=root/'axes';fixture(p,[one],axes='xyz');reject(lambda:app.Volume(p,0));checks.append('wrong axes refused')
        p=root/'bad';bad=one.copy();bad[q]=2;fixture(p,[bad]);reject(lambda:app.review(app.Volume(p,0),'plane',[q],'synthetic'));checks.append('nonbinary input refused')
        p=root/'changed';fixture(p,[one]);v=app.Volume(p,0);v.cube((3,3,3),7);f=p/'0/1.1.1';x=bytearray(f.read_bytes());x[0]^=1;f.write_bytes(x);reject(v.snapshot);checks.append('changed accessed chunk refused')
        p=root/'path';fixture(p,[one]);m=json.loads((p/'.zattrs').read_text());m['multiscales'][0]['datasets'][0]['path']='../wronggrid/0';(p/'.zattrs').write_text(json.dumps(m));reject(lambda:app.Volume(p,0));checks.append('out-of-store path refused')
        p=root/'anisotropy';fixture(p,[one]);m=json.loads((p/'.zattrs').read_text());m['multiscales'][0]['datasets'][0]['coordinateTransformations'][0]['scale']=[2,2,4];(p/'.zattrs').write_text(json.dumps(m));reject(lambda:app.review(app.Volume(p,0),'plane',[q],'synthetic'));checks.append('anisotropic sampling refused')
        reject(lambda:app.review(app.Volume(root/'raw'/'one',1),'plane',[(0,0,0)],'synthetic'));checks.append('incomplete context refused')
        p=root/'array_axes';fixture(p,[one]);(p/'0/.zattrs').write_text(json.dumps({'_ARRAY_DIMENSIONS':['x','y','z']}));reject(lambda:app.Volume(p,0));checks.append('contradictory array axes refused')
        p=root/'raw'/'one';reject(lambda:app.check_destinations([p],[p/'new.json']));checks.append('output inside input store refused')
        reject(lambda:app.check_destinations([p],[root/'nested',root/'nested'/'patch.json']));checks.append('overlapping outputs refused')
        out=root/'cli.json';preview=root/'cli_preview';before_tree=tree(p)
        args=[sys.executable,'-B',str(Path(app.__file__)),str(p),'--level','1','--frame-id','synthetic','--method','plane','--query','6','6','6','--output',str(out),'--preview',str(preview)]
        subprocess.run(args,check=True,capture_output=True); assert json.loads(out.read_text())['status']=='PROPOSED' and (preview/'frame.json').exists();checks.append('CLI patch and preview')
        saved=out.read_bytes();assert subprocess.run(args,capture_output=True).returncode!=0 and out.read_bytes()==saved and tree(p)==before_tree;checks.append('CLI exclusive outputs and source integrity')
    print(json.dumps({'status':'PASS','checks':len(checks),'results':checks,'scope':'synthetic NGFF 0.4 local Zarr v2; VC3D-format export only, no consumer runtime','numpy':np.__version__,'python':sys.version},indent=2))
if __name__=='__main__':main()
