# Showcase artwork audit

This script measures all eight selected ULTRA/LEGEND art sources using `data/characters.json`. It records dimensions, alpha bounds, visible occupancy and SHA-256. A technical resolution gate requires at least 900 px on the short edge and 1400 px on the long edge. This is not legal or final visual approval.

Outputs: `generated/broly-segmentation/showcase-artwork-audit.json` and `generated/broly-segmentation/showcase-artwork-audit.md`.

Run: `python .github/scripts/audit_showcase_artwork.py`.
