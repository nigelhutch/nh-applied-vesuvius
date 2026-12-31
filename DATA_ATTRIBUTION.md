# Data attribution and input references

Data used in preparation of this contribution were obtained from the EduceLab-Scrolls dataset and Vesuvius Challenge derived recto annotations. Cite Parsons, S., Parker, C. S., Chapman, C., Hayashida, M., & Seales, W. B. (2023), EduceLab-Scrolls: Verifiable Recovery of Text from Herculaneum Papyri using X-ray CT, https://doi.org/10.48550/arXiv.2304.02084 . Credit @richi, the Vesuvius Challenge contributors, and the villa voxelisation, proofreading and EDT/Frangi tools: https://github.com/ScrollPrize/villa .

Publisher archive: https://dl.ash2txt.org/datasets/seg-derived-recto-surfaces/ . Terms: https://dl.ash2txt.org/LICENSE.txt . Use publisher-provided access and observe source terms. Obtain the original data directly from the publisher. NH Applied's original contribution is released under the MIT licence; the source datasets retain their publisher terms.

For each sample ID below, the official CT file is imagesTr/<sample>_0000.tif and the paired label is labelsTr/<sample>.tif, relative to the archive above. The listed SHA-256 values are locally computed identities of the retained source bytes.

| Plane-only and operational demo sample | CT SHA-256 | Label SHA-256 |
|---|---|---|
| s1_z3456_y2496_x3264 | 64c6182c3430a8229be017f0df4b2fbc2f1e376870da2b68710d06b420d74899 | fa5637d42c61a1c6cac312bed501364e724c8f86e2678a90da138d011d391dd3 |
| s4_z1024_y1024_x1024 | 75145bb5924eef656ea8845e33cde0617774eeb615183c8ab0fccb3b72594a6e | d175aa625233ab3863dc8440703e9f3e8acce5fa905e770c122e321c5209a527 |
| s5_z5690_y1710_x3800 (operational abstention) | 105c229c8cde2cfba535cf43828834d3d99908a4ca363313d9bdd93e4884b1c1 | 75459a583df2dcbb10cac180339b71d69b11ef9a33b8b689057b58aaf788b602 |

Plane frozen spatial region: sample-local ZYX origin [128,16,16], 32³ on Scroll 1. Frozen Scroll 4 halo: [0,0,0], 60³, 50³ core at [5,5,5]. Operational Scroll 5 example: query [77,3,17], expected ABSTAIN.

Other frozen validation sample identities: ridge s1_z6528_y3840_x3648 and s5_z9180_y2090_x5700; hybrid s1_z5376_y3264_x4608 and s5_z8990_y2850_x3420. Their aggregate results are separately reported in RESULTS.md.
