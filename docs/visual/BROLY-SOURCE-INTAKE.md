# Broly source intake specification

Drop an exact-pose, high-resolution transparent master into this branch at one of these paths (first existing path wins):
1. `assets/prototypes/broly/source/master.png`
2. `assets/prototypes/broly/source/master.webp`
3. `assets/prototypes/broly/source/master.tif`

Requirements:
- Exact unit and pose: Broly: Fury, DBL95-02L / character ID 730, forward-fist pose matching the approved reference.
- Transparent RGBA/alpha background; no screenshot border, watermark removal, or flattened card UI.
- Minimum short edge 900 px and long edge 1400 px. Prefer substantially higher resolution where a lawful, original source is available.
- Preserve the downloaded/original file bytes. Do not upscale the 320 × 400 preview and label it as original.
- Record source URL, acquisition date, creator/rightsholder, usage terms, and SHA-256 in the asset provenance record before production use.
- A third-party archive is not approved merely because it is downloadable; inspect package contents and terms first.
- If exact-pose source or intended use cannot be verified, keep it as reference-only and do not create a production rig.

The existing preparation workflow automatically prefers the files above. If none exists, it falls back to `assets/characters/cut_730.webp` and correctly reports the production resolution gate as BLOCKED. A successful workflow run only means the review pack was generated; it does not mean the artwork passed the production gate.

## What happens after intake
1. Workflow records source dimensions, alpha bounds, visible occupancy, and SHA-256.
2. Coordinate grid and anatomical annotation template are regenerated against the selected master.
3. Human review traces the nine anatomical regions and frame-crossing occlusion groups.
4. Rig creation remains blocked until masks, pivots, rest-pose reconstruction and source provenance are approved.
