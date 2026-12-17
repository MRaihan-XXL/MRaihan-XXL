# Root-Cause Analysis & Rebuild Plan — GitHub Profile Visual System
Date: 2026-12-17
Repository: MRaihan-XXL/MRaihan-XXL
Branch: feat/broly-visual-quality-gate-v1
Analysis baseline before this document: adfc65caa068c41e6f22e76218b833c6c400fa38

## Scope and change boundary
This is a read-only product/design and engineering analysis. No application code, workflow, README, configuration, or visual asset was changed. This document is a persistent planning checkpoint only.

## User's target outcome (source of truth for this plan)
- SSB Vegito (DBL61-01U / character 554) remains the main profile identity.
- Broly is the first prototype, not the final visual ceiling.
- Character identity, source pose, costume, anatomy, signature effects, and motion must match the correct Dragon Ball Legends unit.
- Build a cinematic upper-body portrait: torso remains inside the card/frame; selected hair, head, hand/fist, elbow, shoulder, and/or forearm layers break the foreground frame for a genuine 2.5D out-of-bounds effect.
- Aura, lightning, particles, impact accents, body motion, and frame interaction must be separately authored and character-specific.
- Vegito SSB and all eight Legends Showcase characters must receive the same quality discipline, not generic recolors of one aura template.
- Enlarge the eight-character showcase; the current compact four-column/two-row cards are not the intended final presentation.
- Add motion to developer data/stat cards where meaningful.
- A real Play/Pause control is desired for interactive previews. README image embeds cannot host a real JavaScript playback control; provide autoplay/loop media in README and a linked companion HTML demo with real controls (for example GitHub Pages) unless platform testing proves another supported implementation.
- Maintain static poster/fallback, reduced-motion behavior, responsive desktop/mobile layout, readable text, controlled asset size, and provenance.
- Do not substitute generated approximations for exact Dragon Ball Legends character art or claim official animation fidelity without direct source comparison.

## Critical accuracy distinction
The requested 98%/100% fidelity is an aspiration and approval target, not a metric that can be honestly claimed from visual resemblance alone. Only claim a specific fidelity level after comparing the exact selected DBL source, approved reference frames, pose, anatomy, effects, timing, and output. If official animation source is unavailable or reuse is not permitted, label the work as reference-guided reconstruction rather than official in-game animation.

## Root-cause analysis

### RC-01 — Flat cutouts are being asked to behave like articulated characters
Evidence:
- Broly source cut_730.webp is 320x400, a single transparent cutout.
- Broly rig.json is explicitly an unrigged schema shell with no parts or pivots.
- Broly masks, pivots, hidden-pixel reconstruction and rest-pose validation are not complete.
- Vegito parts_layout.json contains rough bounding boxes (hair_head, arm_left, torso, arm_hands, lower_body, legs), not reviewed anatomical masks, occlusion groups or validated pivots.
Impact:
- Whole-image movement dominates.
- Independent hair/arm/hand motion cannot be trusted.
- Joint seams, missing hidden pixels and sticker-like movement are likely.
Primary solution:
- Obtain an exact-pose high-resolution source or an approved 3D/2D source with usable layers.
- Create registered transparent layers, masks, pivots, z-order, occlusion groups and defensible hidden-pixel reconstruction.
- Review the assembled still before any motion.
Fallback:
- Keep the character static and animate only independently-authored FX; label it aura-only/reference-guided. Do not fake articulated motion.
Validation:
- Source checksum/provenance; mask overlays; pivot/occlusion review; assembled still comparison; at least two deliberate frame crossings; contact sheet review; no visible seams.

### RC-02 — Procedural aura is not source-matched DB Legends aura choreography
Evidence:
- Current renderers construct generic curves/ribbons, ellipse pulses, orbit-like paths, particles and lightning procedurally.
- Broly report says character is static except 1px whole-cutout drift.
- Roster renderer applies per-character colors/styles but shares a common motion construction.
Impact:
- Colors may be recognizable, but shape, direction, cadence, intensity and timing do not reproduce the selected unit's signature effects.
Primary solution:
- Build a reference sheet per unit (official character art/video or permitted source).
- Record aura silhouette, origin, direction, flame/energy tongues, lightning cadence, pulse timing, impact/charge/release beats and occlusion.
- Author character-specific FX layers and choreography; do not use a shared generic ring/ribbon as the primary identity.
Fallback:
- Use a restrained original effect and explicitly call it reference-guided, not exact game animation.
Validation:
- Side-by-side frame comparisons at matching crop; motion contact sheet; reviewer scoring; no face/hand/costume obstruction.

