# Execution Checkpoint — 2.5D Character Visual Study
Date: 2026-12-18
Repository: MRaihan-XXL/MRaihan-XXL
Branch: feat/dblegends-roster-source-2026-12-18

## Purpose
Record the first original visual study for the locked high-detail 2.5D character pipeline. This is a design exploration and composition reference, not the final Broly asset and not an official Dragon Ball character render.

## Direction preserved
- SSB Vegito remains the main profile hero.
- Broly remains the first detailed 2.5D benchmark.
- Eight support slots and the DBLegends-only roster eligibility source remain unchanged.
- The visual direction remains a half-body, frame-crossing composition with independent character / effects / depth planes as the intended eventual implementation.
- No roster selection or ranking is inferred from this artwork.

## Assets created
- Original study (PNG): https://photoshop-api.adobe.io/v2/short-url/urn:aaid:ps:US:fb4debd4-804c-4ae5-a04f-f4c528f196c8
- Targeted cleanup revision (PNG): https://photoshop-api.adobe.io/v2/short-url/urn:aaid:ps:US:f8052389-8fbe-4edb-95d1-515c95c33873
- Adobe edit reduced the source from 1792x2304 to 1593x2048 to satisfy the image-edit service limit. The revision is therefore not full-resolution.
- Firefly Board: https://firefly.adobe.com/boards/id/urn:aaid:sc:AP:ff8e89bb-6294-466e-91e4-0f50a9d38d6e
- Board ID: urn:aaid:sc:AP:ff8e89bb-6294-466e-91e4-0f50a9d38d6e
- Board placement: 2 assets added across two successful calls; 0 failed items.

## Visual QA — first pass
The revised image has a strong half-body silhouette, clear lime-green hair/aura, readable purple armor, dramatic lighting, and a visible foreground display frame. The targeted edit reduced the faint duplicate/ghosted lower-left limb and improved the foreground arm's overlap against the frame. This passes as a concept-study composition, not as a finished character-specific likeness.

### Issue 1 — duplicate/ghost limb artifact
- Cause: the initial one-pass image generation produced a faint extra/ghosted hand-and-arm shape in the lower-left.
- Impact: made the limb count and anatomy less readable.
- Primary solution: one targeted generative cleanup edit, keeping the main foreground fist and removing the duplicate.
- Implementation: edit the PNG in Adobe Firefly; revision recorded above and on the board.
- Fallback: if detailed review still detects an extra limb at 100% scale, use localized mask-based Photoshop cleanup rather than re-generating the entire composition.
- Objective validation: at 100% zoom, exactly one coherent pair of arms/hands is visible, with no semi-transparent duplicate limb in the lower-left.
- QA status: improved on visual inspection; still requires detailed anatomy review at full scale.

### Issue 2 — frame-break depth is still only partially convincing
- Cause: the visual is a single flattened raster with a thin foreground frame crossing the torso; it does not yet contain independently controllable depth planes.
- Impact: the subject/foreground occlusion cannot be reliably animated or re-ordered; the main brief's 2.5D parallax and frame-crossing interaction is not yet proven.
- Primary solution: decompose the approved composition into separately masked layers and composite with an explicit depth/occlusion order.
- Implementation: rear background → aura → rear particles/lightning → torso/body → hair groups → arms/fists → foreground frame sections → front particles/shadows; allow the near forearm/fist to render above the frame edge while the torso remains behind it.
- Fallback: build a small CSS/canvas depth demo from independently extracted transparent layers if a full image-layer decomposition route is unavailable; do not fake motion using a static image alone.
- Objective validation: a short real frame sequence shows the arm/fist crossing the frame edge with stable occlusion and no visible cutout halos or layer gaps.
- QA status: not yet implemented; the static image is a layout guide only.

## Content / rights boundary
The generated image deliberately depicts an original berserker-style warrior and avoids recreating a recognizable copyrighted character. It is useful to study framing, anatomy emphasis, green energy, particles, lighting, and frame-break depth. It is NOT a faithful Broly likeness, not official game art, and must not be substituted for the locked Broly character visual without review. DBLegends remains the only source for character roster identity and rarity; its database listing is not a license for game artwork.

## Remaining work / acceptance criteria
1. Human review the Adobe Board visual at full scale for composition, anatomy, hair silhouette, aura restraint, and frame-break illusion.
2. Once actual Broly reference artwork is rights-cleared or otherwise legitimately usable, make a dedicated character-specific study using that reference; compare silhouette, face, outfit, proportions and palette against the reference.
3. Decompose the approved composition into independent layers: rear aura, lightning, particles, body torso, left/right arms, fists, shoulders, hair groups, foreground frame, background, and shadows/highlights as appropriate.
4. Implement actual motion and a real frame sequence in the existing player; do not use static images or CSS-only fake playback as animation.
5. Run browser interaction tests and desktop/mobile visual QA.
6. Keep public-release artwork provenance gate in place. Existing inventory still reports 0/9 game artwork assets rights-cleared.

## GitHub / validation status
- The visual-study checkpoint is committed on this branch at the time of first save: 43e2e432b7a7c118b201cfb4623214438c01d0c1.
- No GitHub Actions run was visible for this checkpoint commit when checked; do not claim it passed CI.
- PR #18 remains open and draft. Its latest metadata reported mergeable=false / mergeable_state=dirty; conflict resolution and fresh validation are required before merge.
- Previous roster validation success on commit 9aed2407260bce01c28db67748918c2ffd9ce0d9 remains valid for that commit only.

## Validation summary
- Adobe generation succeeded for the original visual study.
- Targeted Adobe edit succeeded; the revised output was visually inspected.
- Firefly Board creation succeeded and the revised image was added successfully; 2 total board placements.
- This is not GitHub CI validation, not final profile integration, and not evidence of a real animation or rights clearance.
