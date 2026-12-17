# Dragon Ball Legends GitHub Profile — Final Rebuild Plan

**Status:** AUDIT COMPLETE / IMPLEMENTATION NOT YET STARTED  
**Baseline:** main @ 0bebe9ed2ab71a01d2729cbe038bc36a491a838a (2026-12-17)  
**Goal lock:** Preserve the existing GitHub profile identity and rebuild its Dragon Ball Legends artwork system to match the user's supplied Broly references and DBLegends character/animation presentation as closely as technically and legally possible. Do not drift into unrelated profile redesign.

## Non-negotiable final experience
1. **Hero / featured character:** use a verified DBLegends character asset and animation source for ULTRA SSB Vegito (DBL61-01U), not a generic static cutout with invented movement. Keep the upper-body portrait inside a premium frame while selected hair/head/hand/forearm/shoulder regions visibly cross the frame edge (out-of-bounds 3D pop-up). Keep depth, overlap, shadow, rim light and aura coherent.
2. **Broly reference direction:** use the supplied two Broly images as visual direction for energetic composition, character scale, irregular flame-like aura and foreground shards. Do not copy their muddy flat background or low-resolution/cropped presentation. Rebuild at large display size with crisp alpha.
3. **Legends Showcase:** eight selected characters (ULTRA/LEGENDS) chosen from verified current DBLegends data, each with individual source art, aura palette/choreography, pose-aware crop and selective pop-out. No repeated generic aura preset presented as original game animation.
4. **Actual motion:** character motion and aura motion both need to be visible. A play button must control real playback if the output format supports interaction. If GitHub README cannot host an interactive player, provide a real animated GIF/WebP autoplay plus a clearly labelled link to a web demo with Play/Pause; never draw a fake play icon into a static image.
5. **Quality:** enlarge the showcase so all eight cards/characters are legible at normal desktop and mobile reading widths. Avoid micro-cards and unreadable labels.
6. **Keep the profile content/data:** do not remove developer metrics, project information, or useful existing sections without a clear reason.

## Audited facts at baseline
- README identifies the hero as ULTRA SSB Vegito DBL61-01U, but describes the featured character art as a still cutout while the aura ribbons animate.
- README describes the 4×2 showcase as eight units (4 ULTRA + 4 LEGEND), says character artwork remains pixel-static, and says only aura ribbons flow. This directly conflicts with the requested character animation.
- `.github/scripts/make_editorial.py` uses six registered image partitions (legs, lower_body, torso, arm_left, arm_hands, hair_head) with small independent transforms. Its own docstring says this is not a full skeletal rig and no Spine scene/animation atlas/extracted animation frames are used.
- `.github/scripts/make_showcase.py` supports optional per-character rig manifests at `assets/characters/rigs/<id>/rig.json`; without a rig it falls back to animating one whole cutout. The current roster QA accepts `character-hover` as sufficient evidence of character motion, so it can pass while the character remains a rigid image.
- The showcase generator currently creates an 1200×780 SVG with four columns and two rows; card cell dimensions are 276×318. This is the likely source of the too-small presentation.
- The workflow runs generation and structural checks, but the checks do not prove visual fidelity to the source game animation or correct anatomical motion. It validates frame count and transparent corners, not that body-part motion resembles DBLegends.
- Current automated showcase roster is 4 ULTRA + 4 LEGEND, with IDs recorded in README. Re-selection must be grounded in current DBLegends character records, not guessed as “best”.
- Existing branches with prior visual experiments were compared to main and were not ahead of main at audit time; do not assume those experiments are deployed or production-ready.

## Problem register and required remedies

