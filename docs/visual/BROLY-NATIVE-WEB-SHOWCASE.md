# Broly native-scale web showcase

## Objective
Deliver the Broly: Fury (DBL95-02L / character 730) visual study in the GitHub profile without requiring the user to supply a high-resolution master.

## Verified source
- File: `assets/characters/cut_730.webp`
- Canvas: 320 × 400 px
- SHA-256: `50ece63b9da51b1290a4259178caa195192eceeb7692995a08459e5ed4240de0`
- Alpha: valid transparent cutout.
- Source pose: matches the forward-fist Broly reference already recorded in the asset manifest.

## Rendering policy
- Source remains at exactly 1.0x; it is never enlarged for this web showcase.
- Output: 960 × 720 px, 24 frames, 100 ms per frame, looping.
- Character artwork stays static; motion is limited to original green/purple open energy arcs, perimeter lightning, particles and a 1 px whole-cutout idle drift.
- A selected upper-alpha silhouette is restored over the foreground frame to create a 2.5D out-of-bounds read.
- No hidden anatomy is fabricated; the silhouette overlay is not an anatomical mask.
- No claim is made that this reproduces official in-game animation.

## Quality gates
| Gate | Result | Interpretation |
|---|---|---|
| Source identity and alpha | PASS | Exact-pose transparent cutout verified |
| Native web display | PASS | Profile card displays at 1.0x source scale |
| 2.5D frame treatment | PASS | Hair/head/forward upper silhouette crosses the frame |
| Aura and motion loop | PASS | Original green/purple open arcs and effects animate |
| Large hero master | BLOCKED | 320 × 400 source is not a large-format master |
| Anatomical body rig | NOT CREATED | Requires reviewed masks, pivots and rest-pose reconstruction |

## Outputs
- `assets/prototypes/broly/preview/broly-web-showcase.gif`
- `assets/prototypes/broly/preview/broly-web-showcase-poster.png`
- `assets/prototypes/broly/preview/broly-web-showcase-report.json`

## Verification
- Visual pipeline run #37: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50082288666 — success.
- Profile artwork validator run #148: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50082295356 — success.
- README references the native-scale Broly GIF in the single canonical Legends Roster section.
- The large hero master and anatomical rig remain explicit stretch goals, not falsely marked complete.