### RC-03 — Pop-out is a broad alpha crop, not anatomical depth compositing
Evidence:
- Broly renderer uses a polygon popmask over a static cutout.
- Roster renderer restores the upper 56% of the portrait alpha over the frame.
- Vegito concept uses a broad upper silhouette overlay.
Impact:
- The frame crossing can read as a cropped sticker rather than a body part coming through the frame.
Primary solution:
- Three-plane composition: rear frame/background; body layers inside frame; selected foreground body layers over the front frame.
- Separate exact regions (hair/head, fist/hand, elbow/forearm, shoulder) based on each character's pose.
- Add contact shadows, rim light, depth blur only where justified, and controlled perspective scaling.
Fallback:
- Use only one or two cleanly separable crossings and retain static pose; do not invent occluded anatomy.
Validation:
- Two or more measurable crossings; front/rear occlusion visible at desktop and mobile; mask edge and contact-shadow inspection.

### RC-04 — Current source dimensions and source availability block hero-quality output
Evidence:
- Broly 320x400 is marked pose-proof/native-size only; production threshold is 900px short edge and 1400px long edge.
- Current Broly animatedarts scene and sprite-layer paths referenced in metadata are absent from repository tree.
- Third-party asset download endpoint contents and terms have not been verified.
- Vegito source cut_554.webp is 629x1353; its six-part layout is only a rough partition.
Impact:
- Enlarging small art makes softness more visible; missing animation data prevents claiming exact in-game movement.
Primary solution:
- Verify source origin, exact unit, dimensions, alpha, checksum and usage terms before accepting it as production input.
- Inspect any acquired archive safely and record exact file inventory and rights/provenance.
Fallback:
- Use source at native/downscaled size for small preview; create a clearly labelled reference-guided reconstruction only when enough source material exists. Do not upscale as if it were a high-resolution master.
Validation:
- Manifest contains source URL, exact DBL ID, dimensions, SHA-256, alpha assessment, rights note, and source-role gate.

### RC-05 — Legends Showcase prioritizes count over character readability
Evidence:
- Current roster canvas is 1280x850, four columns by two rows, card geometry 282x302.
- Most art is 320x400 and displayed small.
- Motion is a shared 20-frame aura/particle loop; the upper 56% is used as pop-out.
- Current roster report explicitly says it is a repository-data candidate, not a live PvP tier ranking.
Impact:
- Character faces and details are small; there is insufficient space for a convincing character-specific 3D pop-out and motion.
Primary solution:
- Rebuild the showcase layout around large cards / editorial panels, potentially fewer cards per viewport with responsive scrolling or a 2x4 layout at desktop and one/two columns on mobile.
- Each card gets its own crop, frame crossing, aura design, motion source, and readiness status.
- Keep eight selected characters overall, but do not force all eight into a tiny single canvas.
Fallback:
- Use a large static roster poster and individual expandable/linked animated previews.
Validation:
- Desktop/mobile screenshots, legibility test, character visibility, image sharpness, animation file size, and per-card review.

### RC-06 — “Best eight” is not defined by a ranking rule
Evidence:
- Current eight IDs are hard-coded in render_roster_showcase.py.
- SHOWCASE-ROSTER-CANDIDATES.md calls them candidates and says live DB recheck is pending.
- Current candidate set is not proven to be the eight strongest or most popular units.
Impact:
- “Best” could mean highest current PvP tier, most-used by top players, highest rarity, visual icon status, or a balanced selection.
Primary solution:
- Define ranking criteria before locking the eight: current official Rating Match tier, current top-player usage data, rarity, character recognizability, source-art quality and visual composition potential.
- Save the data snapshot date and source URLs. Keep a transparent weighted score and manual override rationale.
- Canonical database rarity labels are ULTRA and LEGEND. Some official announcements use “LR” in promotional copy; do not silently rewrite canonical data labels.
Fallback:
- If current meta data is incomplete, use “editorial picks” rather than claiming “top 8 strongest.”
Validation:
- Reproducible candidate table with source date, ranking evidence, scoring and final approval.

