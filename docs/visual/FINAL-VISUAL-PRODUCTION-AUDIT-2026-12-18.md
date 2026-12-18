# Final Visual Production Audit — 2026-12-18

Repository: `MRaihan-XXL/MRaihan-XXL`
Audited branch baseline: `main@01473d43cedabe8d5855d5fde74cc503d2048289`
Audit branch: `audit/final-visual-production-2026-12-18`
Scope: preserve the existing SSB Developer Universe structure; improve character art, aura, anatomy pop-out, roster motion and data playback without a wholesale redesign.

## 1. User outcome — locked

- Super Saiyan God SS Vegito (ULTRA, DBL61-01U / character 554) remains the primary hero.
- Broly: Fury (LEGEND, DBL95-02L / character 730) remains the first anatomy/pop-out benchmark.
- Use an upper/half-body composition: torso and non-crossing anatomy remain behind the front frame; only source-supported hair/head/hand/fist/forearm/elbow/shoulder regions cross in front.
- Background, rear frame, body anatomy, foreground occluders, aura, lightning, impact and particles are separate layers/tracks.
- After Broly's still and rig are approved, apply character-specific treatment to Vegito and the eight supporting ULTRA/LEGEND characters.
- Preserve the eight-card roster and existing README identity/layout. Improve readability and motion inside that structure.
- Animate real data values. README-compatible GIFs may autoplay; a Play button must control a real frame sequence in the companion player.
- The requested 98% is a human acceptance target under `docs/visual/98-PERCENT-VISUAL-ACCEPTANCE-PROTOCOL.md`, not an automatic similarity score or a promise.

## 2. Repository state verified

- Current main HEAD at audit time: `01473d43cedabe8d5855d5fde74cc503d2048289`.
- That latest commit is documentation/checkpoint-only. The latest full artwork validation observed is run `50214120606`, which passed on `2766524bc4a5d4d603c54c9f6f208a473eaf6997`. Do not describe the later docs-only HEAD as having a separate validation run unless one is observed.
- PR #25 imported the source-locked nine-region Broly annotation template and browser tests. This is an annotator capability, not a real Broly anatomy rig.
- PR #27 checkpointed the successful full validation. The live repository has substantial audit, source-gate, compositor, annotation, visual-QA and player scaffolding.
- The profile already includes animated cover, eight-character roster and animated developer-intelligence dashboard.
- The current player scaffold has controls and runtime validation, but no production `player/scene.json` or approved local frame sequence. The Play button must remain disabled rather than pretend to play.
- Current Broly rig remains a schema shell: no production master, parts, pivots or occlusion groups.
- The Broly 320x400 cutout is pose-proof only. The existing Vegito cutout is 629x1353 and its concept report still describes whole-cutout drift rather than a reviewed anatomy rig.
- The asset provenance manifest has 9/9 entries marked `review_required`; permission evidence is null. This blocks new public character-art/animation releases.
- The current README roster contains eight ULTRA/LEGEND candidates, but its selection rule is curated rather than a verified current top-eight power ranking.

## 3. Findings with cause, impact, primary solution, fallback and validation

### P0 — Production source and publication rights are not cleared
**Evidence:** `data/asset-provenance.json` lists 9 character assets as `review_required` with null permission evidence. The source inventory includes game-derived artwork and a third-party posted cutout.

**Cause:** Public visibility, attribution, an individual DBL page, or a fan-use note does not establish permission to redistribute the exact source or derivatives.

**Impact:** Publishing new extracted game art, animation frames, GIFs, posters or derivatives can exceed the rights available for the assets.

**Primary solution:** For every release asset, record the exact creator/rightsholder, source, license or written permission, permitted processing/modification/display/distribution scope, attribution, evidence reference and review date. If that evidence is unavailable, use original commissioned/user-owned/licensed artwork for public production.

**Implementation:** Update `data/asset-provenance.json` only with genuine evidence; keep the existing fail-closed validator; keep private review material out of the public repository.

**Fallback:** Build the renderer and player with synthetic/original test geometry or a properly licensed asset. Do not present a blocked prototype as a production character scene.

**Validation:** Provenance validator passes with complete evidence for each shipped asset; human rights review recorded; no unresolved asset appears in public release output.

### P0 — Broly has no production master or anatomical rig
**Evidence:** `assets/prototypes/broly/rig.json` has null canvas/source and empty parts/occlusion groups. `STAGE-STATUS.json` records no approved high-resolution master. Existing pose-proof is 320x400.

**Cause:** A flattened small cutout does not contain independent body regions, pivots or the hidden pixels needed behind joints.

**Impact:** Independent hair/head/fist/forearm/elbow motion cannot be produced cleanly. Upscaling only enlarges softness; guessed masks create halos and seams.

**Primary solution:** Obtain an exact-pose high-resolution source with required permissions. Pass the source gate (transparent PNG/WebP, documented minimum short edge 900 px and long edge 1400 px, checksum, rights evidence and human review). Then annotate real anatomy in the local Rig Annotator, define pivots/parenting/z-order and reconstruct only defensible hidden pixels.

