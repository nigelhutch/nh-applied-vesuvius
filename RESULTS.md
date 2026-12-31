# Research results and evidence scope

All experiments use controlled displacements at designated sites in official derived binary recto annotations. Independent evaluators checked trial rosters, matched baselines, local connectivity, exact inverse and source integrity. The historical scientific archive (57 files and 108 hash references) was independently audited. This release includes aggregate findings; original detailed scientific artifacts are retained separately for permitted review. Scientific measurements are not rerun by the synthetic quick-start test.

## Plane-only — runnable release core

| Dataset | Eligible planted / clean | Exact candidate / CT-edge | Incorrect clean edits candidate / CT-edge |
|---|---:|---:|---:|
| Scroll 1, four development ROIs | 21 / 25 | 21/21 vs 4/21 | 0/25 vs 5/25 |
| Scroll 1 frozen spatial ROI | 10 / 5 | 10/10 vs 3/10 | 0/5 vs 2/5 |
| Scroll 4 frozen named sample | 15 / 10 | 15/15 vs 4/15 | 0/10 vs 7/10 |
| Frozen validation only | 25 / 15 | 25/25 vs 7/25 | 0/15 vs 9/15 |

Eligibility: development 46/472 tiles; spatial validation 15/64; Scroll 4 25/125. All eligible trials including abstentions are counted. Planted residual XOR candidate 0/0/0, no-op 42/20/30, local CT-edge 34/14/22. On Scroll 4 full-halo 6/18/26 component counts: original 2/2/2, perturbed 17/2/2, candidate 2/2/2, comparator 10/5/2. Exact inverse and source integrity passed. A separate synthetic CLI qualification passed 10/10 operational checks; on a distinct official Scroll 5 sample the CLI safely abstained (not a positive natural correction).

## Directional ridge — separate validated research extension

| Frozen sample | Ridge | Original plane | Local CT-edge |
|---|---:|---:|---:|
| Scroll 1 | 38/38 | 36/38 | 16/38 |
| Scroll 5 | 26/27 | 3/27 | 4/27 |
| Combined | 64/65 | 39/65 | 20/65 |
| Incorrect clean edits | 0/33 | 0/33 | 21/33 |

98 eligible of 250 tiles; 152 ineligible. Zero wrong moves, one planted abstention, two residual XOR voxels, and one remaining 6-connected component discrepancy on Scroll 5. Relative topology and integrity criteria passed separately on both samples. A separate matched development ablation found no incremental benefit from the CT preference coefficient on that sample. No isolated CT benefit or performance-speed claim. Ridge is now runnable via recto_extensions.py; frozen algorithm and scientific evidence are unchanged.

## Hybrid paired-site repair — separate validated research extension

Frozen validation: 21/34 vs 10/34 on Scroll 1; 6/10 vs 5/10 on Scroll 5; combined 27/44 vs 15/44 for matched independent proposals. Residual XOR 60 vs 96, zero wrong moves and 0/25 clean edits for both arms. All seven predeclared checks passed separately on both samples. Eligibility 69/250 tiles; hybrid slower in observed same-quota executions (not an isolated benchmark). The earlier pure-joint method failed its strict gain criterion on both validation samples and is not promoted. This is a different task; do not pool its counts with single-site experiments. Hybrid is now runnable via recto_extensions.py; frozen algorithm and scientific evidence are unchanged.

## Scope

Distinct named official sample IDs do not certify physical scan-frame independence. The CT-edge comparator is a matched local reference, not a production surface solver. Results do not demonstrate automatic natural-error detection, physical recto truth, global topology guarantees, downstream training gains, community adoption or superiority to all existing tools. No raw source data or derived CT/label imagery is redistributed.
