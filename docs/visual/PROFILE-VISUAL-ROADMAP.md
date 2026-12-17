# Profile Visual Upgrade — Master Roadmap & Project State

Project: MRaihan-XXL GitHub profile visual system  
Status: active, staged delivery  
Working branch: `feat/broly-visual-quality-gate-v1`  
Baseline: `main` at branch creation  
Primary reference database: https://dblegends.net/characters?rar=ULTRA%2CLEGEND

## Fixed creative direction

- Keep SSB Vegito as the primary identity / hero.
- Use Broly as the first visual prototype to prove the production pipeline.
- Use eight selected ULTRA / LEGEND supporting characters in Legends Showcase after the prototype gates pass.
- Use the user's supplied Broly GIFs as visual direction for organic green/purple energy movement and aggressive forward depth, not as proof of exact DB Legends animation frames.
- The desired composition is an upper-body character portrait with selected silhouette regions (hair, head, fist/hand, elbow, shoulder) breaking the frame edge.
- Character identity, pose, anatomy, costume, and signature effects must be sourced from the correct DB Legends unit. Do not approximate with unrelated artwork or generated substitute anatomy.
- Keep README assets autoplaying and looping. A real Play/Pause interaction belongs in a companion HTML demo, not a fake control embedded in an image.
- Maintain a static fallback, transparent backgrounds where needed, responsive legibility, reduced-motion behavior, and bounded file size.

## Accuracy policy

The requested 100% match is the acceptance aspiration. It cannot honestly be guaranteed before the exact reference assets and animation have been acquired and compared. Never claim 98% or 100% fidelity based only on color resemblance or an attractive render. Record source provenance and compare approved reference stills/frame timing. Any unverified source or unsupported motion must be marked as such.

## Stage plan and persisted decisions

### Stage 0 — Audit / specification (completed)
- Audited README, character metadata, showcase generator, editorial hero generator, animation renderer, workflow, rig contract, and existing Vegito part layout.
- Identified a major mismatch: showcase can fall back to a single static cutout with generic transform motion while aura moves independently.
- Existing pipeline has 12-frame GIF output in `.github/scripts/render_animated_assets.py`; 12 frames are insufficient evidence of high-fidelity character animation.
- Existing rig renderer accepts manually-authored layers, pivots and transforms; it does not reconstruct authentic anatomy or automatically decode the DB Legends animation source.
- Added `docs/visual/BROLY-PROTOTYPE-QUALITY-GATE.md`.

### Stage 1 — Broly source, segmentation and rig (current)
Verified prototype unit: Broly: Fury, LEGEND, DBL95-02L, character ID 730.
Existing repository metadata points to:
- Character page: https://dblegends.net/character/730
- Original cutout path: `assets/characters/cut_730.webp`
- Animation scene candidate: `assets/animatedarts/730/base/scene.json`
- Transparent sprite layer candidate recorded in metadata: `assets/animatedarts/730/img/0730_BrolyB_730_Chara_02.webp` (not found in the current repository tree).
- Existing source metadata is in `data/characters.json`.

The repository cutout `cut_730.webp` has now been visually inspected and its forward-fist pose matches the user's supplied Broly reference. DBL51-03U / character 495 was rejected because it is a different standing pose. Source pose is confirmed. Important blocker: the referenced `assets/animatedarts` directory, scene JSON and Broly sprite layer return 404 in the current repository tree, despite being referenced in metadata. The original animation source is therefore not currently available in this repo. Locate and verify an accessible lawful source; otherwise create a clearly labeled reference-guided reconstruction from the verified cutout and user-supplied GIFs.

Deliverables:
- Immutable source and provenance manifest.
- Full-canvas transparent master.
- Individually masked, registered layers with no guessed pivots.
- Rig manifest with verified pivots, z-order, occlusion and motion constraints.
- Still composition proof with two or more deliberate frame crossings.
- Rendered animation contact sheet and loop preview.

