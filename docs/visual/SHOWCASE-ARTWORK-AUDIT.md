# Showcase artwork audit

This script measures all eight selected ULTRA/LEGEND art sources using `data/characters.json`. It records dimensions, alpha bounds, visible occupancy and SHA-256. A technical resolution gate requires at least 900 px on the short edge and 1400 px on the long edge. This is not legal or final visual approval.

Outputs: `generated/broly-segmentation/showcase-artwork-audit.json` and `generated/broly-segmentation/showcase-artwork-audit.md`.

Run: `python .github/scripts/audit_showcase_artwork.py`.


## Main hero included in the source audit
The audit now includes SSB Vegito (DBL61-01U / character ID 554) as the separate main hero, in addition to the eight supporting cards. The current SSB Vegito cutout is 629 × 1353 px, while Super Saiyan Goku (ID 680) is 505 × 1053 px. Neither passes the 900 px short-edge production gate. The other seven supporting images are 320 × 400 px. All nine alpha checks pass.