### RC-07 — Data animation and playback controls are conflated
Evidence:
- README embeds animated images (GIF) for character showcase and developer data.
- An image can autoplay/loop but cannot expose a real user-controlled Play/Pause button by itself.
Impact:
- A decorative play icon on an image would be misleading/inert.
Primary solution:
- README: animated GIF/WebP preview plus static poster fallback.
- Interactive preview: linked companion HTML page with accessible Play/Pause, replay, reduced-motion support and per-section controls.
- Developer data: animate count-up, chart reveal, bars and transitions only when values are real and sourced; never animate by inventing metrics.
Fallback:
- Keep README image autoplaying with an adjacent link to the interactive page.
Validation:
- Test GitHub README rendering; verify controls actually pause/resume; keyboard and reduced-motion tests; compare displayed metrics with snapshot JSON.

### RC-08 — Existing validation tests structural success, not visual acceptance
Evidence:
- Current validator does not enforce all required animation assets, minimum frame count/duration, reference comparison or visual quality.
- CI green is not evidence of visual fidelity, anatomy correctness or least-privilege security.
Impact:
- A technically generated but visually poor output can be accepted.
Primary solution:
- Separate code validation, asset validation, animation validation and human visual QA.
- Require contact sheets, source-to-output comparison, frame-difference/loop checks, alpha/mask checks, responsive screenshots and a signed approval checklist.
Fallback:
- Block production integration and retain prototypes in the feature branch.
Validation:
- All automated gates pass and each visual dimension reaches the agreed score, with no critical defect.

## Product direction / target composition
1. Large upper-body character art, with torso primarily inside the frame.
2. Deliberate foreground crossings from character-specific parts (hair, head, hand/fist, elbow/forearm, shoulder).
3. Rear frame, character body, and foreground frame are separate layers.
4. Aura surrounds and reacts to character pose; it must not cover the face or important silhouette.
5. Lightning, particles, contact shadow, rim light and impact effects have distinct layers.
6. Character motion is subtle but anatomical and source-grounded; no arbitrary whole-image floating.
7. Distinct source-matched behavior for Broly, SSB Vegito and each showcase unit.
8. Larger eight-character showcase; responsive layout rather than eight tiny thumbnails.
9. Developer data animation must reveal genuine values and offer a meaningful static fallback.
10. README autoplay preview plus companion interactive playback demo with real controls.

## Tooling assessment
- Canva is not the root fix. It can help with manual layout/mockups, but it does not create validated anatomical masks, pivots, hidden-pixel reconstruction, source-matched animation or a reproducible rig pipeline.
- A repeatable layered pipeline is still needed. Use an image editor for manual mask/cleanup and visual QA; use a 2D compositing/animation tool or a 3D pipeline only where source assets support it. Choose the tool after inspecting exact DBL source formats; do not add Canva or another paid dependency by assumption.
- AI image generation must not be used to replace exact DBL character artwork or invent missing anatomy when exact fidelity is required.

## Playback architecture decision
- README images remain autoplay/loop media with static fallback.
- Real Play/Pause belongs in a companion HTML demo/site because an embedded README image cannot run its own interactive playback UI.
- Do not render an inert play button on a GIF.
- For data cards, use true values from generated snapshot JSON and animate transitions only.

## Current PR / engineering findings carried forward
- No canonical PRD.md was found on main or the feature branch; PRD compliance is BLOCKED until a user-approved PRD exists.
- P1: .github/workflows/live-profile.yml grants contents: write at workflow scope while pull_request runs repository-controlled code and Python scripts receive GITHUB_TOKEN.
- P2: profile validator accepts unreadable raster files.
- P2: validator silently skips local references escaping repository root.
- P2: validator does not enforce all required showcase assets, frame count/duration and reduced-motion behavior.
- P2: Broly stage status contains stale/contradictory checkpoints.
- P2: SSB concept GIF is generated but not persisted in permanent preview directory.
- P2: Broly review workflow gives write permission to the full render job.
- P2: Broly source candidate selection can stop at a corrupt first-existing file.
- P3: artwork audit Markdown header/data column mismatch.
- P3: GitHub Actions are pinned to mutable major tags rather than immutable SHAs.
- PR #13 should not be merged until security and validation blockers are resolved.

## Reproducible checks already available
Run from Git Bash at repository root:
```bash
git fetch origin
git switch feat/broly-visual-quality-gate-v1
git pull --ff-only
git diff --check origin/main...HEAD

python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install Pillow==11.1.0

python -m py_compile \
  .github/scripts/prepare_broly_segmentation.py \
  .github/scripts/render_broly_popout_concept.py \
  .github/scripts/render_broly_web_showcase.py \
  .github/scripts/render_roster_showcase.py \
  .github/scripts/render_ssb_hero_concept.py \
  .github/scripts/audit_showcase_artwork.py \
  .github/scripts/validate_profile_assets.py

python .github/scripts/prepare_broly_segmentation.py
python .github/scripts/render_broly_popout_concept.py
python .github/scripts/render_broly_web_showcase.py
python .github/scripts/audit_showcase_artwork.py
python .github/scripts/render_ssb_hero_concept.py
python .github/scripts/render_roster_showcase.py
python .github/scripts/validate_profile_assets.py
```
These prove the current renderers execute, not that the outputs meet final fidelity. Negative tests and visual review are separately required.

