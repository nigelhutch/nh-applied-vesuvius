# NH Applied | Reversible recto-label correction

**Version 0.2.0 — MIT-licensed, CPU-oriented engineering contribution.**

NH Applied developed a topology-constrained local correction method for reviewing suspicious voxels in binary 3D recto annotations. The method estimates surrounding surface geometry, abstains on ambiguity, checks local connectivity, and proposes source-bound reversible sparse edits. It complements surface tracing, proofreading and virtual unwrapping workflows.

![Controlled validation across official scroll samples](validation_comparison.svg)

## Scientific evidence

| Independently evaluated frozen validation | NH Applied exact recovery | Matched local reference | Incorrect clean edits |
|---|---:|---:|---:|
| Plane-only, Scrolls 1 and 4 | 25/25 | 7/25 | 0/15 vs 9/15 |
| Directional ridge, Scrolls 1 and 5 | 64/65 | 20/65 | 0/33 vs 21/33 |
| Hybrid paired-site repair, Scrolls 1 and 5 | 27/44 | 15/44 | 0/25 both |

These separate controlled validation cohorts use official derived recto labels, with original data and matched reference methods. The ridge method also outperformed the original plane-only method on the same 65 trials (64/65 vs 39/65). Do not pool the different tasks. See [RESULTS.md](RESULTS.md) for full denominators, additional controls, residual errors and provenance.

## Quick start

Python 3.11+ with Pillow and NumPy; operational qualification exercised Python 3.13.5, Pillow 12.3.0 and NumPy 2.3.5. The original TIFF CLI also passed the laboratory's Python 3.14.4/Pillow 12.1.1 tests.

```sh
python -m pip install -r requirements.txt
python -B independent_demo_test.py
python -B demo_extensions.py
```

The independent portable extension suite passed **22/22** synthetic operational checks across plane, ridge and hybrid proposals on both TIFF and a defined Zarr v2 ZIP subset, including exact correction, reversal, clean abstention, chunk-boundary parity, refusal of invalid inputs and source immutability. These are operational tests, separate from scientific benchmark results.

## Use the methods

The original `recto_review.py` remains unchanged and works with binary multipage TIFF. The new `recto_extensions.py` exposes all three frozen methods through one interface, accepting either TIFF or a dense, uncompressed Zarr v2 ZipStore. See [EXTENSIONS.md](EXTENSIONS.md) for commands and supported format details.

A supplied suspect coordinate (ZYX), its source SHA-256 and complete local context are required. Ridge also requires paired CT. Hybrid uses two axially adjacent queries. Output is a JSON proposal or explicit abstention, with source identity, old/new labels, local before/after hashes and inverse edits. Inputs are never modified. Review the proposal before applying to a derived copy.

## Comparative imagery

The public chart visualises independently measured real-data trial counts. [RECREATE_FIGURES.md](RECREATE_FIGURES.md) provides source links, exact sample hashes and a tested local renderer to reconstruct four-panel comparisons from retained Scroll 1 and Scroll 4 records. Original CT/label data and derived pixel panels are not redistributed. The renderer reconstructs recorded edits, not a new evaluation.

## Scope

This contribution concerns controlled planted-displacement recovery at supplied sites on official derived annotations, not automated natural-error discovery or physical recto ground truth. The comparison is against task-matched local reference methods, not all production surface solvers. The Zarr reader supports a specific v2 ZIP subset; arbitrary codecs, native VC3D, tifxyz and full OME-Zarr integration are not claimed. The frozen algorithms are unchanged.

Data used in preparation were obtained from the EduceLab-Scrolls dataset and Vesuvius Challenge derived recto annotations. See [DATA_ATTRIBUTION.md](DATA_ATTRIBUTION.md) for official sources and citation. The MIT licence applies only to the original NH Applied contribution, not external datasets or unrelated software.
