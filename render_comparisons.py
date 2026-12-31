"""Recreate retained comparative panels locally from publisher-supplied inputs.
No scientific scoring, dataset download, source modification or redistribution.
"""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def render(ct_path, label_path, spec, output):
    ct_path, label_path, output = map(Path, (ct_path, label_path, output))
    for path, key in ((ct_path, 'ct_sha256'), (label_path, 'label_sha256')):
        if digest(path) != spec[key]:
            raise ValueError('source SHA-256 mismatch')
    width, height, side, scale = 1000, 690, 19, 10
    canvas = Image.new('RGB', (width, height), '#f5f5f5')
    d = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=18)
    small = ImageFont.load_default(size=13)
    d.text((22, 15), 'NH Applied | Retained recto-label correction comparison', fill='#14283e', font=font)
    d.text((22, 43), spec['sample'] + ' | ' + spec['scope'], fill='#333333', font=small)
    for col, name in enumerate(('Reference annotation', 'Observed input', 'NH Applied plane-only', 'Local CT-edge snap')):
        d.text((22+col*244, 72), name, fill='#14283e', font=small)
    if len(spec['cases']) != 2:
        raise ValueError('expected two illustrative cases')
    with Image.open(ct_path) as ct, Image.open(label_path) as labels:
        if ct.format != 'TIFF' or labels.format != 'TIFF' or ct.size != labels.size or ct.n_frames != labels.n_frames:
            raise ValueError('paired TIFF dimensions differ')
        for row, case in enumerate(spec['cases']):
            q = case['query']; z, y, x = q
            if not (0 <= z < ct.n_frames and 9 <= y < ct.height-9 and 9 <= x < ct.width-9):
                raise ValueError('incomplete crop')
            ct.seek(z); labels.seek(z)
            if ct.mode != 'L' or labels.mode != 'L' or ct.size != labels.size:
                raise ValueError('expected matched uint8 pages')
            box = (x-9, y-9, x+10, y+10)
            grey = ct.crop(box).tobytes(); ref = labels.crop(box).tobytes()
            if set(ref)-{0,1}:
                raise ValueError('nonbinary reference')
            def move(buf, a, b):
                out = bytearray(buf)
                if sum(abs(i-j) for i,j in zip(a,b)) != 1:
                    raise ValueError('recorded move is not axial')
                for pos, old, new in ((a,1,0),(b,0,1)):
                    zz, yy, xx = pos
                    if zz != z: continue
                    if not (box[0] <= xx < box[2] and box[1] <= yy < box[3]):
                        raise ValueError('recorded edit outside crop')
                    k = (yy-box[1])*side + xx-box[0]
                    if out[k] != old:
                        raise ValueError('recorded edit mismatches source')
                    out[k] = new
                return bytes(out)
            obs = move(ref, case['source'], q) if case['kind']=='planted' else ref
            cand = obs if case['candidate'] is None else move(obs, q, case['candidate'])
            baseline = obs if case['baseline'] is None else move(obs, q, case['baseline'])
            if cand != ref:
                raise ValueError('retained candidate does not reproduce reference slice')
            top = 105+row*268
            for col, arr in enumerate((ref, obs, cand, baseline)):
                panel = Image.new('RGB', (side, side))
                panel.putdata([(int(g*.4),int(g*.4+153),int(g*.4+61)) if l else (g,g,g) for g,l in zip(grey,arr)])
                px = 22+col*244
                canvas.paste(panel.resize((side*scale,side*scale),Image.Resampling.NEAREST),(px,top))
                d.rectangle((px+9*scale,top+9*scale,px+10*scale-1,top+10*scale-1),outline='#ffb21c',width=2)
            d.text((22,top+200),f"{case['kind']} | query ZYX {z},{y},{x} | 19 x 19 voxels",fill='#222222',font=small)
    d.text((22,642),'Green: foreground label. Orange: supplied query. Same CT window and voxel scale in all panels.',fill='#222222',font=small)
    d.text((22,660),'Illustrative retained edits; controlled annotation perturbation, not physical recto ground truth.',fill='#222222',font=small)
    if digest(ct_path)!=spec['ct_sha256'] or digest(label_path)!=spec['label_sha256']:
        raise ValueError('source changed')
    with output.open('xb') as f: canvas.save(f,format='PNG')

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('ct',type=Path);a.add_argument('labels',type=Path)
    a.add_argument('--sample',choices=('scroll1','scroll4'),required=True)
    a.add_argument('--output',type=Path,required=True)
    args=a.parse_args()
    spec=json.loads((Path(__file__).resolve().parent/'illustrative_cases.json').read_text())[args.sample]
    render(args.ct,args.labels,spec,args.output)
if __name__=='__main__':main()