## Assumptions requiring explicit decision / PRD treatment
1. SSB Vegito DBL61-01U remains the main identity.
2. Broly DBL95-02L / ID 730 remains the first prototype and reference pose.
3. Exactly eight supporting characters are required.
4. The eight should be chosen from ULTRA and LEGEND/LEGENDS LIMITED source data.
5. “Best” means a blend of current meta evidence and visual suitability; exact weighting is not yet approved.
6. The upper-body-in-frame / selected-part-out-of-frame composition is the target.
7. The 3D pop-out should use anatomical part masks, not broad silhouette crops.
8. Exact in-game motion is preferred; reference-guided reconstruction is acceptable only when clearly labelled if original source is unavailable.
9. Each character needs character-specific aura and motion, not a shared generic effect.
10. The showcase should be larger than the current 4x2 compact board.
11. README autoplay and a companion page for actual playback controls are acceptable.
12. Developer-data animation should use real values and not fabricated motion.
13. Source artwork and any extracted animation must have verified provenance and permitted usage.
14. Canva is not a required dependency; tool selection depends on source format and required editability.
15. Existing repository and README architecture remain within scope unless user-approved design review says otherwise.

## Stage gates and progress
- Stage 0 — audit/specification: COMPLETE (existing project docs).
- Stage 0B — root-cause analysis and rebuild plan: COMPLETE (this document).
- Stage 1 — source acquisition/provenance for Broly: BLOCKED; exact high-resolution source and animation asset package not verified.
- Stage 2 — Broly anatomical segmentation/rig and static 3D pop-out proof: NOT STARTED / BLOCKED by Stage 1.
- Stage 3 — Broly source-matched aura and body animation: NOT STARTED / BLOCKED by Stage 2.
- Stage 4 — SSB Vegito source, segmentation, aura and body motion rebuild: NOT STARTED; current concept not approved.
- Stage 5 — eight-character selection and large Legends Showcase: NOT STARTED; current eight are candidates, not proven best eight.
- Stage 6 — Developer Intelligence animation and playback controls: PARTIAL existing data GIFs; interactive playback not implemented.
- Stage 7 — responsive QA, accessibility, performance, PRD traceability: NOT STARTED.
- Stage 8 — final engineering review and merge readiness: BLOCKED.

## Next-stage sequence (no implementation performed in this review)
1. Confirm source/usage path and acquire exact Broly master + animation references.
2. Inspect all source formats and record provenance; no unverified download is accepted.
3. Build reviewed Broly layers/masks/pivots and a still pop-out composition.
4. Approve the still before animating.
5. Build source-matched aura and body motion; compare contact sheets and loop.
6. Apply proven process to SSB Vegito.
7. Re-rank eight showcase characters using dated source data and approved criteria.
8. Rebuild large responsive showcase with per-character art/motion.
9. Add linked interactive demo for Play/Pause and data animation.
10. Fix existing P1/P2/P3 engineering findings and validator gaps.
11. Create approved PRD/acceptance matrix and run final desktop/mobile/CI/security review.
12. Merge only after user visual approval and all gates pass.

## External reference notes checked 2026-12-17
- DB Legends database help documents five rarity categories: HERO, EXTREME, SPARKING, LEGEND, ULTRA.
- Official Bandai Namco Broly: Fury page describes the character and transformation sequence: https://dble.bn-ent.net/news/en/character/7262/
- Official Bandai Namco wallpaper announcement uses “LR Broly: Fury” in promotional copy: https://dble.bn-ent.net/news/en/other/7324/
- DB Legends database character page: https://dblegends.net/character/730
- Latest Rating Match tier list checked: https://dblegends.net/news/5906 (published 2026-12-16; season-specific tier information).
- Top 20 Festival Duel usage ranking checked: https://www.dblegends.net/news/1628 (published 2026-12-10).
- DBLegends.net terms state Dragon Ball game content, including artwork, 3D models, voice, music and raw game data, belongs to the respective rights holders; the database does not claim ownership: https://jp.dblegends.net/terms
- The exact source package contents and reuse permission for the third-party asset download endpoint remain unverified.
