"""Reproduce the VC3D f7756c7 synthetic consumer qualification.
Uses only locally generated fixtures and a separately acquired official runtime.
"""
import os
os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",QT_QPA_PLATFORM="offscreen",OPENCV_FOR_THREADS_NUM="1")
import sys, pathlib, json, hashlib, subprocess
from itertools import product
from PIL import Image
import numpy as np
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--runtime", type=pathlib.Path, required=True, help="Extracted official VC3D f7756c7 AppImage directory")
parser.add_argument("--appimage", type=pathlib.Path, required=True, help="Original official AppImage for checksum verification")
parser.add_argument("--output", type=pathlib.Path, required=True, help="New output directory")
args=parser.parse_args()
runtime=args.runtime.resolve()
pkg=pathlib.Path(__file__).resolve().parent
scratch=args.output.resolve()
if scratch.exists() or scratch==runtime or runtime in scratch.parents or scratch==pkg or pkg in scratch.parents:
    raise ValueError("choose a fresh output directory outside the runtime and repository")
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def tree(p):return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob("*")) if x.is_file()}
manifest=json.loads((pkg/"MANIFEST.json").read_text())
for n,h in manifest["files"].items():assert sha(pkg/n)==h,n
assert sha(args.appimage.resolve())=="17d9f2649c5f42b76c39e4e09ec87412002f505577e48400693c477b581e9c05"
scratch.mkdir()
(scratch/"home").mkdir()
os.environ.update(HOME=str(scratch/"home"),XDG_CONFIG_HOME=str(scratch/"home"/"config"),XDG_CACHE_HOME=str(scratch/"home"/"cache"),XDG_DATA_HOME=str(scratch/"home"/"data"),TMPDIR=str(scratch))
sys.path.insert(0,str(pkg))
import ome_review as app
from demo_ome import fixture
ref=np.zeros((13,13,13),np.uint8);ref[:,:,5]=1
obs=ref.copy();obs[6,6,5]=0;obs[6,6,6]=1
zz,yy,xx=np.indices(ref.shape);ct=(16*zz+2*yy+xx).astype(np.uint8)
fixture(scratch/"labels",[obs],scales=(2.,));fixture(scratch/"source_ct",[ct],scales=(2.,))
source_before={n:tree(scratch/n) for n in ("labels","source_ct")}
patch,before,after,ctroi=app.review(app.Volume(scratch/"labels",0),"plane",[(6,6,6)],"synthetic-confirmed-grid",app.Volume(scratch/"source_ct",0))
assert patch["status"]=="PROPOSED" and patch["local_origin_zyx"]==(3,3,3)
assert patch["entries_zyx_before_after"]==[[[6,6,6],1,0],[[6,6,5],0,1]]
assert np.array_equal(before,obs[3:10,3:10,3:10]) and np.array_equal(after,ref[3:10,3:10,3:10])
app.export_preview(scratch/"preview",patch,before,after,ctroi)
# Coordinate grid in preview-local level-zero voxels, not global CT coordinates.
# Surface normal points along X; the central slice intersects the undisturbed label plane.
segment=scratch/"synthetic.tifxyz";segment.mkdir()
# Source-derived sampling convention: computeCanvasOrigin=-0.5*(N-1);
# scaledCenterComponent=N/2 at scale=1, so crop (1,1) samples grid (1.5,1.5).
# A padded 7x7 grid with physical tangential coordinates index+0.5 therefore
# maps the central 3x3 to exact local Z,Y=2,3,4, away from invalid normal borders.
z,y=np.indices((7,7));grid={"x":np.full((7,7),2,np.float32),"y":(y+0.5).astype(np.float32),"z":(z+0.5).astype(np.float32)}
for axis,a in grid.items():Image.fromarray(a).save(segment/(axis+".tif"))
(segment/"meta.json").write_text(json.dumps({"format":"tifxyz","type":"seg","uuid":"nh-synthetic-plane","scale":[1.,1.]}))
snapshot=tree(scratch/"preview")
# Strict, fixed central 3x3 rendered region. Independent exact source-array oracle.
expected={"before":obs[5:8,5:8,5],"corrected":ref[5:8,5:8,5],"ct":ct[5:8,5:8,5]}
assert expected["before"].sum()==8 and expected["corrected"].sum()==9
results={}
for name,oracle in expected.items():
    dest=scratch/(name+"_render")
    cmd=[str(runtime/"AppRun"),"vc_render_tifxyz","-v",str(scratch/"preview"/(name+".ome.zarr")),"-s",str(segment),"--scale","1","-g","0","--num-slices","1","--cache-gb","1","--crop-x","1","--crop-y","1","--crop-width","3","--crop-height","3","--tif-output",str(dest)]
    run=subprocess.run(cmd,capture_output=True,text=True)
    (scratch/(name+"_stdout.txt")).write_text(run.stdout)
    (scratch/(name+"_stderr.txt")).write_text(run.stderr)
    info={"exit_code":run.returncode,"expected":oracle.tolist(),"command":cmd}
    files=sorted(dest.rglob("*.tif")) if dest.exists() else []
    if run.returncode==0 and len(files)==1:
        with Image.open(files[0]) as im:actual=np.array(im)
        info.update(actual=actual.tolist(),shape=list(actual.shape),sha256=sha(files[0]),exact=bool(np.array_equal(actual,oracle)))
    else:info.update(exact=False,output_files=[str(f) for f in files])
    results[name]=info
source_unchanged=(source_before=={n:tree(scratch/n) for n in source_before} and snapshot==tree(scratch/"preview"))
passed=all(x["exact"] for x in results.values()) and source_unchanged
report={"status":"PASS" if passed else "FAIL","scope":"actual official headless VC3D renderer, synthetic local ROI only","runtime":"f7756c7 2026-11-03","source_unchanged":source_unchanged,"render_tests":results,"scientific_replay":False}
(scratch/"consumer_result.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report))
if not passed:sys.exit(1)
