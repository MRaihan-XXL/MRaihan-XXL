# Legends Visual Rebuild — Audit, Solution Architecture & Progress Ledger

> Project: `MRaihan-XXL/MRaihan-XXL`  
> Baseline: `main@0bebe9ed2ab71a01d2729cbe038bc36a491a838a` (2026-12-17)  
> Working branch: `feat/legends-visual-rebuild-roadmap`  
> Status: **AUDIT RECORDED — implementation not yet approved by visual QA**  
> Primary objective: rebuild the profile character presentation around the user's supplied Broly references and the Dragon Ball Legends visual target. Do not drift into unrelated profile redesign.

## 1. Non-negotiable visual brief

1. Use Dragon Ball Legends character/card artwork and motion as the reference target. Match character identity, pose, silhouette, aura language, timing, and energy behavior as closely as the available legitimate assets allow.
2. The hero/featured character is a half-body portrait inside a designed frame. Selected anatomy (hair, head, shoulder, forearm, hand, elbow, energy) must cross the frame edge to create a convincing 3D out-of-bounds effect.
3. The character itself must move. Aura-only animation is not sufficient. Preserve a still fallback for reduced-motion and unsupported renderers.
4. Aura must be character-specific, irregular, layered, and tied to the character's actual palette and motion—not generic circles, ribbons, random debris, or arbitrary glow.
5. Legends Showcase must use the same visual grammar: larger, legible cards; living character and aura; selected body parts crossing the frame; no tiny roster cards.
6. Showcase roster: eight best characters selected from verified DBLegends data, ULTRA and/or LEGENDS rarity. Selection must be evidence-based and stored with DBL IDs, rarity, element, source art, and rationale. Do not assume the current four ULTRA + four LEGEND roster is the user's final choice.
7. Data panels should feel alive through meaningful data animation. Do not add a Play button unless the content genuinely requires user-controlled playback. Prefer autoplay with pause/reduced-motion behavior and a clear accessible fallback.
8. Keep the profile identity, content, and developer information intact unless a change directly supports the visual objective.

## 2. Audit findings from the current repository

### P0 — Character motion and reference fidelity are not yet solved

- `README.md` explicitly describes the hero as original still character artwork with animated aura ribbons.
- The Legends Showcase description explicitly says character artwork remains pixel-static and only aura ribbons flow.
- `.github/scripts/make_showcase.py` uses a full source cutout and CSS hover/breath transforms when no rig manifest exists. Its own module docstring says it does not invent anatomical joints from arbitrary crops.
- The hero generator uses six registered image partitions and restrained transforms. Its own source comments say these are not a full reconstructed skeletal rig and no Spine scene/animation atlas is being used.
- Therefore the current effect is predominantly 2.5D/parallax plus procedural energy, not a faithful reconstruction of the game's character animation.

**Impact:** the character looks like a moving cutout, not like the animated Legends card art. More glow, blur, particles, or ribbon thickness cannot fix missing source motion.

**Primary solution:** create a real character-art pipeline per selected character: obtain/verify the correct high-resolution transparent artwork and legitimate animation source/atlas where available; reconstruct the layer/rig hierarchy; define pivots and masks; render character motion and aura as coordinated passes. If a source rig/atlas is unavailable, build a carefully hand-authored 2.5D rig from separated transparent layers and clearly label it as an approximation.

**Implementation:** asset manifest + source/provenance record; per-character layer package; rig manifest; renderer; reference frames; automated structural tests; human visual review at desktop and mobile sizes.

**Fallback:** no fake skeletal movement on a single flattened image. Use a tasteful animated aura and restrained camera/parallax only, and label the character as a still-art fallback until a proper rig exists.

**Acceptance:** head/hair, torso, arms/hands, and lower body move independently where anatomy permits; no visible detached seams, gaps, duplicated limbs, or pivot drift; motion loop is seamless; pose and aura are recognizably aligned with the target reference.

### P0 — The current Broly example is not yet a production-quality benchmark

- Two supplied Broly images are useful style references, but they are not enough to establish the complete animation sequence, layer order, timing, or original source asset.
- The first reference's composition and second reference's cleaner cutout are useful visual cues; neither alone proves 100% source fidelity.

**Impact:** copying only the still composition can produce a visually similar but inaccurate result.

**Primary solution:** use a reference board with matched DBLegends character page, source art, animation frames/clip, aura frames, and card dimensions. Record the exact character ID and version. Compare at the same crop and scale.

**Acceptance:** reference and generated output are reviewed side-by-side; mismatches are listed and fixed by category (silhouette, pose, palette, aura shape, motion timing, frame crossing).