**Implementation:** `assets/prototypes/broly/source/`, `layers/`, `rig.json`, local Rig Annotator and registered-layer compositor.

**Fallback:** Keep Broly still and animate independent original aura/particles only. Label it aura-only; do not claim articulated body animation.

**Validation:** Exact source SHA match; reviewed mask overlay; rest-pose reconstruction; no alpha halos/gaps; at least two source-supported anatomy crossings; approved still contact sheet.

### P1 — Existing pop-out is a broad silhouette cue, not true frame-breaking anatomy
**Evidence:** Current concept reports describe a broad silhouette mask and no anatomical segmentation.

**Cause:** A single polygon/whole-cutout overlay cannot represent multiple independent depth crossings.

**Impact:** The character reads like a sticker above a card rather than hair/head/hand emerging from a layered frame.

**Primary solution:** Composite in strict order: background + rear frame; body layers; front frame occluders; only selected registered anatomy layers above the front frame. Add local contact shadows, subtle rim light and controlled perspective.

**Fallback:** One or two clean, static crossings supported by the source, instead of many inaccurate crossings.

**Validation:** Hair and forward fist/hand cross the front frame; torso stays behind it; front/rear order is clear; no doubled outlines, mask leaks or clipped anatomy at desktop/mobile sizes.

### P1 — Aura motion is too generic across characters
**Evidence:** Existing renderers reuse generic procedural ribbons, particles and lightning with palette changes. Supplied user GIF references are 8 frames at 140 ms and 9 frames at 180 ms; they establish a motion direction, not an official DBL timeline.

**Cause:** Color substitution is being used where each character needs independent shape, origin, direction, cadence and impact choreography.

**Impact:** Characters look like recolors of one template; aura may obscure the face/hand and lacks a recognizable signature.

**Primary solution:** Author a per-character FX manifest: aura origin, silhouette, direction, charge/release rhythm, lightning beats, particle density, impact timing, palette and anatomy-safe zones. Keep aura tracks independent of body tracks.

**Fallback:** Restrained original aura motion that is explicitly reference-guided, not represented as an exact official animation.

**Validation:** Character-by-character contact sheets; seamless loop; face/hand readability; no aura clipping; human side-by-side scoring using the existing 98% rubric where a permitted reference is available.

### P1 — Vegito SSB is a concept, not an articulated hero
**Evidence:** Vegito concept report records a 629x1353 source, cyan aura and 2px whole-cutout drift; broad silhouette pop-out; no skeletal rig.

**Cause:** Existing rough bounding boxes are not reviewed alpha masks, pivots, hidden anatomy or an occlusion graph.

**Impact:** Increasing glow cannot make the hero look alive or create convincing individual anatomy crossings.

**Primary solution:** Preserve the SSB Vegito identity and existing composition. After source/provenance review, create approved anatomical masks and rig, then author Vegito-specific cyan/blue energy tracks and limited anatomy movement.

**Fallback:** Keep the body still with high-quality, separate aura/lightning motion until the rig is approved.

**Validation:** Exact form/costume/pose; independent part movement; clean rest pose; true frame crossings; no critical visual defects.

### P1 — Eight-card showcase is cramped and shares one motion recipe
**Evidence:** Current renderer uses a four-column/two-row grid and a shared motion construction. Eight candidates are curated ULTRA/LEGEND units, not an automatically verified strongest-eight list.

**Cause:** Fixed compact cards leave too little room for faces, anatomy and unique energy treatment.

**Impact:** Character details are too small and the eight units look mechanically similar.

**Primary solution:** Keep exactly eight candidates in the existing README structure, but use larger editorial artwork and character-specific crop, depth, aura and motion. For mobile, use a responsive sequence/stack rather than shrinking all eight into unreadable cards. Store each unit's ID, canonical rarity, source date and selection rationale.

**Fallback:** Keep a large static eight-unit overview and add individual motion studies as separate linked media.

**Validation:** All eight names/DBL IDs legible at desktop/mobile; face and signature silhouette visible; each card has a distinct aura profile; no false "strongest" claim without a current ranking source.

### P1 — Player controls have no production scene to control
**Evidence:** `player/index.html`, `player.js`, `player.css` and schema exist, but `player/scene.json` and approved frame files are absent. The contract validator intentionally reports `PLAYER SCENE: NOT INSTALLED`.

**Cause:** The player scaffold was implemented before an approved animation frame sequence was available.

**Impact:** Visitors see a disabled Play control and cannot play a real scene. Enabling it without frames would be fake functionality.

**Primary solution:** After a source-approved scene exists, add a bounded local frame manifest, frame assets, FPS/durations, preload/cache strategy, loop, seek, speed, keyboard support, reduced-motion static preview and error handling. Link the player only after browser playback tests pass.

**Fallback:** Keep autoplaying README GIFs for profile-compatible motion and a static fallback image; do not show a nonfunctional player.

**Validation:** Browser tests prove play/pause, seek, loop, speed, keyboard, missing-frame errors, path traversal rejection and reduced-motion behavior against real local frames.

