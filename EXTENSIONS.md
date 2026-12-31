# NH Applied: runnable correction extensions (v0.2.0)

The original plane-only TIFF interface remains unchanged. `recto_extensions.py` additionally exposes the exact frozen directional ridge and conservative hybrid paired-site algorithms, and a read-only Zarr v2 ZipStore input option for all three methods.

Install Python 3.11+ dependencies with `python -m pip install -r requirements.txt`. Run `python -B demo_extensions.py` for the synthetic operational suite (no external data required). This does not reproduce the scientific benchmarks.

## Interfaces

- Plane: one supplied foreground voxel; labels only.
- Ridge: one supplied foreground voxel; paired CT and labels, identical shape and caller-confirmed aligned ZYX frame. Uses the original frozen quadratic-surface proposal and bounded CT preference.
- Hybrid: two axially adjacent supplied foreground voxels; labels only, using the frozen conservative group extension and zero-coefficient ridge baseline. The 9³ context is centred on the first query; use the same query order when reproducing an output.

Example commands (replace the paths, coordinates and SHA-256 placeholders):

```sh
python -B recto_extensions.py labels.tif --format tiff --method plane --query Z Y X --axes zyx --sha256 LABEL_SHA256 --output plane.json
python -B recto_extensions.py labels.tif --method ridge --query Z Y X --axes zyx --sha256 LABEL_SHA256 --ct ct.tif --ct-sha256 CT_SHA256 --output ridge.json
python -B recto_extensions.py labels.tif --method hybrid --query Z1 Y1 X1 --query Z2 Y2 X2 --axes zyx --sha256 LABEL_SHA256 --output hybrid.json
python -B recto_extensions.py volume.zarr.zip --format zarr-zip --method ridge --query Z Y X --axes zyx --sha256 ZIP_SHA256 --label-array labels --ct-array ct --output ridge-zarr.json
```

Compute input hashes using `sha256sum FILE` on Linux or `Get-FileHash FILE -Algorithm SHA256` on Windows. Supply a fresh output path. JSON patches contain absolute ZYX indices, old/new labels, inverse entries, source hash, local origin/shape and before/after hashes. They never mutate the original TIFF or Zarr store. Verify source identity and local before hash, apply all entries atomically to a derived copy after preflight, verify the after hash, and retain the inverse. ABSTAIN means no edits.

## Supported Zarr subset

Zarr v2 root group in ZIP, 3D C-order uint8 arrays, dense complete uncompressed array chunks (ZIP container compression permitted), zero fill value, dot-separated chunk keys, no filters. Array paths are configurable. ZYX is explicit and contradictory `_ARRAY_DIMENSIONS` are refused. Only requested local chunks are decoded. Missing chunks, incompatible metadata, invalid bounds, nonbinary local labels and source hash mismatches fail closed.

This is a deliberately scoped community-format reader, not a claim of arbitrary OME-Zarr, compressed Zarr, remote stores, tifxyz or native VC3D integration. The fixture writer uses the public Zarr v2 metadata/chunk convention; the test does not assert interoperability with an external Zarr library. No positive natural correction is claimed. The existing scientific results are from independently evaluated controlled perturbations on official derived annotations, not the operational fixtures. See RESULTS.md.
