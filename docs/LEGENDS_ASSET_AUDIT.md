# Stage 1 — Asset, Animation & Renderer Audit

**Audit date:** 2026-12-18  
**Audited baseline:** `main` @ `0bebe9ed2ab71a01d2729cbe038bc36a491a838a`  
**Working branch:** `feat/legends-profile-final-rebuild`  
**Scope:** inspect repository inventory, character metadata, hero/showcase generators, animation renderer, validators and GitHub Actions. No production art or main-branch code changed.

## Executive result

Stage 1 is **partially complete**. The key issue is now proven directly in the active renderer: the README embeds GIF outputs where the character artwork is explicitly pixel-static. Aura ribbons are animated, but the character body does not use the source game's animation timeline. The hero SVG has a separate layered motion path, but the published README hero is the GIF, not that SVG. The showcase SVG has a whole-cutout fallback motion, but the published README showcase is also a GIF whose character cutouts are static.

This is a pipeline mismatch, not a request that can be solved by increasing glow or adding more particles.

## Repository asset inventory (main)

| Area | Observed assets | Finding |
|---|---|---|
| Hero source art | `assets/characters/cut_554.webp` | Transparent Vegito cutout; source metadata points to DBL61-01U. |
| Hero partitions | six WebP layers in `assets/characters/parts/` | `legs`, `lower_body`, `torso`, `arm_left`, `arm_hands`, `hair_head`; not a complete game skeleton/Spine rig. |
| Hero animation output | `assets/animations/vegito-motion.gif`, `vegito-motion-still.png` | Generated motion proof exists; must be checked against the actual DBL scene/timeline before reuse. |
| Showcase art | eight support cutouts in `assets/characters/cut_*.webp` plus aura plates | Character art and aura textures are bundled separately. |
| Showcase rigs | `assets/characters/rigs/README.md` only | No per-character `rig.json` directories are present; all eight currently use fallback rendering. |
| Original game animation files | no `animatedarts/<id>/base/scene.json`, Spine atlas, skeleton or per-frame source files found in repository tree | Metadata mentions upstream scene paths, but those files are not bundled in this repository. Availability/access/permission must be checked in Stage 1 before promising faithful replay. |
| Published README hero | `assets/cover-animated.gif` | The README uses the GIF, not the hero SVG. |
| Published README showcase | `assets/character-showcase-animated.gif` | The README uses the GIF, not the animated SVG showcase. |

## Proven root causes

### A1 — Hero GIF cannot show the articulated hero SVG

- README embeds `assets/cover-animated.gif`.
- `.github/scripts/render_animated_assets.py::render_hero` explicitly describes its source character as still and states that only aura ribbons animate.
- `.github/scripts/make_editorial.py` separately builds an SVG from six registered Vegito partitions with small transforms. Its own docstring states these are not a full reconstructed skeletal rig and no Spine scene, atlas or extracted animation frames are used.
- Therefore the current hero's GIF and SVG are two different render pipelines with different motion capabilities. A viewer of the README sees the GIF.

**Fix:** choose one authoritative character animation pipeline. Render the hero preview from the actual animation timeline (or a validated pose-aware rig fallback), then derive the README GIF/WebP and web player from the same timeline. Do not keep independent, visually inconsistent hero renderers.

### A2 — Showcase GIF freezes character cutouts

- `render_showcase` calls `add_popout_card`.
- `add_popout_card` loads one upper-body crop, composites that still image into each frame, and animates only `aura_ribbons`.
- README explicitly discloses this: character artwork remains pixel-static; only aura ribbons flow.
- The separate SVG generator supports optional explicit rig manifests, but the repository contains no character rig manifests. Its fallback is one cutout with low-amplitude translate/rotate; this is not character-specific anatomy animation and must not be accepted as equivalent to original DBL motion.

**Fix:** build a common per-character animation adapter. Prefer the game's verified scene/Spine timeline if usable. Otherwise author manually verified overlapping transparent layers and pivots for each character. A missing rig must fail the "animated character" acceptance gate or be visibly labelled as a static fallback.