### Stage 2 — Broly motion and aura (blocked by Stage 1)
- Inspect available animation scene / sprite layers and determine whether the published assets can be reconstructed lawfully and technically.
- Prefer original animation data when it is available and permitted; otherwise author a reference-guided reconstruction and label it as such.
- Separate body motion, aura motion, lightning and particles.
- Render a high-frame-count sequence, check loop continuity and inspect every critical frame.
- Do not use generic rings or arbitrary procedural ribbons as a substitute for character-specific energy behavior.

### Stage 3 — SSB Vegito hero (after Broly approval)
- Main hero remains ULTRA SSB Vegito DBL61-01U / character ID 554.
- Existing original cutout: `assets/characters/cut_554.webp`.
- Existing scene reference: `assets/animatedarts/554/base/scene.json`.
- Existing six-part Vegito image layout is in `assets/characters/parts/parts_layout.json`; it is a rough registered partition, not automatically a validated anatomical rig.
- Revalidate every mask, pivot, hidden-pixel reconstruction and frame crossing before using it for motion.
- Preserve the desired upper-body composition and build the foreground hand/hair/head depth layers separately.

### Stage 4 — Legends Showcase (after Vegito approval)
- Eight supporting units are currently recorded in `data/characters.json`: four ULTRA and four LEGEND.
- Existing metadata includes IDs, names, elements, source pages, artwork paths, portrait crop and aura palette.
- Recheck the live database before final selection; do not silently replace units or interpret LEGEND as a separate LR rarity unless the source supports it.
- Increase character scale and card art area; each card needs its own silhouette-aware composition, frame crossings, aura behavior and motion source.
- A character without validated body layers must not be described as fully articulated.

### Stage 5 — Developer Intelligence motion
- Source values remain the verified GitHub snapshot, not invented sample metrics.
- Animate count-up, chart reveals, language bars, repository activity and transitions only when the data is available.
- Distinguish data animation from character animation; do not use fake Play controls in README images.

### Stage 6 — Integration / release QA
- Validate SVG/XML, image alpha, unique IDs, frame count, meaningful frame differences, loop continuity, file-size budget and static fallback.
- Review rendered contact sheets at desktop and mobile sizes.
- Test actual GitHub README rendering, not just a local browser.
- Confirm scheduled workflows do not overwrite approved assets with lower-quality output.
- Promote to `main` only after all gates pass and the user approves the visual proof.

## Current progress snapshot

- Audit/specification: complete.
- Dedicated working branch: created.
- Broly quality gate: saved.
- Master roadmap and asset/rig manifests: saved in this branch.
- Broly source pose: verified against user reference (DBL95-02L / character 730).
- Animation-source blocker: metadata references `assets/animatedarts`, but the directory and Broly scene/layer files are absent from the repository tree.
- Stage 1 preparation tooling: committed (`prepare_broly_segmentation.py`, manual Actions review workflow, and segmentation stage notes).
- Stage 1 source inspection: PASS. GitHub Actions run #1 generated a 320x400 coordinate grid and annotation template; alpha extrema 0–255, bbox [5,52,311,346], visible occupancy 41.98%, semi-transparent edge pixels 9.24%.
- Resolution blocker: 320x400 is too small for a large hero/showcase master; acquire a higher-resolution exact-pose source before final mask work.
- Anatomical masks and pivots: not yet created; no rectangles or guessed anatomy will be accepted.
- Actual Broly rigging / final animation: not yet complete.
- Vegito, Showcase and dashboard redesign: not yet complete.
- No production README assets have been replaced and no changes have been merged to main.

## Problem-solving rule

Every discovered issue must include: root cause, impact, primary solution, implementation files/architecture, fallback if blocked, and objective validation. No problem-only audit entries or vague "polish it" tasks.


### Stage 1 execution update (2026-12-17)
- Added `.github/scripts/prepare_broly_segmentation.py` to inspect the source alpha and export a coordinate-grid preview, machine-readable source report, and nine-part annotation template.
- Added `.github/workflows/broly-segmentation-review.yml` (manual dispatch only) to run the inspection and upload the review pack as an Actions artifact.
- Added `docs/visual/BROLY-SEGMENTATION-STAGE.md` with the mask/pivot requirements, failure causes, solutions, fallbacks, and validation gate.
- The preparation script intentionally does not auto-generate anatomical masks. A flat cutout does not contain enough depth information to safely infer occluded joints.
- Next action: run the manual workflow on this feature branch, inspect the generated coordinate grid and source report, then create reviewed masks and pivots.


