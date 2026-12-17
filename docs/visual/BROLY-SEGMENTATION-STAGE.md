# Broly segmentation — Stage 1 execution notes

Status: preparation tooling committed; anatomical annotation not yet approved.  
Character: Broly: Fury / DBL95-02L / character ID 730.  
Source master: `assets/characters/cut_730.webp`.

## Why this stage is necessary

The source pose is verified against the user's supplied forward-fist Broly reference. The existing cutout is one flattened transparent image. It cannot produce independent hair, hand, forearm, torso and leg motion without anatomical segmentation. Rough rectangular splits would cut through joints, create holes and break the silhouette.

## Implemented preparation

Run the GitHub Actions workflow **Broly segmentation review pack** manually on branch `feat/broly-visual-quality-gate-v1`.

The workflow:
1. Loads the checked-in source cutout.
2. Measures dimensions, alpha extrema, visible bounding box, visible occupancy and semi-transparent edge fraction.
3. Exports a coordinate-grid preview for precise annotation.
4. Exports a JSON annotation template for nine anatomical regions and two frame-crossing occlusion groups.
5. Uploads review files as a 14-day Actions artifact.

It intentionally does not create fake anatomical masks or pivots.

## Annotation requirements

- Trace actual anatomical boundaries from the source artwork.
- Use a common full-canvas coordinate system for every mask.
- Record a real pivot for each moving part.
- Reconstruct hidden joint pixels only where needed and review against the original.
- Assemble all parts at rest and compare with the untouched source.
- Do not animate until reconstruction seams and alpha halos pass review.

## Root-cause / impact / solution / fallback / validation

| Problem | Root cause | Impact | Primary solution | Fallback | Validation |
|---|---|---|---|---|---|
| Character is one static cutout | No reviewed per-part masks | Only aura can move authentically | Anatomical masks and pivot manifest | Keep intact source with depth-only motion | Rest-pose reconstruction matches source |
| Bad body segmentation | Rectangle slicing crosses joints | Holes, detached limbs, rubbery motion | Manual contour tracing / approved segmentation tool | Do not rig; retain still art | Alpha seam and RGB reconstruction checks |
| Fake pop-out | No separate front/back occlusion | Character looks cropped, not beyond frame | Hair/fist masks in front of frame with body behind | Static depth composite | Two silhouette crossings visible at target widths |
| Unknown animation source | Metadata references missing `assets/animatedarts` files | Cannot claim original game animation is available | Locate and verify accessible source | Reference-guided reconstruction, labeled honestly | Source manifest and frame-by-frame visual review |

## Next gate

Stage 1 is complete only when coordinate grid and annotation template have been reviewed, masks and pivots are populated, and assembled still passes source reconstruction QA. Stage 2 then builds aura and body motion separately.


## Higher-resolution / original-animation source lead
The DB Legends Hub page for character 730 exposes an Animation section, an interactive 3D model, and a Download assets endpoint:
- Character page: https://dblegendshub.com/characters/base/730
- Download endpoint: https://dblegendshub.com/download_assets.php?character_asset_name=0730_BrolyB_730

The download endpoint could not be retrieved in this execution environment. The asset archive, formats, provenance, and reuse terms are therefore unverified. Do not build a rig from guessed or unverified assets. If the pack is obtained and its terms permit the intended use, inspect the exact source layers and animation before proceeding.


## Official reference and next-stage motion brief
See `docs/visual/BROLY-STAGE-2-MOTION-BRIEF.md`. The official Bandai Namco reference confirms the two transformation sequence and Full Power Guard Action. The proposed 2.4-second loop is a design target, not a claim about the exact original game's timing.