### A3 — Current showcase validator can approve insufficient motion

- `validate_showcase.py` accepts either `character-hover` or `rigged-character` as a character-motion class.
- The fallback can use the same complete source image for both inside-frame and pop-out layers.
- Two transforms (translate + rotate) on one whole cutout are enough to satisfy the current structural checks.
- The validator checks SVG structure, embedded image count, alpha/provenance-related constraints, motion nodes and energy paths, but not anatomical independence or visual similarity to DBL animation.

**Fix:** add a strict articulated-character mode. For each animated character require a verified manifest with named body parts, parent-child relationships, pivot positions, z-order, hidden-pixel overlap and independent motion channels. QA must reject a single full-body image transform as proof of character animation. Add frame/contact-sheet artifacts for human visual review.

### A4 — Six Vegito partitions are a compositing prototype, not a complete rig

- Six registered regions reconstruct the original 629×1353 cutout.
- The partition layout groups several joints together (arm/hand and hair/head) and does not define a complete shoulder/elbow/wrist hierarchy.
- Existing validation focuses on reconstructing the original image and checking SVG animation markup; it does not prove motion matches the game's pose sequence.

**Fix:** inspect the six layers visually, then subdivide only where the source image supports clean masks. Create overlap/hidden-pixel repair at joints. Keep conservative motion where anatomy cannot be safely separated. For closer fidelity, use the DBL animation scene/timeline as source rather than inventing joint movement.

### A5 — Roster selection is verified by ID, not proven "best eight"

Current stored supporters (four ULTRA + four LEGEND):
- ULTRA: DBL54-05U SSB Gogeta (508), DBL51-03U LSS Broly (495), DBL66-04U UI Sign Goku (586), DBL85-01U Super Saiyan Goku (680).
- LEGEND: DBL95-02L Broly: Fury (730), DBL100-01L SSGSS Vegeta (748), DBL102-02L Majin Vegeta (754), DBL92-01L Super Vegito (717).
- Hero: DBL61-01U SSGSS Vegito (554).

The current dataset labels its LEGEND group as `LEGEND`; any `LR` shorthand is not a confirmed source rarity label. Character metadata includes source URLs and animation descriptions, but not a reproducible competitive ranking or usage tier. Some data entries reference animation scenes upstream without those scene files being present in the repository.

**Fix:** fetch and archive the current source character catalog at implementation time; define a transparent ranking rule (rarity, current roster/version, character relevance and available source animation quality) and record retrieval date, canonical ID, source URL and selection reason. Do not claim these are objectively the game's "best" units without reliable competitive ranking data.

### A6 — Current GIF output is a short loop, not a player

- The renderer uses 12 frames at 140 ms per frame (1.68-second loop).
- A GIF may autoplay in README but cannot provide a genuine user-controlled Play/Pause timeline.
- README says no playback controls are drawn into artwork; no separate web player is linked.

**Fix:** retain an autoplay GIF/WebP preview for GitHub compatibility, and build a separate hosted HTML player with Play/Pause, scrubber, speed control, keyboard support and reduced-motion fallback. Both should consume the same generated frame/timeline source.

### A7 — The card scale and canvas need a deliberate visual redesign

- GIF renderer uses 276×314 cards on a 1200-wide canvas, positioned four columns by two rows.
- Showcase SVG uses 276×318 cell dimensions on a 1200×780 viewBox.
- The README preview therefore gives each character a small share of the total width.

**Fix:** create a large-card layout with two columns by four rows or a responsive web showcase. Preserve all eight characters while giving each portrait substantially more area. Compare desktop and mobile screenshots before release.

## Critical technical decisions

1. **Source animation first:** inspect whether the referenced DBL scene files/atlases can be accessed and lawfully used. A metadata string such as `spine: assets/animatedarts/...` is not itself an animation asset.
2. **No fake fidelity:** do not label procedural aura and a floating cutout as "98% DBL animation".
3. **One timeline:** character, aura, particles, frame occlusion and player controls must derive from one timeline.
4. **One authoritative output:** README preview and web player must be generated from the same character scene.
5. **Rig QA:** no arbitrary rectangular crops through joints; use transparent registered masks and repaired hidden pixels.
6. **Keep profile scope:** preserve developer metrics, projects, telemetry and identity; redesign only the Dragon Ball Legends visual system and its necessary embeds.