### P1 — Out-of-bounds frame treatment is not yet a true layered pop-out

- The current Showcase builds a normal card clip plus a foreground pop-out clip that exposes the upper portion of the same art.
- The hero uses inside/outside frame clips, but the six body partitions are not a full articulated rig.
- A foreground duplicate of the same flat image can create a cutout overlap, but not convincing depth by itself.

**Impact:** frame crossing may look like a crop/overlay rather than anatomy physically emerging from the card.

**Primary solution:** split render order into rear aura/background, rear body, frame rear edge, in-frame body, foreground anatomy masks (hair/head/hand/forearm), foreground energy, and front frame edge. Use clean alpha masks and depth-aware shadows/rim light. Each pop-out mask must correspond to a real body region, not an arbitrary rectangular crop.

**Acceptance:** front anatomy visibly occludes the frame; frame occludes the correct rear anatomy; contact shadows/rim light reinforce depth; no halo fringe or clipping artifacts at 1x and 2x scale.

### P1 — Showcase scale and information hierarchy need a redesign

- Current generator hard-codes a 4×2 grid, `CELL_W=276`, `CELL_H=318`, with an art region of 256 px.
- That layout can become too small in GitHub's README column and on mobile, especially when labels and effects compete for attention.

**Impact:** character art loses impact and roster metadata becomes hard to read.

**Primary solution:** redesign the showcase as larger portrait cards with responsive export variants: desktop wide grid, mobile stacked/2-column cards, and optionally a featured-card + secondary roster composition. Use fewer simultaneous cards per visible row if necessary. Keep the eight-character selection but don't force eight tiny cards into one canvas.

**Acceptance:** at typical GitHub desktop and mobile widths, character faces and labels remain legible; no card is below the agreed minimum rendered width; all eight cards are present and individually identifiable.

### P1 — Roster choice is hard-coded, not demonstrably the "best eight"

- `make_showcase.py` asserts exactly four ULTRA and four LEGEND support units.
- `data/characters.json` currently encodes a specific eight-character roster, and README repeats it.
- This is a fixed design decision, not proof that these are the best eight from current DBLegends data.

**Impact:** roster can be outdated or not match the user's intent.

**Primary solution:** retrieve the current official/authoritative character catalogue, filter ULTRA and LEGENDS, normalize DBL IDs and release metadata, then rank with a documented selection rubric (rarity, current relevance, character preference, artwork quality, uniqueness of aura/pose). Save the full source snapshot and the chosen-eight manifest. Allow any mix of ULTRA and LEGENDS unless the user explicitly requires 4+4.

**Acceptance:** each chosen character has a verified DBL ID, rarity, element, art source and selection reason; no duplicates; generated cards exactly match the manifest.

### P1 — Animation controls and data motion are not designed as a system

- The README uses GIF assets for cover, showcase, and dashboard. The current brief asks for live character and data motion, but a GIF cannot provide interactive pause/play controls.
- Static dashboard numbers progressively revealed in a GIF can be decorative rather than genuinely tied to live data.

**Impact:** user may see a Play button that doesn't control playback, or animation that is inaccessible and wasteful.

**Primary solution:** distinguish three content classes: (a) decorative character animation (autoplay GIF/APNG/WebP depending on GitHub support), (b) interactive animation (HTML/video not reliably supported inside README; provide a linked preview page if controls are essential), and (c) data visualization (animate only verified values and retain a static SVG/PNG fallback). Use reduced-motion-aware web preview outside README where supported.

**Acceptance:** no dead Play buttons; animations have a still fallback; all data values come from the same verified snapshot; no invented metrics; output size and load time remain within budget.

### P2 — Current automated QA checks structure, not visual quality or fidelity

- `.github/scripts/validate_showcase.py` verifies XML, roster count/IDs, embedded images, motion class presence, animation transforms, and reduced-motion CSS.
- Those checks do not establish that the aura resembles the game, that the character is accurately rigged, that pop-out depth reads correctly, or that the animation is aesthetically good.
- The workflow uploads preview artifacts, but the existence of an artifact is not the same as visual approval.

**Impact:** CI can pass while the result still looks poor.

**Primary solution:** add render-based QA: generate frame contact sheets, silhouette overlays, alpha-edge checks, frame-difference/motion checks, image-size checks, and a manual review checklist. Compare at least key poses against saved references. Keep objective tests separate from subjective art approval.

**Acceptance:** CI structural tests pass AND a human visual review signs off on hero, each roster card, motion loop, mobile crop, and transparency.

### P2 — Workflow regenerates assets and can obscure review state