### Stage 1 measurement results
- GitHub Actions run: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50070205033
- Review artifact: `broly-segmentation-review-1` (coordinate grid, annotation template, source report; expires 2026-12-31).
- Measured canvas: 320 × 400 px.
- Alpha extrema: 0–255 (valid transparency).
- Visible alpha bounding box: [5, 52, 311, 346].
- Visible-pixel occupancy: 41.9836%.
- Semi-transparent pixels: 9.2372% of visible pixels.
- Decision: preserve this as pose proof and low-resolution preview only. Do not upscale it as a substitute for a higher-resolution master.
- Permanent source measurements and annotation template are stored under `assets/prototypes/broly/`.


### External source lead discovered
- DB Legends Hub character page: https://dblegendshub.com/characters/base/730
- The page exposes an Animation section, an interactive 3D model, and a Download assets link.
- Download endpoint: https://dblegendshub.com/download_assets.php?character_asset_name=0730_BrolyB_730
- The endpoint could not be downloaded from this execution environment. No claim is made that the archive has been acquired, that it contains a specific rig/animation format, or that its terms permit reuse.
- Next: acquire the pack through the public page if permitted, inspect archive contents and usage terms, then determine whether original source layers/animation can be used. Otherwise use reference-guided reconstruction and clearly label it.


### Stage 2 preparation update — official reference map
- Preferred official identity/form source: https://dble.bn-ent.net/news/en/character/7262/ (published 2026-05-22).
- Official embedded video: https://www.youtube-nocookie.com/embed/iaCCJK-lgpg. It is recorded as a visual reference, not an extracted asset source.
- Official wallpaper-gift announcement: https://dble.bn-ent.net/news/en/other/7324/. The page offers original wallpapers/icons, but this is not treated as permission to extract/redistribute modified character layers.
- Verified form sequence: Broly: Fury → Super Saiyan Broly → Super Saiyan Broly: Full Power, via two Autocounters. Full Power also has a Guard Action.
- Added `docs/visual/BROLY-STAGE-2-MOTION-BRIEF.md` with a 2.4-second loop proposal, separate FX/body layers, source handling and acceptance gates.
- Motion timings are design proposals, not claimed to be measured from official footage.
- Production animation remains blocked until a higher-resolution approved master and reviewed anatomical rig are available.


### Stage 1 execution update — source gate and intake (2026-12-17)
- Corrected the source-preparation logic: the previous 300 × 400 minimum could mark the 320 × 400 pose proof as eligible for review even though it was not production-grade.
- Added a production source threshold of at least 900 px on the short edge and 1400 px on the long edge.
- Added SHA-256 source fingerprinting.
- Added automatic preferred source intake paths under `assets/prototypes/broly/source/` for PNG, WebP, and TIFF masters; legacy cutout remains a pose-proof fallback only.
- Extended the review artifact retention to 30 days.
- GitHub Actions run #13 succeeded: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50072785546
- Artifact `broly-segmentation-review-13` confirms the current 320 × 400 source is classified as `pose_proof_fallback` and production resolution gate is `BLOCKED`, as intended.
- Verified source SHA-256: `50ece63b9da51b1290a4259178caa195192eceeb7692995a08459e5ed4240de0`.
- DB Legends Hub page was inspected and shows Animation, 3D model, and Download assets sections. Its download endpoint was not accessible through the available retrieval path; archive contents and usage terms remain unverified. Do not treat it as a production source yet.
- Current blocker remains exact-pose high-resolution Broly master with documented provenance and permitted use. Masks, pivots, rest-pose reconstruction, pop-out still, and body/aura animation remain not created.


### QA checkpoint — 2026-12-17
The native-scale Broly web showcase and the eight-card roster have passed the latest automated pipeline. README-local asset validation reports 9 checked images, no missing files and no oversized files. SSB Vegito hero concept is also rendered. Remaining stretch goals are a larger Broly master, reviewed anatomical segmentation/body rig, detailed mobile/desktop visual review, and final approval before merging to `main`.