## Stage 1 status and next work

**Completed in this audit**
- Recursive repository tree inventory (97 tracked tree entries; no truncation).
- README source/embedding review.
- Hero, showcase and GIF renderer review.
- Existing rig contract and validator review.
- Workflow review, including branch builds and artifact upload.
- Current roster and character metadata review.
- Confirmed the actual README GIF pipeline freezes character art.

**Still required before Stage 1 can be marked complete**
- Inspect the actual binary GIFs frame-by-frame and compare their character bounding boxes to verify static pixels.
- Verify the referenced upstream DBL animation scene/atlas availability for Vegito and each chosen character.
- Record asset source, dimensions, alpha, frame counts, and provenance in a machine-readable manifest.
- Review the supplied Broly examples as visual references and create a measurable art direction sheet.
- Confirm whether source animation assets may be used; if not, choose and document the manual-rig fallback.

**Next gate:** do not start a full eight-character animation rebuild before the Vegito source-animation feasibility test and first hero prototype pass.

## Progress snapshot

- Stage 0 — goal lock and isolated branch: **complete**.
- Stage 1 — asset/renderer audit: **partial; root causes A1–A7 confirmed**.
- Stage 2 — visual reference breakdown: **not started**.
- Stage 3 — Vegito prototype: **not started**.
- Stage 4 — animation/player pipeline: **not started**.
- Stage 5 — eight-character showcase: **not started**.
- Stage 6 — visual QA: **not started**.
- Stage 7 — release to main: **not started**.

No production code, character artwork, README or main branch was changed during this Stage 1 audit.


## Progress update — 2026-12-18 (Stage 1 implementation)

The audit has been converted into repository-backed controls:
- Added `data/asset-provenance.json` with nine character records (Vegito hero + eight supporters), local artwork paths, source references, animation availability notes and conservative `review_required` rights status.
- Added `.github/scripts/validate_asset_provenance.py`. Default mode verifies that every profile character has a matching provenance record and an existing local art path, then reports unresolved permissions. `--strict` is the release gate and fails while any asset lacks documented permission evidence.
- Added `docs/LEGENDS_CHARACTER_READINESS.md` with per-character animation and rights readiness.
- Added a report-only provenance audit step to the feature-branch profile workflow. This does not block exploratory builds, while the strict release gate remains available for final deployment.

**Validation performed:** all four files were committed and fetched back from the feature branch with matching Git blob SHAs. The workflow run for this commit has not yet been returned by GitHub Actions at the time of this update; do not claim CI passed.

**Stage 1 status:** renderer/metadata/rig/validator audit documented; provenance manifest and gate implemented. Still partial because binary GIF frame analysis, rights evidence/asset replacement, source animation availability, and visual reference breakdown remain outstanding. No production art was changed and `main` remains untouched.


## Stage 2 progress update — 2026-12-18

Stage 2 visual direction and Stage 3–4 technical architecture have now been written and committed:
- `docs/LEGENDS_VISUAL_SPEC.md`: half-body hero composition, layered 3D pop-out stack, character/aura motion hierarchy, aura direction, larger responsive showcase, visual QA and Vegito prototype acceptance criteria.
- `docs/LEGENDS_ANIMATION_PLAYER_ARCHITECTURE.md`: scene JSON contract, renderer responsibilities, browser player controls, test gates and the authorized-art blocker.

**Stage 2:** specification drafted and saved; visual reference review against the actual supplied Broly pixels and a rendered moodboard remains outstanding. Therefore Stage 2 is not yet fully complete.
**Stage 3:** not started; waiting on a rights-cleared/user-provided hero art pack before rendering the actual Vegito prototype.
**Stage 4:** architecture specified; implementation not started.
**Stages 5–7:** not started.

No production character art, README embeds or main-branch code has been changed. Do not treat a design document as a finished visual prototype.