| ID | Problem / root cause | Impact | Primary solution | Fallback | Acceptance test |
|---|---|---|---|---|---|
| P01 | Character art is still/static in current published outputs; current movement is largely aura/ribbon motion or subtle whole-image drift. | Does not satisfy living-character requirement. | Obtain a verified animation source/atlas or properly separated animation layers for each selected character; build a real timeline/rig renderer. | Use pose-aware layered 2.5D parallax with independently animated, manually masked parts and label it as a recreation, not original animation. | Character silhouette/limbs/hair move independently; motion is visible at normal display size; no rigid whole-cutout-only motion. |
| P02 | Six broad Vegito partitions are not a full rig and may have gaps/overlap artefacts. | Torso/arm/hair movements can look detached or rubbery. | Re-segment into detailed overlapping alpha layers with pivots, parent-child hierarchy, joint constraints and occlusion masks. | Reduce motion amplitude and use 2.5D depth with only safe regions (hair tips, aura, foreground hand) moving. | No visible holes, seams, detached joints or impossible rotations in frame-by-frame review. |
| P03 | Roster fallback allows whole-image hover and QA treats that as character motion. | False green CI while user sees static character. | Require a real rig manifest or explicit static exception per character; QA must assert multiple articulated parts with independent transforms. | Mark non-rigged units as static and do not claim full character animation. | CI fails when a card has only one whole-character transform. |
| P04 | 4×2 cards (276×318 cells) render too small. | Character pose, aura and text are hard to appreciate. | Recompose showcase into 2×4 vertical cards or featured large cards; use responsive web demo for mobile. | Two 4-character rows at higher canvas dimensions and export high-density GIF. | Character art occupies at least 70% of card height; readable at 1200px and mobile preview. |
| P05 | Aura is procedural generic SVG, not verified DBLegends motion. | Aura feels unlike the game and can worsen likeness despite more glow. | Source per-character aura/animation frames from verified DBLegends assets and reconstruct timing; tune silhouette, color, pulse, lightning and particle flow per unit. | Artist-authored per-character aura inspired by source references, clearly distinguished from exact game animation. | Side-by-side review against reference clip; palette, silhouette, direction and timing checked per character. |
| P06 | Pop-out clip exists but the character is not consistently composed as a half-body portrait with deliberate foreground parts crossing the frame. | Effect reads as a flat crop or random overflow. | Build layered card: rear frame, background aura, full inside-frame upper-body, foreground masked hair/hand/forearm, front frame rails, contact shadow and rim light. | Restrict to one or two safe protruding parts per pose. | At least two deliberate anatomy regions cross frame without clipping errors; frame depth is visually obvious. |
| P07 | Play control is not a real player; SVG/GIF README embedding cannot provide arbitrary interactive controls reliably. | User asks for Play but GitHub markdown may only autoplay media. | Host a small web demo/player (GitHub Pages) with Play/Pause, scrubber, reduced-motion fallback; README links/embed preview. | Animated GIF/WebP autoplay preview with link to full player. | Play/Pause starts/stops actual timeline; controls keyboard accessible. |
| P08 | Roster selection is hard-coded; “best 8” is not backed by a reproducible current ranking. | Could select outdated/weak units. | Fetch current DBLegends data and define transparent ranking criteria (rarity, current game version/availability, role/featured preference); record retrieval date and DBL IDs. | User-curated eight if competitive ranking data is unavailable. | All IDs/names/rarities match source; ranking criteria and data timestamp stored. |
| P09 | Current CI checks XML/assets/frame counts but not visual quality or similarity. | Broken/ugly output can pass. | Add generated contact sheets, frame-difference checks, alpha-edge checks, crop bounds, visual snapshots and manual approval gate. | Manual preview artifact required for each visual PR. | CI structural pass + preview artifact reviewed before merge. |
| P10 | Source artwork provenance/usage rights are not captured in repo. | Risk of takedown or inability to reproduce assets. | Store source URL, character ID, retrieval timestamp, transformation steps and license/permission note per asset. | Use user-provided assets or original commissioned artwork where source rights are unclear. | Every bundled asset has provenance metadata; no unexplained third-party downloads. |

