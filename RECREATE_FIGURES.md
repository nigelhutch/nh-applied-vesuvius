# Recreate the retained real-data comparative panels

Recreate the Scroll 1 and Scroll 4 comparisons showing original supplied annotation, controlled displaced/clean input, NH Applied plane-only output, and matched CT-edge output. Two selected examples per scroll illustrate the correction workflow; the complete quantitative results are in [RESULTS.md](RESULTS.md). Use the official publisher data to reproduce the panels locally.

Obtain the corresponding original CT and label TIFFs directly from the [official dataset archive](https://dl.ash2txt.org/datasets/seg-derived-recto-surfaces/) under the [data terms](https://dl.ash2txt.org/LICENSE.txt):

| Sample | CT file under imagesTr/ | Label file under labelsTr/ |
|---|---|---|
| Scroll 1 | s1_z3456_y2496_x3264_0000.tif | s1_z3456_y2496_x3264.tif |
| Scroll 4 | s4_z1024_y1024_x1024_0000.tif | s4_z1024_y1024_x1024.tif |

```sh
python -B render_comparisons.py /path/to/s1_ct.tif /path/to/s1_label.tif --sample scroll1 --output scroll1_comparison.png
python -B render_comparisons.py /path/to/s4_ct.tif /path/to/s4_label.tif --sample scroll4 --output scroll4_comparison.png
```

Use the exact files identified in [illustrative_cases.json](illustrative_cases.json), which contains SHA-256 source identities and the four retained selected query/move records. The local renderer checks both source hashes before and after, verifies binary reference labels and recorded move consistency, and refuses to overwrite output. The renderer passed four synthetic operational checks: reconstruction, PNG decode/dimensions, exclusive output and source integrity. It reconstructs the recorded illustrative cases for direct visual inspection. Retain generated images locally and respect the publisher data-sharing terms.

Data used in preparation were obtained from the EduceLab-Scrolls dataset and Vesuvius Challenge derived annotations; see DATA_ATTRIBUTION.md.
