# Reversible topology-constrained recto-label correction for virtual unwrapping

Nigel Hutchinson — NH Applied

December 2026 Vesuvius Challenge Progress Prize contribution

NH Applied has developed an MIT-licensed, CPU-based correction tool to improve local recto annotation quality before downstream surface tracing and virtual unwrapping. It addresses suspected misplaced foreground voxels using local geometry, connectivity checks, explicit abstention and auditable reversible sparse edits.

The contribution combines three closely coupled methods: plane correction, directional ridge correction and conservative hybrid paired-site repair. Independently evaluated frozen trials on official derived annotations from Scrolls 1, 4 and 5 demonstrate:

- Plane: 25/25 exact planted-displacement recoveries versus 7/25 for the matched local CT-edge comparator, preserving 15/15 clean controls.
- Ridge: 64/65 exact recoveries versus 39/65 for plane and 20/65 for CT-edge, preserving 33/33 clean controls.
- Hybrid: 27/44 exact pair recoveries versus 15/44 for matched independent proposals; residual voxel disagreement reduced by 37.5%, with 25/25 clean controls preserved.

All three methods are runnable through TIFF, Zarr v2 ZIP and local multiscale OME-Zarr interfaces, with consistent reversible JSON outputs. The official VC3D Linux headless renderer (f7756c7) consumed the exported original-label, corrected-label and CT preview volumes, matching all 27 expected synthetic reference pixels and preserving every source/preview byte. The repository includes the consumer demonstration, independently calculated expected values, setup and usage instructions, source attribution, validation comparisons and a local real-data comparative figure renderer.

The scientific results quantify controlled displacement recovery on official scroll annotations; the synthetic operational tests verify the working software interfaces. Together they demonstrate a modular, reviewer-directed surface-proofreading capability that supports more accurate annotations and reliable downstream virtual unwrapping. NH Applied continues its engineering research in support of the Vesuvius Challenge.

Public contribution: https://github.com/nigelhutch/nh-applied-vesuvius
