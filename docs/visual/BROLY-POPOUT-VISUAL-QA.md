# Visual QA — Broly pop-out concept v1

Artifact: `broly-segmentation-review-14` (run 14, artifact ID 17125068560).
Poster and 36-frame GIF were downloaded and inspected.

## What works
- Exact pose identity matches the stored DBL95-02L cutout.
- Head/hair and forward fist visibly cross the frame boundary.
- The green/purple energy language supports the existing SSB editorial direction.
- The loop renders successfully and is stored as a workflow artifact.

## Fixes applied in the next iteration
- Move the card frame down to separate the header typography from the top frame edge.
- Increase canvas height to protect footer breathing room.
- Reduce animation to 24 frames × 100 ms to reduce GIF payload while keeping a 2.4-second loop.

## Roster artwork audit
Workflow run 16 inspected all eight supporting-card source files:
- 8/8 alpha checks passed.
- 0/8 passed the large-hero resolution gate (short edge >= 900 px; long edge >= 1400 px).
- Seven are 320 × 400 px; Super Saiyan Goku (ID 680) is 505 × 1053 px.
- SHA-256 fingerprints are stored in `assets/prototypes/broly/STAGE-STATUS.json`.

This is a repository-source limitation, not a reason to stop visual prototyping. The small transparent art can still be used for compact editorial cards and concept QA, but final large hero use requires a better source or a separately licensed high-resolution render.


## Durable repository evidence
The poster, render report and eight-character artwork audit are now persisted under `assets/prototypes/broly/preview/` by the GitHub Actions workflow. The animated GIF remains in the 30-day workflow artifact until the loop is approved for production integration. Generated preview commits are intentionally outside the workflow path filters to avoid recursive runs.
