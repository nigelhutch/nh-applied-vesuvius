# OME-Zarr and VC3D volume bridge — v0.3.1

NH Applied provides all three validated correction methods directly on local NGFF 0.4 / Zarr v2 multiscale directory volumes, complementing the TIFF and ZIP interfaces. The qualified OME-Zarr input contract comprises three-dimensional spatial uint8 ZYX arrays with physical units, isotropic sampling, C order, zero fill, unfiltered chunks, and explicit scale plus optional translation. Select a dataset by its multiscales index; numeric and nonnumeric array names are supported. Supported chunk storage: uncompressed, gzip, zlib, and standard Blosc1 (tested with Zstd-compressed chunks produced by the independent C Blosc library and decoded using blosc2). Both dot and slash separators are supported. Missing accessed chunks fail closed.

## Run locally

Install the existing requirements. For Blosc1 add `python -m pip install blosc2`; raw, gzip and zlib are supported by the base installation. The synthetic test optionally exercises independently generated Blosc1 chunks when both blosc2 and the system Blosc1 library are present. The qualification environment had both and passed all 48 checks.

```sh
python -B demo_ome.py
python -B ome_review.py labels.ome.zarr --level 1 --frame-id MY_CONFIRMED_FRAME --method plane --query Z Y X --output plane.json --preview plane-preview
python -B ome_review.py labels.ome.zarr --level 1 --ct ct.ome.zarr --ct-level 1 --frame-id MY_CONFIRMED_FRAME --method ridge --query Z Y X --output ridge.json --preview ridge-preview
python -B ome_review.py labels.ome.zarr --level 1 --frame-id MY_CONFIRMED_FRAME --method hybrid --query Z1 Y1 X1 --query Z2 Y2 X2 --output pair.json --preview pair-preview
```

Supply actual integer coordinates and a caller-confirmed frame identity, and use a new output location outside all input stores. Supply coordinates in the selected multiscale level. Hybrid requires two adjacent sites. Use independently confirmed co-registered CT with matching shape, physical scale and translation. Only the requested neighbourhood and its intersecting chunks are decoded. The result records the selected physical grid and exact metadata/chunk byte identities for the accessed local region. Quiesce input stores during review. Review proposals and verify old values and the local hash before applying to a derived copy, preserving the original input.

## VC3D-format preview

The optional preview folder contains separate zero-based local `before.ome.zarr`, `corrected.ome.zarr`, and (when provided) `ct.ome.zarr` volumes. They each contain single-level NGFF 0.4 metadata and the documented VC3D `meta.json` volume fields, including width, height, slices, uuid, format and voxel size in micrometers. Binary labels remain 0/1. `frame.json` records the exact selected source-level origin, scale and translation; `patch.json` records reversible source-level edits. Preview and source coordinates differ by the recorded crop origin. Convert scan-global TIFXYZ geometry to the local preview frame using an explicit verified frame conversion. These local preview volumes provide a convenient review pathway into VC3D.

## Qualification and demonstrated consumer interoperability

48/48 independent synthetic interface checks passed, including all three algorithms on four codecs, exact rollback, clean abstention, coordinate transformations, source integrity and exact preview bytes.

The official VC3D headless renderer (Linux f7756c7, 3 November 2026) loaded the exported original-label, corrected-label and CT previews and reproduced all **27/27** independently expected pixels across the three 3×3 local reference renders. Every source and preview byte remained unchanged. See [VC3D_QUALIFICATION.json](VC3D_QUALIFICATION.json) for the actual and expected arrays and output hashes.

## Reproduce the VC3D consumer test

Obtain the [official Linux AppImage](https://github.com/ScrollPrize/villa/releases/download/stable/VC3D-f7756c7-2026-11-03-linux-x86_64.AppImage). Verify its SHA-256: `17d9f2649c5f42b76c39e4e09ec87412002f505577e48400693c477b581e9c05`. Extract it using the normal AppImage extraction procedure (for example, `chmod +x FILE.AppImage && ./FILE.AppImage --appimage-extract` from a fresh working directory); use the resulting AppRun directory and retain the original AppImage. From this repository run:

```sh
python -B demo_vc3d.py --runtime /path/to/squashfs-root --appimage /path/to/FILE.AppImage --output /path/to/new-demo-output
```

The demonstration creates a synthetic label displacement, a known CT intensity ramp and a local TIFXYZ reference plane. The reference accounts for VC3D's pixel-centre convention and avoids invalid normal borders. It uses the official renderer to produce three TIFFs, checks them against independently calculated source-array values and checks source immutability. Use a new output directory outside both the repository and the extracted runtime. The demonstrated consumer workflow uses the official VC3D headless renderer to review local preview volumes.

References: [NGFF 0.4 specification](https://ngff.openmicroscopy.org/specifications/0.4/), [VC3D documentation](https://github.com/ScrollPrize/villa/tree/main/volume-cartographer), [official prebuilt releases](https://github.com/ScrollPrize/villa/releases).
