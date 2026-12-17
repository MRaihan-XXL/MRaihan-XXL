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


## External reference feasibility update — 2026-12-18

The current DBLegends.net site reports 722 characters and identifies itself as an unofficial fan-made database, not affiliated with Bandai Namco. Its character pages are useful as a visual and metadata reference, not as an official endorsement or blanket asset license. The DBL61-01U page confirms the canonical identity for hero 554: Super Saiyan God SS Vegito.

A November 2026 community announcement about DBLegends.net revision 4.0 reports that the site rebuilt every character's card art from the game's own animation data, including ULTRA and LEGENDS units, with mouse-over/tilt interaction. This makes DBLegends.net a valuable *visual benchmark* for the desired card-art behavior. It does not establish that the site's animation source files are publicly downloadable or licensed for redistribution.

Additional public repositories advertise extracted/decompiled Dragon Ball Legends assets, including Unity assets and animation-related data. These are leads for feasibility research only. Their presence on GitHub does not establish permission to copy copyrighted game art or redistribute extracted assets. Before any integration, inspect each repository's license and provenance; do not vendor its assets into this profile by default.

### Consequences for the build plan

1. Benchmark the target behavior against DBLegends.net's interactive card art: idle animation, mouse/tilt response, layered character depth and source-faithful motion.
2. Test whether the DBLegends.net page exposes a permitted public embed or documented API. Do not assume its internal assets or runtime may be hotlinked or copied.
3. If there is no documented embed/API or permission, build an original local renderer from user-supplied/authorized assets or manually reconstructed layers. Preserve attribution and avoid presenting the result as an exact game capture.
4. Re-evaluate the eight-character roster against the current catalog snapshot. Existing eight IDs are a curated baseline, not a proven competitive "best eight" ranking.

References reviewed:
- DBLegends.net homepage: https://dblegends.net/ (722 characters; unofficial fan-made database notice; game data version 6.34.0-07).
- DBL61-01U character record: https://www.dblegends.net/character/554.
- Community announcement describing Revision 4.0 animated card art: https://www.reddit.com/r/DragonballLegends/comments/1xojnf0/dragon_ball_legends_database_revision_40_now_live/.
- Public asset-database leads: https://github.com/GodkuHacking/DragonBallLegends and https://github.com/GodkuHacking/DBLA-official. These are research leads only, not pre-approved asset sources.


## Compliance gate — DBLegends.net Terms of Service review (2026-12-18)

A direct review of DBLegends.net's current Terms of Service changes the asset acquisition plan materially. The terms cover the website, underlying database, API, data compilations, card renders, tier lists and asset previews. They prohibit automated access/scraping/crawling/bulk downloading/mirroring; prohibit copying or republishing database content in bulk (including art renders and animations) to build another wiki, database, app, bot or dataset; and prohibit using the site's content/API for AI training, validation or testing. They permit personal use of the site as intended and sharing an individual page, screenshot or gameplay clip with a clear link back. The terms also state that Dragon Ball artwork, models, raw game data and other franchise content remain owned by their respective rights holders, and DBLegends.net's availability does not grant redistribution rights.

**Mandatory project decision:**
- Do not scrape or automate requests to DBLegends.net.
- Do not bulk-download, mirror, hotlink, bundle or republish DBLegends.net's card renders, animation files, database records or proprietary UI assets in this GitHub profile.
- Do not use DBLegends.net content as a training, validation or testing dataset for AI/ML systems.
- A single manually viewed character page or user-provided screenshot may be used as a personal visual reference with a clear link, but not mined into a replacement data/asset library.
- Existing repository files whose provenance notes point to DBLegends.net or extracted `animatedarts` files are **not automatically cleared for redistribution**. Flag them for an explicit rights/provenance review before release. Do not expand their use until the user confirms permission or a rights-cleared alternative is supplied.
- The closest lawful/robust path is: use artwork/animation supplied by the user or separately licensed/commissioned assets; otherwise create original visual treatment inspired by broad design principles (energy color, dynamic composition, layered depth), not copied frames, renders, animation data or proprietary site design. Link to the individual DBLegends page as a reference where appropriate.
- Exact 98% reproduction of copyrighted game animation cannot be promised. The project can target high visual quality and similar broad motion language using authorized/original material.

**Critical risk register addition — A8:** Existing repository asset provenance is incomplete for public redistribution. Root cause: local WebP cutouts and aura plates are committed with a license note that asserts "fan-use" but does not itself grant permission from the rights holders or DBLegends.net. Impact: the final public profile could redistribute assets beyond the permissions actually available. Primary solution: asset-by-asset provenance and rights gate; remove/replace any asset without an adequate permission basis before main release. Fallback: user-provided assets for private prototyping and original/commissioned art for public deployment. Acceptance: every shipped visual has documented source, owner, license/permission basis and allowed distribution scope; unresolved assets are excluded.

Official terms reviewed: https://jp.dblegends.net/terms (English content served by the site). Search-indexed terms page: https://fr.dblegends.net/terms.
