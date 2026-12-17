# Broly Fury hybrid-rig prototype

This prototype is intentionally isolated from the live profile. It does not replace any production GIF or README asset.

## Verified source

- Character: Broly: Fury, DBL95-02L, DBLegends character ID 730.
- Repository source: `assets/characters/cut_730.webp`.
- The current source is a single flattened transparent cutout. It is not an articulated character rig.
- The source image has been visually inspected. Its foreshortened forward hand, hair silhouette and torso are useful for a selected-part pop-out test.

## Root-cause finding

The previous renderer animated the aura with generic vector ribbons and moved/cropped a flattened cutout. That cannot produce authentic articulated body motion. The existing `assets/characters/parts` folder contains Vegito (ID 554) parts, not Broly parts; its coordinates must never be reused for Broly.

## Production pipeline

1. Preserve `cut_730.webp` as immutable master reference.
2. Open the source in Krita. Create a registered-canvas document and manually segment the parts listed in `broly_rig_spec.json`.
3. Reconstruct hidden pixels under overlaps before exporting any moving part. Do not use rectangular crops or copy Vegito pivots.
4. Save the editable layered document as ORA (and optionally PSD), then export each part as transparent PNG/WebP on the same canvas.
5. Rig the verified layers in Blender. Use restrained hybrid motion: torso/head almost still; shoulders and arms pose-preserving; hair and clothing secondary follow-through; energy more active than the body.
6. Build aura as separate hand-authored frame-based layers: broad irregular green flame tongues, secondary green-yellow light, purple accent arcs, short lightning and sparse energy fragments. Avoid concentric rings, generic zigzags and random confetti.
7. Composite two deliverables from the same master: (A) transparent character animation, (B) selective 3D pop-out card. Only selected hair/head/hand/shoulder layers cross the frame boundary.
8. Export lossless master frames, animated WebP, and a GIF fallback. Compare the export against the original source at 100% zoom.

## Required part exports

Create `assets/prototypes/broly/parts/` with the same registered canvas for every image. Required names are listed in the JSON manifest. Keep the untouched source as fallback.

## Why no fake rig is committed

Automatic separation of a flattened anime illustration cannot reliably infer hidden anatomy, finger boundaries, or joint pivots. A generated mask may help as a selection draft, but it is not an approved rig until manually cleaned and checked against the source. This branch therefore records the verified source and rigging contract without pretending that body articulation is already complete.

## Acceptance checklist

- [ ] All part layers manually segmented and registered.
- [ ] Hidden anatomy reconstructed.
- [ ] Assembled still visually matches the source.
- [ ] Hybrid body motion passes joint and silhouette inspection.
- [ ] Aura resembles the supplied Broly reference in shape and timing, not just color.
- [ ] Both transparent and pop-out outputs loop seamlessly.
- [ ] Full-resolution character detail is preserved.
- [ ] No player controls are baked into the assets.
