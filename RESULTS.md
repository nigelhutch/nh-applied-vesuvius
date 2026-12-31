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

98 eligible tiles of 250. Zero wrong moves and one planted abstention; two residual XOR voxels and one remaining 6-connected component discrepancy on Scroll 5. Relative topology and integrity criteria passed separately on both samples. The comparison measures the complete ridge method, not an isolated contribution from its CT preference or execution speed.

## Hybrid paired-site correction

| Frozen sample | NH Applied exact pair recovery | Matched independent proposals |
|---|---:|---:|
| Scroll 1 | 21/34 | 10/34 |
| Scroll 5 | 6/10 | 5/10 |
| **Combined** | **27/44** | **15/44** |

Residual XOR fell from 96 to 60, a 37.5% reduction. Both methods preserved all 25 clean controls; NH Applied made zero wrong moves. All seven predeclared checks passed separately on both samples. Eligibility: 69/250 tiles. Paired-site and single-site trials measure different tasks.

## Interpretation and reproducibility

These frozen cohorts measure controlled planted-displacement recovery at supplied sites, not automatic discovery of natural defects or physical recto ground truth. The comparators are matched local reference methods; distinct official sample IDs do not by themselves establish physical scan-frame independence. No throughput or global topology guarantee is inferred. Dataset identities and attribution are in [DATA_ATTRIBUTION.md](DATA_ATTRIBUTION.md); see [RECREATE_FIGURES.md](RECREATE_FIGURES.md) for the retained illustrative real-data comparisons. Detailed scientific records and the independently audited archived harness are retained for technical review. The public synthetic demos verify the runnable interfaces rather than repeat the scientific benchmarks.