## Implementation sequence / gates
- **Stage 0 — Goal lock & baseline:** this document; preserve main branch, create isolated feature branch.
- **Stage 1 — Source-of-truth asset audit:** inventory every current hero/roster image, dimensions, alpha, provenance, DBL ID, available animation files, rig manifests and generated outputs. Verify source endpoints and whether actual animation frames/data can be retrieved and used.
- **Stage 2 — Reference breakdown:** analyse supplied Broly examples and official DBLegends source presentation: pose, crop, aura silhouette, timing, color, frame, overlap and export dimensions. Build a visual spec before code changes.
- **Stage 3 — Hero prototype:** rebuild Vegito as upper-body frame with layered 3D pop-out and character-specific aura; deliver static key visual and animated proof.
- **Stage 4 — Motion pipeline:** implement actual animation data/frame playback, timeline, deterministic rendering and optional interactive player. Do not fake play controls.
- **Stage 5 — Showcase roster:** verify/select eight units and build individual rigs/aura choreography; enlarge and recompose layout.
- **Stage 6 — QA:** render full GIF/WebP and web player, run structural/alpha/frame/per-character motion checks, create visual contact sheets, compare with references and correct failures.
- **Stage 7 — Preview & release:** publish preview artifact, review on desktop/mobile, update README only after approval; merge to main only after all gates pass.

## Current progress snapshot
- Stage 0: in progress; baseline audited and this plan is being saved on a dedicated feature branch.
- Stage 1: partial audit complete (README, hero/showcase generators, workflow, validator inspected). Full asset/provenance/rig inventory remains.
- Stages 2–7: not complete.
- No production code, generated art, or main-branch content has been changed as part of this audit.
- Do not mark any stage complete without a verifiable GitHub commit, workflow result, and preview artifact where applicable.

## Definition of done
The work is complete only when the featured Vegito and all eight chosen showcase characters use verified, pose-appropriate art; character and aura motion are visibly animated; upper-body framing and deliberate foreground out-of-bounds anatomy read as 3D; the showcase is large and legible; the Play control is functional in a supported player; automated QA plus visual review pass; provenance is documented; and the final README renders correctly on desktop and mobile.


## Stage 1 audit update — 2026-12-18

Stage 1 is partial. The README's published GIFs freeze the character artwork: `render_hero` explicitly keeps the Vegito cutout pixel-static while only aura ribbons animate, and `render_showcase` composites a still portrait while animating aura ribbons. The SVG pipelines are separate; showcase rigs are optional but no per-character rig manifests exist. Six Vegito partitions are a compositing prototype, not a full DBL skeletal rig. The current validator can pass whole-cutout bob/tilt and therefore does not prove articulated character animation. See [Stage 1 Asset Audit](LEGENDS_ASSET_AUDIT.md) for the full inventory, root causes A1–A7, remedies and remaining checks.

**Updated progress:** Stage 0 complete; Stage 1 partial; Stages 2–7 not started. No production code or main-branch content changed.

## Stage 1 compliance update — 2026-12-18

A direct review of DBLegends.net Terms of Service introduced a mandatory A8 rights/provenance gate. Its terms prohibit automated scraping/bulk downloads and republishing database content, renders or animations to build another app/dataset; they also state that game art and raw game data remain the rights holders' property. Existing repository assets with DBLegends/extracted-game provenance are not automatically cleared for public redistribution. Before production work proceeds, each asset must have a documented permission basis or be replaced with user-provided/commissioned/original rights-cleared artwork. Do not scrape, mirror, hotlink or bulk-copy DBLegends.net assets. A single manually viewed page or user-provided screenshot may guide personal visual discussion with attribution, but not become a copied asset/data library.

**Updated progress:** Stage 0 complete. Stage 1 audit of renderer/metadata/rig/validator is substantially documented but the stage remains partial pending binary-frame inspection, source permission/provenance review and user asset/rights decision. Stage 2–7 not started. No production code or main branch changed. See A8 in `LEGENDS_ASSET_AUDIT.md`.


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
