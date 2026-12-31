# Scientific validation

NH Applied's three frozen correction methods were independently evaluated on official derived binary recto annotations. Controlled displacements provide a known reference for measuring exact recovery. Independent evaluators checked trial rosters, matched baselines, local connectivity, reversal and source integrity.

## Plane correction

| Dataset | Eligible planted / clean | Exact recovery: NH Applied / CT-edge | Incorrect clean edits: NH Applied / CT-edge |
|---|---:|---:|---:|
| Scroll 1, four development ROIs | 21 / 25 | 21/21 vs 4/21 | 0/25 vs 5/25 |
| Scroll 1 frozen spatial ROI | 10 / 5 | 10/10 vs 3/10 | 0/5 vs 2/5 |
| Scroll 4 frozen named sample | 15 / 10 | 15/15 vs 4/15 | 0/10 vs 7/10 |
| **Frozen validation only** | **25 / 15** | **25/25 vs 7/25** | **0/15 vs 9/15** |

Eligible tiles: 46/472 development, 15/64 spatial validation and 25/125 Scroll 4. All eligible trials, including abstentions, are counted. Residual XOR for planted trials across the three cohorts: NH Applied 0/0/0, no-op 42/20/30, CT-edge 34/14/22. On Scroll 4 the original full-halo 6/18/26-connected component counts were 2/2/2; the perturbed counts were 17/2/2. NH Applied restored 2/2/2 compared with 10/5/2 for CT-edge. Exact inverse and source integrity passed. The TIFF CLI also demonstrated safe abstention on a distinct official Scroll 5 sample.

## Directional ridge

| Frozen sample | Ridge | Plane | Local CT-edge |
|---|---:|---:|---:|
| Scroll 1 | 38/38 | 36/38 | 16/38 |
| Scroll 5 | 26/27 | 3/27 | 4/27 |
| **Combined** | **64/65** | **39/65** | **20/65** |
| Incorrect clean edits | 0/33 | 0/33 | 21/33 |

98 eligible tiles of 250. Zero wrong moves and one planted abstention; two residual XOR voxels and one remaining 6-connected component discrepancy on Scroll 5. Relative topology and integrity criteria passed separately on both samples. The measured improvement concerns exact recovery and local topology for the complete ridge method.

## Hybrid paired-site correction

| Frozen sample | NH Applied exact pair recovery | Matched independent proposals |
|---|---:|---:|
| Scroll 1 | 21/34 | 10/34 |
| Scroll 5 | 6/10 | 5/10 |
| **Combined** | **27/44** | **15/44** |

Residual XOR fell from 96 to 60, a 37.5% reduction. Both methods preserved all 25 clean controls; NH Applied made zero wrong moves. All seven predeclared checks passed separately on both samples. Eligibility: 69/250 tiles. Paired-site and single-site trials measure different tasks.

## Interpretation and reproducibility

The frozen cohorts quantify exact recovery of controlled planted displacements at supplied sites in official derived annotations, using task-matched local reference methods. The measured outcomes are correction accuracy, clean-control preservation, residual voxel disagreement, local topology, reversibility and source integrity. Validation is reported by named official sample. Sample identities provide dataset-level provenance; physical scan-frame independence would require separate confirmation. Dataset identities and attribution are in [DATA_ATTRIBUTION.md](DATA_ATTRIBUTION.md); see [RECREATE_FIGURES.md](RECREATE_FIGURES.md) for the illustrative real-data comparisons. Detailed scientific records and the independently audited archived harness are retained for technical review. The public synthetic demos provide reproducible operational verification of the runnable interfaces.
