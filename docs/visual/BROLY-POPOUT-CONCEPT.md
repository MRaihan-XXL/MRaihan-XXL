# Broly 2.5D pop-out concept

This stage moves beyond planning and renders a real animated visual concept using the exact-pose Broly cutout already stored in the repository.

## Outputs
- `generated/broly-segmentation/broly-popout-concept.gif` — 36-frame looping motion study.
- `generated/broly-segmentation/broly-popout-concept-poster.png` — static poster frame.
- `generated/broly-segmentation/broly-popout-concept-report.json` — dimensions, frame timing, source and limitations.

## Design implementation
- Dark cinematic frame with green/purple aura, perimeter lightning and moving sparks.
- Broly is layered behind the frame; a silhouette overlay brings the upper hair/head and forward fist above the frame edge.
- Motion is limited to aura, particles, lightning and a subtle whole-cutout drift. It does not pretend to be a skeletal body rig.
- The pop-out mask is a broad hand-authored silhouette region, not a final anatomical segmentation mask.

## Quality and source caveat
The source cutout is 320 × 400 px. The concept renderer scales it for layout testing, but this does not create new detail. The production source gate remains BLOCKED until a high-resolution source with verified provenance and permitted usage is obtained.

## Reproduction
Run:
```bash
python .github/scripts/render_broly_popout_concept.py
```
The existing GitHub Actions review workflow runs this script and uploads all generated evidence for 30 days.

## Acceptance criteria before production
1. Visual review confirms the frame crosses the hair/head and forward fist cleanly.
2. No visible mask edge, missing anatomy, or duplicated body artifacts.
3. The source master is production-grade and provenance-reviewed.
4. Final anatomical masks, pivots and rest-pose reconstruction pass.
5. Body rig and aura animation are independently reviewed.
