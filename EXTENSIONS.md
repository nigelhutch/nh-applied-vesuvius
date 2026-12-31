# NH Applied: runnable correction extensions

`recto_extensions.py` provides a common CPU-based interface for all three validated correction methods, with TIFF and read-only Zarr v2 ZipStore inputs. `recto_review.py` provides the original dedicated plane correction interface.

Install Python 3.11+ dependencies with `python -m pip install -r requirements.txt`. Run `python -B demo_extensions.py` for the self-contained synthetic operational suite. The independently evaluated scientific benchmark results are in [RESULTS.md](RESULTS.md).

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

Compute input hashes using `sha256sum FILE` on Linux or `Get-FileHash FILE -Algorithm SHA256` on Windows. Supply a fresh output path. JSON patches contain absolute ZYX indices, old/new labels, inverse entries, source hash, local origin/shape and before/after hashes. The original TIFF or Zarr store is preserved. Verify source identity and local before hash, apply all entries atomically to a derived copy after preflight, verify the after hash, and retain the inverse. ABSTAIN preserves the input unchanged.

## Supported Zarr subset

Zarr v2 root group in ZIP, 3D C-order uint8 arrays, dense complete uncompressed array chunks (ZIP container compression permitted), zero fill value, dot-separated chunk keys, no filters. Array paths are configurable. ZYX is explicit and contradictory `_ARRAY_DIMENSIONS` are refused. Only requested local chunks are decoded. Missing chunks, incompatible metadata, invalid bounds, nonbinary local labels and source hash mismatches fail closed.

This interface supports dense raw Zarr v2 ZIP arrays. For compressed multiscale OME-Zarr and the verified VC3D rendering workflow, use [OME_VC3D.md](OME_VC3D.md). Scientific evaluation is described in [RESULTS.md](RESULTS.md).
