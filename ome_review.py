"""Read-only NGFF 0.4/Zarr v2 local volume review and VC3D-format ROI export.
No modification of input, scan-global mesh, or live project store.
"""
import argparse, hashlib, json, math, zlib, uuid
from itertools import product
from pathlib import Path
import numpy as np
import recto_extensions as core

UNITS = {'micrometer': 1., 'nanometer': .001, 'millimeter': 1000., 'meter': 1e6}

def digest(b): return hashlib.sha256(b).hexdigest()
def triple(v):
    if not isinstance(v, (list,tuple)) or len(v)!=3 or any(type(x) not in (int,float) or not math.isfinite(x) for x in v):
        raise ValueError('expected finite numeric ZYX triple')
    return np.array(v,dtype=float)

def transform(seq):
    if not isinstance(seq,list) or len(seq) not in (1,2) or seq[0].get('type')!='scale':
        raise ValueError('expected scale and optional translation')
    s=triple(seq[0]['scale']); t=np.zeros(3)
    if np.any(s<=0): raise ValueError('scale must be positive')
    if len(seq)==2:
        if seq[1].get('type')!='translation': raise ValueError('unsupported coordinate transform')
        t=triple(seq[1]['translation'])
    return s,t

class Volume:
    def __init__(self,root,level):
        self.root=Path(root).resolve(); self.seen={}
        if type(level) is not int or level<0: raise ValueError('level must be nonnegative')
        if self.json('.zgroup').get('zarr_format')!=2: raise ValueError('Zarr v2 required')
        ms=self.json('.zattrs')['multiscales']
        if len(ms)!=1 or ms[0].get('version')!='0.4': raise ValueError('one NGFF 0.4 multiscale required')
        ms=ms[0]; axes=ms['axes']
        if [a.get('name') for a in axes]!=['z','y','x'] or any(a.get('type')!='space' or a.get('unit') not in UNITS for a in axes):
            raise ValueError('explicit spatial ZYX axes with recognised physical units required')
        levels=ms['datasets']; entry=levels[level]; self.level=level; self.array=entry['path']
        if len({x['path'] for x in levels})!=len(levels): raise ValueError('duplicate dataset paths')
        s,t=transform(entry['coordinateTransformations'])
        if 'coordinateTransformations' in ms:
            gs,gt=transform(ms['coordinateTransformations']); s,t=s*gs,t*gs+gt
        u=np.array([UNITS[a['unit']] for a in axes]); self.scale=s*u; self.translation=t*u
        if not np.isfinite(self.scale).all() or not np.isfinite(self.translation).all() or np.any(self.scale<=0):
            raise ValueError('invalid physical transform')
        m=self.json(self.array+'/.zarray')
        attrs=self.array+'/.zattrs'
        if self.path(attrs).exists() and self.json(attrs).get('_ARRAY_DIMENSIONS',['z','y','x'])!=['z','y','x']:
            raise ValueError('array axes contradict multiscale metadata')
        if m.get('zarr_format')!=2 or m.get('dtype')!='|u1' or m.get('order')!='C' or m.get('filters') not in (None,[]) or m.get('fill_value')!=0:
            raise ValueError('require C-order uint8 Zarr v2, zero fill, no filters')
        self.shape=tuple(m['shape']); self.chunks=tuple(m['chunks']); self.sep=m.get('dimension_separator','.')
        if self.sep not in ('.','/') or len(self.shape)!=3 or len(self.chunks)!=3 or any(type(n)!=int or n<=0 for n in self.shape+self.chunks):
            raise ValueError('invalid array shape, chunks, or separator')
        self.codec=m.get('compressor'); self.chunk_bytes=math.prod(self.chunks)
        if self.chunk_bytes>32*1024*1024: raise ValueError('chunk exceeds review memory bound')
        if self.codec is not None and self.codec.get('id') not in ('gzip','zlib','blosc'):
            raise ValueError('unsupported compressor')
    def path(self,key):
        if not isinstance(key,str) or any(p in ('','.','..') for p in key.split('/')) or '\\' in key:
            raise ValueError('invalid relative store key')
        p=self.root/key
        if any((self.root.joinpath(*key.split('/')[:i])).is_symlink() for i in range(1,len(key.split('/'))+1)):
            raise ValueError('symlinked store member refused')
        return p
    def read(self,key,limit=64*1024*1024):
        p=self.path(key)
        if not p.is_file() or p.stat().st_size>limit: raise ValueError('missing or oversized store member: '+key)
        with p.open('rb') as f: b=f.read(limit+1)
        if len(b)>limit: raise ValueError('store member too large')
        h=digest(b)
        if key in self.seen and self.seen[key]!=h: raise ValueError('source changed during review')
        self.seen[key]=h; return b
    def json(self,key): return json.loads(self.read(key,1024*1024))
    def chunk(self,coord):
        b=self.read(self.array+'/'+self.sep.join(map(str,coord))); n=self.chunk_bytes
        if self.codec:
            codec=self.codec['id']
            if codec in ('gzip','zlib'):
                d=zlib.decompressobj(31 if codec=='gzip' else 15); b=d.decompress(b,n+1)
                if not d.eof or d.unused_data or d.unconsumed_tail: raise ValueError('invalid compressed chunk')
            else:
                # Blosc1 header declares uncompressed bytes; reject oversized/malformed data before optional decoder.
                if len(b)<16 or int.from_bytes(b[4:8],'little')!=n or int.from_bytes(b[12:16],'little')!=len(b):
                    raise ValueError('invalid Blosc chunk header')
                try: import blosc2
                except ImportError as e: raise ValueError('Blosc1 chunks require blosc2') from e
                b=blosc2.decompress(b)
        if len(b)!=n: raise ValueError('chunk byte length differs from metadata')
        return np.frombuffer(b,dtype=np.uint8).reshape(self.chunks)
    def cube(self,origin,side):
        core.bounds(self.shape,origin,side)
        stop=tuple(a+side for a in origin); out=np.empty((side,)*3,dtype=np.uint8)
        for c in product(*(range(a//k,(b-1)//k+1) for a,b,k in zip(origin,stop,self.chunks))):
            pos=tuple(a*b for a,b in zip(c,self.chunks)); ch=self.chunk(c)
            lo=tuple(max(a,b) for a,b in zip(origin,pos)); hi=tuple(min(a,b+k) for a,b,k in zip(stop,pos,self.chunks))
            out[tuple(slice(a-o,b-o) for a,b,o in zip(lo,hi,origin))]=ch[tuple(slice(a-o,b-o) for a,b,o in zip(lo,hi,pos))]
        return out
    def snapshot(self):
        for key,h in list(self.seen.items()):
            if digest(self.read(key))!=h: raise ValueError('source changed')
        members=dict(sorted(self.seen.items()))
        return {'level':self.level,'array':self.array,'shape_zyx':list(self.shape),'scale_um_zyx':self.scale.tolist(),'translation_um_zyx':self.translation.tolist(),'members_sha256':members,'snapshot_sha256':digest(json.dumps(members,sort_keys=True,separators=(',',':')).encode())}

def isotropic(v):
    if not np.allclose(v.scale,v.scale[0],rtol=1e-9,atol=0): raise ValueError('frozen voxel algorithms require isotropic sampling')

def review(labels,method,queries,frame_id,ct=None):
    core.verify_modules(); isotropic(labels)
    if not isinstance(frame_id,str) or not frame_id.strip(): raise ValueError('explicit caller-confirmed coordinate frame required')
    qs=tuple(tuple(q) for q in queries)
    if method not in ('plane','ridge','hybrid') or any(len(q)!=3 or any(type(x)!=int for x in q) for q in qs): raise ValueError('invalid method or query')
    if method=='hybrid':
        if len(qs)!=2 or sum(abs(a-b) for a,b in zip(*qs))!=1: raise ValueError('hybrid requires an axial adjacent pair')
        side=9
    else:
        if len(qs)!=1: raise ValueError('single query required')
        side=7
    if method=='ridge' and ct is None: raise ValueError('ridge requires aligned CT')
    if ct is not None and (ct.shape!=labels.shape or not np.allclose(ct.scale,labels.scale,rtol=1e-9,atol=0) or not np.allclose(ct.translation,labels.translation,rtol=0,atol=1e-9)):
        raise ValueError('CT and labels have different physical grids')
    origin=tuple(x-side//2 for x in qs[0]); local=tuple(tuple(x-o for x,o in zip(q,origin)) for q in qs)
    arr=labels.cube(origin,side); raw=arr.tobytes()
    if set(raw)-{0,1}: raise ValueError('nonbinary labels')
    mask={tuple(int(x) for x in p) for p in np.argwhere(arr==1)}
    ctarr=ct.cube(origin,side) if ct is not None else None
    if not all(q in mask for q in local): targets=local; reason='query_not_foreground'
    elif method=='plane':
        t,reason=core.plane.ablation(core.base,mask,None,'plane_only'); targets=(local[0] if t is None else t,)
    elif method=='ridge':
        values={p:int(ctarr[p]) for p in product(range(side),repeat=3)}
        t,reason=core.ridge.proposal(core.base,mask,values); targets=(local[0] if t is None else t,)
    else:
        targets,reason=core.hybrid.propose(mask,local,core.group,core.base,core.ridge_zero)
        if not core.group.valid(mask,local,targets): raise ValueError('hybrid gate refused')
    entries=[e for q,t in zip(local,targets) if q!=t for e in ((q,1,0),(t,0,1))]
    after=core.cas(raw,side,entries); inverse=[(p,b,a) for p,a,b in entries]
    if core.cas(after,side,inverse)!=raw: raise ValueError('inverse mismatch')
    def glob(es): return [[list(tuple(x+o for x,o in zip(p,origin))),a,b] for p,a,b in es]
    patch={'schema':'NH_APPLIED_NGFF_REVIEW_V1','method':method,'status':'PROPOSED' if entries else 'ABSTAIN','reason':reason,'frame_id':frame_id,'query_zyx':qs,'local_origin_zyx':origin,'local_shape_zyx':[side]*3,'label_snapshot':labels.snapshot(),'ct_snapshot':ct.snapshot() if ct is not None else None,'local_before_sha256':digest(raw),'local_after_sha256':digest(after),'entries_zyx_before_after':glob(entries),'rollback_zyx_before_after':glob(inverse),'source_modified':False}
    return patch,arr,np.frombuffer(after,dtype=np.uint8).reshape(arr.shape),ctarr

def write_preview(path,arr,spacing,name):
    """Fresh, zero-based single-level local VC3D-format volume, not global scan geometry."""
    path=Path(path); path.mkdir(); (path/'0').mkdir()
    def write(key,obj): (path/key).write_text(json.dumps(obj,indent=2)+'\n')
    axes=[{'name':a,'type':'space','unit':'micrometer'} for a in 'zyx']; shape=list(arr.shape)
    write('.zgroup',{'zarr_format':2}); write('.zattrs',{'multiscales':[{'version':'0.4','name':name,'axes':axes,'datasets':[{'path':'0','coordinateTransformations':[{'type':'scale','scale':[spacing]*3}]}]}]})
    write('0/.zarray',{'zarr_format':2,'shape':shape,'chunks':shape,'dtype':'|u1','order':'C','compressor':None,'filters':None,'fill_value':0,'dimension_separator':'.'})
    write('0/.zattrs',{'_ARRAY_DIMENSIONS':['z','y','x']}); (path/'0/0.0.0').write_bytes(arr.tobytes())
    write('meta.json',{'type':'vol','format':'zarr','uuid':str(uuid.uuid4()),'name':name,'width':shape[2],'height':shape[1],'slices':shape[0],'voxelsize':spacing,'min':0.,'max':1. if name.endswith(('before','corrected')) else 255.})

def export_preview(path,patch,before,after,ctarr=None):
    path=Path(path); path.mkdir(); s=patch['label_snapshot']; scale=s['scale_um_zyx']; trans=s['translation_um_zyx']; origin=patch['local_origin_zyx']
    if not np.allclose(scale,scale[0],rtol=1e-9,atol=0): raise ValueError('VC3D preview requires isotropic sampling')
    if digest(before.tobytes())!=patch['local_before_sha256'] or digest(after.tobytes())!=patch['local_after_sha256']: raise ValueError('preview array mismatch')
    # Binary labels remain binary; display scaling is not a scientific transformation.
    for name,a in [('before',before),('corrected',after)]+([('ct',ctarr)] if ctarr is not None else []): write_preview(path/(name+'.ome.zarr'),a,float(scale[0]),'NH Applied local '+name)
    frame={'frame_id':patch['frame_id'],'source_level':s['level'],'source_array':s['array'],'source_origin_zyx':list(origin),'source_scale_um_zyx':scale,'source_translation_um_zyx':trans,'preview_origin_in_source_um_zyx':[o*k+t for o,k,t in zip(origin,scale,trans)],'mapping':'source_level_zyx = preview_zyx + source_origin_zyx; world_um = source_level_zyx * source_scale_um_zyx + source_translation_um_zyx','warning':'Standalone local preview. Do not attach scan-global tifxyz coordinates without explicit frame conversion. Qualified for local headless VC3D rendering; see OME_VC3D.md.'}
    (path/'frame.json').write_text(json.dumps(frame,indent=2)+'\n'); (path/'patch.json').write_text(json.dumps(patch,indent=2)+'\n')

def check_destinations(inputs,outputs):
    roots=[Path(p).resolve() for p in inputs]
    destinations=[Path(p).resolve() for p in outputs]
    for p in destinations:
        if p.exists() or any(p==r or r in p.parents for r in roots):
            raise ValueError('output must be new and outside every input store')
    for i,p in enumerate(destinations):
        if any(p==q or p in q.parents or q in p.parents for q in destinations[i+1:]):
            raise ValueError('output paths must not overlap')

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('labels',type=Path); p.add_argument('--level',type=int,required=True); p.add_argument('--ct',type=Path); p.add_argument('--ct-level',type=int); p.add_argument('--frame-id',required=True,help='caller-confirmed common physical frame'); p.add_argument('--method',choices=('plane','ridge','hybrid'),required=True); p.add_argument('--query',nargs=3,type=int,action='append',required=True); p.add_argument('--output',type=Path,required=True); p.add_argument('--preview',type=Path); a=p.parse_args()
    if (a.ct is None)!=(a.ct_level is None): p.error('supply CT and its level together')
    check_destinations([a.labels]+([a.ct] if a.ct else []),[a.output]+([a.preview] if a.preview else []))
    labels=Volume(a.labels,a.level); ct=Volume(a.ct,a.ct_level) if a.ct else None
    patch,before,after,ctarr=review(labels,a.method,a.query,a.frame_id,ct)
    if a.preview: export_preview(a.preview,patch,before,after,ctarr)
    with a.output.open('x') as f: json.dump(patch,f,indent=2); f.write('\n')
if __name__=='__main__': main()