### P1 — Data animation exists, but must be judged separately from character playback
**Evidence:** README already embeds `intel-dashboard-animated.gif`; workflow validation expects the dashboard and character GIFs to have 12 frames and loop.

**Cause:** The user-facing expectation combines animated dashboard data with a Play button, while README GIFs and an interactive player are two different delivery formats.

**Impact:** A GIF is autoplaying but cannot be manually controlled; a player without a scene remains inert.

**Primary solution:** Keep data values generated from the verified snapshot; retain README autoplay GIFs and static fallbacks. Add an interactive data/character player only where there is a real frame manifest. Never animate fabricated values.

**Fallback:** Use the existing autoplay GIF and static SVG for reduced motion; no fake controls inside README images.

**Validation:** Compare rendered values against the same snapshot; ensure GIF loop/fallback checks pass; interactive controls operate real frames.

### P1 — Source acquisition automation conflicts with the documented source boundary
**Evidence:** `.github/scripts/record_play.py` launches a browser against DBLegends, clicks the page's Play control and records compositor frames. The visual acceptance protocol says not to automate DBLegends scraping/crawling/bulk capture or feed DBLegends content into AI systems.

**Cause:** An older capture helper remained in the repository after the source policy was tightened.

**Impact:** Reusing this script would contradict the repository's current source-handling policy and may create unapproved redistributed game-derived animation.

**Primary solution:** Do not run it against DBLegends. Remove or replace it with an offline-only importer/validator that accepts manually supplied, rights-cleared local frame sequences and emits timing metadata without network navigation.

**Fallback:** Keep it disabled and document manual, local, rights-cleared asset intake until the offline replacement is reviewed.

**Validation:** Static policy test confirms no DBLegends URL, browser navigation, remote request or automated capture remains in the production asset pipeline.

## 4. Execution order — do not skip gates

1. Resolve source rights and acquire an approved high-resolution Broly master. This is the critical dependency; no amount of CSS, Canva or glow can replace it.
2. Complete manual nine-region anatomy segmentation and human review.
3. Approve the static rear-frame/body/front-occluder composite.
4. Add independent body motion and per-character aura/lightning/particle tracks.
5. Apply the proven pipeline to SSB Vegito without changing the established profile identity.
6. Rework the eight-card showcase with individual crops, pop-out regions and aura manifests.
7. Replace the legacy remote capture helper with an offline-only, rights-cleared frame intake path.
8. Install a real player scene only after frames exist; add browser playback tests.
9. Verify data animation against the same real telemetry snapshot and retain static fallbacks.
10. Run desktop/mobile visual QA, provenance validation, CI and human acceptance; integrate into README only after sign-off.

## 5. Current progress and blockers

| Workstream | Status on audited main | Remaining work |
|---|---|---|
| Repository audit | Completed for current tree and recent commits | Keep this checkpoint current |
| Scope lock | Recorded | No unrelated redesign |
| Broly source gate | Implemented; production source blocked | Approved high-res source + permission |
| Broly annotator template | Implemented and merged | Real source annotation |
| Broly anatomical rig | Not started | Masks, pivots, hidden-pixel/rest-pose QA |
| Broly frame compositor | Concept only | Real rear/body/front registered layers |
| Broly body motion | Not started | Independent anatomy tracks |
| Vegito hero | Concept only | Source, rig, custom aura and visual approval |
| Eight-character roster | Existing concept | Per-character redesign and source review |
| Developer Intelligence | Animated dashboard exists | Verify data parity and fallback |
| Player | Safe scaffold exists; scene absent | Approved frames, scene manifest, browser tests |
| Final 98% review | Not achieved | Human weighted review, no critical veto defects |

## 6. Same-day reality

The audit, root-cause list, execution order and checkpoint can be completed now. Production-grade Broly/Vegito animation and a defensible 98/100 human result cannot be honestly completed until the high-resolution rights-cleared artwork, permission evidence, manual anatomy review and human approval are supplied. Do not mark those blocked stages complete just to satisfy a deadline.

## 7. Final acceptance checklist

- [ ] Exact approved artwork and permission evidence for every public character asset.
- [ ] Broly upper-body still approved with genuine anatomy crossing.
- [ ] Torso stays behind foreground frame; selected anatomy crosses in front.
- [ ] No seams, halos, missing/invented anatomy or duplicated limbs.
- [ ] Body motion is independent of aura and FX.
- [ ] Vegito remains the main SSB identity with its own cyan/blue choreography.
- [ ] Eight supporting characters are readable and individually treated.
- [ ] Data animation displays only verified snapshot values.
- [ ] Play/Pause controls operate a real frame sequence.
- [ ] Desktop/mobile, reduced-motion, loop and performance checks pass.
- [ ] Provenance and CI pass; human 98% rubric is documented with no critical veto defects.
- [ ] README is updated only after visual acceptance.

**No-false-completion rule:** A green workflow, successful render, pushed commit or animated GIF is not proof of final visual quality.