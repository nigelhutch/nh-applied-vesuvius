# NH Applied | Reversible recto-label correction

**v0.3.1 · MIT-licensed · CPU-based · TIFF, Zarr and OME-Zarr · VC3D renderer verified**

NH Applied developed a practical local correction tool for improving the quality of 3D recto annotations used in virtual unwrapping. It estimates neighbouring surface geometry, checks local connectivity, abstains on ambiguity and returns reversible, source-bound sparse corrections instead of silently modifying the input.

![Controlled validation on official scroll data](validation_comparison.svg)

## Measured improvements on official scroll data

| Frozen validation | NH Applied exact recovery | Matched local reference | Incorrect edits on clean controls |
|---|---:|---:|---:|
| Plane correction — Scrolls 1 and 4 | 25/25 (100%) | 7/25 (28.0%) | 0/15 vs 9/15 |
| Directional ridge — Scrolls 1 and 5 | 64/65 (98.5%) | 20/65 (30.8%) | 0/33 vs 21/33 |
| Hybrid paired-site correction — Scrolls 1 and 5 | 27/44 (61.4%) | 15/44 (34.1%) | 0/25 for both |

The ridge method also improved on the plane method on the same 65 trials (39/65 → 64/65). Hybrid correction reduced residual voxel disagreement from 96 to 60 (37.5%). Independent evaluators checked the controlled perturbation trials, matched comparisons, topology criteria, reversibility and source integrity. These are separate validation cohorts; see [Results](RESULTS.md) for denominators and evaluation scope.

## Use the contribution

The three methods run on a CPU without model weights or GPU requirements.

| Interface | Input |
|---|---|
| `recto_review.py` | Binary multipage TIFF, plane method |
| `recto_extensions.py` | TIFF and dense uncompressed Zarr v2 ZIP, all three methods |
| `ome_review.py` | Local multiscale OME-Zarr (NGFF 0.4/Zarr v2), all three methods; raw, gzip, zlib and Blosc1 chunks |

A reviewer supplies a suspect ZYX coordinate, or two adjacent sites for hybrid correction. Ridge uses aligned CT. Each method returns an auditable JSON proposal or explicit abstention, with before/after hashes and inverse edits. OME-Zarr also supports export of local original-label, corrected-label and CT preview volumes for the VC3D workflow.

## Quick start

Python 3.11+ with Pillow and NumPy. The tests generate their own synthetic fixtures.

```sh
python -m pip install -r requirements.txt
python -B independent_demo_test.py
python -B demo_extensions.py
python -B demo_ome.py
```

For Blosc1 coverage install the optional dependency in `requirements-ome-blosc.txt`; the full test also uses the system C Blosc1 library to generate independent compressed fixtures.

The [TIFF/Zarr guide](EXTENSIONS.md) and [OME-Zarr/VC3D guide](OME_VC3D.md) include actual command examples, input contracts, output formats and coordinate mapping.

## Verified VC3D workflow

The official VC3D Linux headless renderer (f7756c7, 3 November 2026) successfully read and rendered all three exported local OME-Zarr volumes. It reproduced every expected pixel in the synthetic central 3×3 reference region: original labels **9/9**, corrected labels **9/9**, CT **9/9**. The source and preview stores remained unchanged.

[Run the VC3D demonstration](OME_VC3D.md#reproduce-the-vc3d-consumer-test) · [Exact consumer results](VC3D_QUALIFICATION.json)

Operational qualification also covers the original TIFF CLI (10 checks), TIFF/Zarr extensions (22 checks), OME-Zarr interface (48 checks) and comparative image renderer (4 checks). These software checks are separate from the scientific experiments on official scroll data.

## Visual evidence and provenance

The [comparative figure guide](RECREATE_FIGURES.md) provides the exact official source references and recorded cases for regenerating four-panel CT/label comparisons on Scrolls 1 and 4. Original source datasets are obtained directly from their publisher. [Data attribution](DATA_ATTRIBUTION.md) records the EduceLab-Scrolls and Vesuvius Challenge references.

## Evaluation scope

The scientific measurements quantify recovery of controlled displacements in supplied derived recto labels, with task-matched local reference methods and clean controls. The tool is intended for local, reviewer-directed correction, not automatic natural-defect discovery, full-scroll segmentation, or physical recto ground truth. The qualified VC3D path is headless rendering of local preview volumes. Supported input subsets and coordinate requirements are specified in the interface guides.

[Contribution summary](CONTRIBUTION.md) · [MIT licence](LICENSE)