- `.github/workflows/live-profile.yml` runs on schedule every five minutes, on pushes to main/feature branches, and on PRs.
- It can regenerate assets and push generated files to a branch. This creates a risk that generated output changes while visual review is in progress.

**Impact:** a reviewed preview may not be the exact asset later merged or shown.

**Primary solution:** separate visual-art generation from telemetry refresh. Pin the art source manifest and renderer version; store a build manifest with source SHAs and output hashes. Review a frozen preview commit. Keep live metrics refresh from overwriting character art.

**Acceptance:** preview hash matches the merged artifact; scheduled telemetry cannot silently replace approved art.

## 3. Target architecture

```text
DBLegends catalogue + approved source assets
                  |
          character manifest
                  |
       source/provenance validation
                  |
        transparent layer package
                  |
          rig + pivot manifest
                  |
     character motion / aura timeline
                  |
        layered pop-out compositor
                  |
    hero / showcase / preview exports
                  |
     structural + render + visual QA
                  |
        approved GitHub release commit
```

Suggested repository additions:

- `data/legends_catalogue_snapshot.json` — source snapshot, retrieval date, IDs, rarity, element, source URLs.
- `data/legends_roster.json` — chosen eight and ranking rationale.
- `assets/characters/source/<dbl-id>/` — source art, animation/atlas assets, provenance notes.
- `assets/characters/rigs/<dbl-id>/rig.json` — layer names, pivots, z-order, masks, motion channels.
- `assets/references/<dbl-id>/` — approved reference frames and contact sheets.
- `.github/scripts/build_character_rig.py` — asset/rig validation and rendering.
- `.github/scripts/visual_qa.py` — frame sheets, alpha-edge, motion and output-size checks.
- `docs/visual-review/<build-id>/` — review checklist and accepted/rejected findings.

## 4. Execution phases and exit gates

| Phase | Work | Exit gate | Status |
|---|---|---|---|
| 0. Audit & preserve brief | Inspect generators, assets, roster, workflows; save this document | Scope and causes recorded | **Done** |
| 1. Reference lock | Verify DBLegends target characters, art, animation references, source provenance | Reference board and catalogue snapshot committed | Not started |
| 2. Broly hero prototype | Build one high-quality half-body rig with selective hair/head/hand/forearm pop-out | Visual QA passes at desktop/mobile; loop and fallback pass | Not started |
| 3. Vegito SSB hero | Rebuild using same rig/compositor architecture and character-specific aura/motion | Reference comparison signed off | Not started |
| 4. Showcase roster | Verify and rank eight ULTRA/LEGENDS; rebuild larger cards and per-character rigs | All eight IDs/assets/animations pass | Not started |
| 5. Data motion | Decide GIF vs linked interactive preview; animate only verified data | No dead controls; accessible still fallback | Not started |
| 6. Integration & release | Freeze approved assets; isolate telemetry workflow; update README; CI + visual review | PR merged and main output verified | Not started |

## 5. Current progress ledger

- [x] Inspected repository README and visual descriptions.
- [x] Inspected `make_editorial.py`, `make_showcase.py`, `validate_showcase.py`, and `live-profile.yml`.
- [x] Identified the main architecture gap: character motion assets/rigs are not the same as the aura-only animation path used for current visible outputs.
- [x] Recorded root causes, impacts, primary fixes, fallbacks, and acceptance criteria.
- [ ] Confirm official character catalogue and exact target source assets.
- [ ] Build Broly reference board and rig.
- [ ] Implement true anatomy-layer pop-out compositor.
- [ ] Rebuild Vegito hero.
- [ ] Re-select and rebuild eight-character showcase.
- [ ] Add render-based visual QA and frozen preview workflow.
- [ ] Update README and verify GitHub-rendered desktop/mobile appearance.

## 6. Rules to prevent scope drift

- Do not change unrelated developer-profile sections.
- Do not declare 98% fidelity without side-by-side evidence and a documented review rubric.
- Do not replace source animation with generic CSS motion and call it game-accurate.
- Do not use a Play button that has no real playback behavior.
- Do not publish a visually unapproved generated asset.
- Do not overwrite the main branch during the prototype stage. Work on a feature branch and open a reviewable PR.
- Every discovered problem must include cause, impact, primary solution, implementation location, fallback, and measurable validation.

## 7. Important technical/legal constraint

Use assets and animation data only where access and reuse are permitted. A public character catalogue or an image visible in a browser does not automatically grant redistribution rights. If the original game animation cannot be legitimately obtained or embedded, create a clearly identified approximation from permitted source artwork rather than claiming exact extraction or 98% fidelity.
