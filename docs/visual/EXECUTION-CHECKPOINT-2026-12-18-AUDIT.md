# Project SANG PANGERAN — Live Audit & Execution Plan
Date: 2026-12-18
Repository: `MRaihan-XXL/MRaihan-XXL`
Audited baseline: `main@cc3e0e1abe5efd049206906741efd4a5788a7025`
Audit branch: `audit/profile-visual-root-cause-2026-12-18`

## 0. Scope lock

This checkpoint preserves the user's requested outcome:
- SSB Vegito (DBL61-01U / character 554) remains the primary profile identity.
- Broly: Fury (DBL95-02L / character 730) is the first visual benchmark, guided by the supplied green/purple forward-fist GIF references.
- The character is framed as an upper/half-body portrait. The torso remains behind/inside the frame; selected real anatomy (hair, head, fist/hand, forearm, elbow, shoulder) crosses the foreground frame.
- Aura, lightning, particles, impact, character parts and frame interaction are separate authored layers.
- Vegito, then each of eight supporting characters, must receive character-specific treatment.
- The eight-character Legends Showcase must be larger and readable; its roster is selected from current ULTRA/LEGEND source data with a transparent selection rule.
- Data visuals should animate real values. README images may autoplay/loop; real playback controls belong in a functioning companion player.
- Do not claim 98%/100% fidelity until a direct source comparison and human approval support it. Do not substitute generated approximations for exact DB Legends identity.

## 1. Repository state reconciliation

The live repository was inspected on 2026-12-18:
- Default branch: `main`.
- Audited main head: `cc3e0e1abe5efd049206906741efd4a5788a7025`.
- Repository is public; connected account has admin and push permission.
- PR #13, #14 and #15 are all merged. Earlier checkpoints that say PR #13 is open/draft are stale and must not be used as current status.
- PR #15 merged the provenance manifest, provenance validator, visual spec/checkpoints and a standalone player scaffold. It explicitly did not include a playable character scene or final rig.
- The README already embeds an animated Vegito cover, an eight-character animated roster, and a collapsed Broly showcase. This is not the final visual target.
- Current README images include `assets/cover-animated.gif` (~1.73 MB), `assets/character-showcase-animated.gif` (~5.46 MB), and `assets/intel-dashboard-animated.gif` (~0.47 MB).
- `player/index.html`, `player/player.js`, and `player/player.css` exist, but `player/scene.json` and a hosted Pages deployment do not. Repository metadata reports GitHub Pages disabled.
- The current source artwork provenance manifest marks all nine character art assets `review_required`; no asset-specific permission evidence is recorded.

## 2. Findings — each with cause, impact, fix, fallback and validation

### P0 — Rights/provenance release gate is unresolved
**Evidence:** `data/asset-provenance.json` marks the nine hero/support assets `review_required` with null permission evidence. `data/characters.json` includes artwork attributed to Dragon Ball Legends/Bandai Namco and a separate X-post-derived DBL85-01U cutout.
**Cause:** A source URL, public availability, attribution or fan-use note is not asset-specific permission to redistribute the source or derivative.
**Impact:** New public GIFs, frames, posters or mirrored extracted game art may reproduce assets without documented permission.
**Primary fix:** For each asset, record the actual rightsholder/creator, exact asset, permission/license, allowed derivative/distribution scope, evidence URL/document and date; otherwise replace it with artwork the user owns or has commissioned/licensed. Do not redistribute extracted game animation data without authorization.
**Files/architecture:** `data/asset-provenance.json`, `.github/scripts/validate_asset_provenance.py`, per-character source manifests.
**Fallback:** Build and test the renderer/player using original geometric test art or assets explicitly supplied with usage rights; keep the existing fan reference only as a private visual guide.
**Validation:** Strict provenance validator passes; each manifest entry has non-empty permission evidence and allowed-use scope. No unresolved asset is bundled in release outputs.

### P0 — Broly is a single low-resolution cutout, not a rig
**Evidence:** `assets/characters/cut_730.webp` is 320x400. `assets/prototypes/broly/rig.json` has no reviewed anatomy parts/pivots. `STAGE-STATUS.json` says masks/pivots/body animation are not created.
**Cause:** One flattened RGBA image does not contain independent hair, hand, arm, torso and hidden anatomy layers.
**Impact:** The character cannot perform believable joint movement; whole-image movement reads as a sticker and creates seams if masks are guessed.
**Primary fix:** Obtain an exact-pose, high-resolution, permitted master; manually segment only supported anatomy; define pivots, parent graph, z-order, occlusion and defensible hidden-pixel reconstruction. Approve a still before motion.
**Files/architecture:** `assets/prototypes/broly/source/`, `layers/`, `rig.json`; dedicated segmentation/rig validator and deterministic renderer.
**Fallback:** Keep the character still and animate only separately authored aura/FX. Label it aura-only/reference-guided; do not imply body animation.
**Validation:** Source short edge >=900 px and long edge >=1400 px (existing production gate); mask overlays, pivot review, rest-pose reconstruction, two or more real anatomy crossings, no seams/halos, reviewed contact sheet.

### P1 — Broly pop-out is a silhouette overlay, not anatomical out-of-bounds compositing
**Evidence:** `.github/scripts/render_broly_web_showcase.py` uses a broad polygon mask. `render_broly_popout_concept.py` enlarges the 320x400 source to 650x812 for its concept. Reports explicitly say the character has no body rig and the pop mask is not anatomical.
**Cause:** One broad polygon and a foreground redraw cannot represent individual body parts crossing a frame at different depths.
**Impact:** The frame-crossing effect can look like a sticker/cutout rather than hair/fist/forearm emerging through the frame; upscaling exposes softness.
**Primary fix:** Composite three planes: rear frame/background, registered body layers, foreground frame occluders plus selected anatomy layers above them. Add localized contact shadows, restrained rim light and controlled perspective/depth.
**Files/architecture:** Broly rig/compositor; per-part alpha masks and occlusion graph; no hard-coded global polygon.
**Fallback:** Use one or two clean crossings that the source genuinely supports, with a static body.
**Validation:** Hair and forward hand/fist visibly cross the front frame; rear/body/front order is unambiguous; edge inspection at desktop/mobile; no invented anatomy.

### P1 — Aura choreography is procedural and too generic
**Evidence:** Broly and roster renderers draw ellipses, orbit-like ribbons, lightning polylines and particles. Roster renderer reuses a common motion construction with palette changes. Supplied GIFs are 9 frames at 180 ms and 8 frames at 140 ms; they are motion-style references, not verified official game timelines.
**Cause:** Effects are generated from generic geometry rather than measured per-unit reference choreography.
**Impact:** Color may match but silhouette, direction, timing, cadence, intensity and impact beats do not match each character's signature energy.
**Primary fix:** Build a reference board per unit; annotate aura origin/silhouette, flame tongues, direction, lightning beats, charge/release/impact timing, occlusion and face/hand safe zones. Author separate FX tracks per character.
**Files/architecture:** Per-character motion spec and effect layers consumed by deterministic renderer.
**Fallback:** A restrained original effect labeled reference-guided.
**Validation:** Side-by-side same-crop reference comparisons, frame contact sheet, no face/hand obstruction, loop continuity and human 0–5 review per criterion.

### P1 — SSB Vegito hero uses rough partitions and whole-image drift
**Evidence:** `cut_554.webp` is 629x1353. Existing six-part `parts_layout.json` is rough bounding-box partitioning; hero concept uses cyan aura/lightning/particles and a small whole-cutout drift, not a reviewed skeletal rig.
**Cause:** Broad image regions are not anatomical masks with pivots, hidden pixels, parent-child relationships or depth ordering.
**Impact:** Hair/head/hand/forearm motion and true frame crossings cannot be reliably animated; brighter aura alone cannot fix the composition.
**Primary fix:** After Broly's source/rig/compositor passes, re-segment the authorized Vegito master into validated anatomy layers, then author Vegito-specific cyan/blue energy timing and movement.
**Files/architecture:** `assets/prototypes/ssb-hero/`, Vegito rig manifest, common compositor with per-character motion spec.
**Fallback:** Static Vegito cutout plus aura-only motion; state the limitation.
**Validation:** Approved still, per-part motion visible independently of FX, no seams, correct pose/costume/face, measured frame crossings and desktop/mobile review.

### P1 — Eight-character roster is too small and too uniform
**Evidence:** `.github/scripts/render_roster_showcase.py` renders a 1280x850 canvas with four columns/two rows and 282x302 cards. It uses the upper 56% of each portrait as a generic pop-out mask and a shared aura algorithm.
**Cause:** Eight cards are forced into one compact board; fixed card geometry and one-size pop mask prioritize count over character readability.
**Impact:** Faces/details are small; no room for individual anatomy crossing, aura choreography or distinctive movement.
**Primary fix:** Keep eight selected units overall but use larger editorial cards, responsive one/two-column layouts or a 2x4 desktop composition with linked/expanded per-character motion studies. Tune crop, mask, frame crossing and aura per character.
**Files/architecture:** `.github/scripts/render_roster_showcase.py`, `data/characters.json`, per-character scene manifests, README section.
**Fallback:** Large static roster overview plus separate per-character animated previews.
**Validation:** Desktop/mobile screenshots; face/name/DBL ID legibility; no clipped anatomy; card artwork occupies a substantially larger portion of each viewport; per-card visual QA.

### P1 — Existing eight are not the eight strongest by current usage tier
**Evidence:** `data/roster-ranking-snapshot-2026-12-18.json` says the existing roster has two Tier A, one Tier B, four Tier C and one Featured (Featured is explicitly not usage-ranked). The source's 2026-12-16 Rating Match list defines tiers using usage rates and says Featured is not usage-based.
**Cause:** `render_roster_showcase.py` hard-codes IDs [508,495,586,680,730,748,754,717]; the old selection was a curated 4 ULTRA + 4 LEGEND split, not a reproducible top-eight ranking.
**Impact:** README's eight are valid rarity records but cannot honestly be called the best eight by current official usage tier.
**Primary fix:** For a usage-tier-based roster, use all seven Tier A candidates from the saved snapshot (DBL94-01L Bardock; DBL64-01U Super Janemba; DBL57-01U Super Saiyan Rosé Goku Black; DBL55-03U Hit; DBL54-05U SSGSS Gogeta; DBL51-03U Legendary Super Saiyan Broly; DBL45-01U SSGSS Kaioken Goku) plus one Tier B pick chosen by an explicit secondary rule. Existing DBL85-01U Super Saiyan Goku is a practical Tier B candidate with a source-art record already in the repository, but final selection still requires user approval and rights clearance.
**Files/architecture:** `data/roster-ranking-snapshot-2026-12-18.json`, new dated roster manifest, `data/characters.json`, roster renderer and README table.
**Fallback:** If user prefers the current familiar cast, call them editorial picks, not top-eight strongest.
**Validation:** Every selected ID has a live source page, canonical rarity ULTRA/LEGEND, tier/source date and rationale. No Tier Featured is treated as a usage tier. Recheck the live season before release.

### P1 — Player scaffold is not a playable experience
**Evidence:** `player/index.html` loads `./scene.json`, but no `player/scene.json` or frame sequence exists. `validate_player_contract.py` explicitly prints "PLAYER SCENE: NOT INSTALLED". README does not link a player. Repository metadata says GitHub Pages is disabled.
**Cause:** The scaffold was merged without an approved frame manifest, actual frame assets or deployed web host.
**Impact:** Play/Pause, seek and speed controls are inert/disabled; a visitor cannot reach the player from README.
**Primary fix:** Define a versioned scene manifest with poster, canvas, FPS, frame list and provenance; generate an authorized real frame sequence; add a static poster fallback; deploy the player on GitHub Pages or another supported host and link it from README only after smoke tests.
**Files/architecture:** `player/scene.json`, `player/frames/`, `player/index.html`, `player/player.js`, `player/player.css`, deployment workflow and README link.
**Fallback:** README GIF autoplay/loop with static poster; do not show a fake Play control.
**Validation:** Deployed URL loads scene; Play/Pause, seek, speed, loop, keyboard, reduced-motion, load failures and poster fallback pass browser tests.

### P2 — Player path and runtime validation are weaker than the documented contract
**Evidence:** `scene.schema.json` is not loaded by runtime; `player.js` accepts a JSON array and same-origin URLs but does not enforce the full schema. The schema/contract currently permits `../generated/...` paths. All frames are preloaded with Promise.all.
**Cause:** The schema validator is only a source-level contract test; runtime path policy and resource budgets are not aligned.
**Impact:** Malformed manifests can pass partial runtime checks; paths can traverse outside the intended player asset directory while remaining same-origin; preloading many large frames can consume substantial memory.
**Primary fix:** Validate manifest at runtime; resolve normalized paths against an explicit allowlist; reject traversal and unsupported protocols; cap frame count and aggregate bytes; preload in bounded batches; expose useful errors and fallback poster.
**Files/architecture:** `player/player.js`, `player/scene.schema.json`, `validate_player_contract.py`, browser tests.
**Fallback:** Restrict to a small fixed manifest with known local frames until the generalized player is validated.
**Validation:** Tests for malformed JSON, path traversal, remote/data URLs, missing frames, oversized sequence, failed preload, and reduced-motion; bounded memory/network test.

### P2 — Documentation and current state drift
**Evidence:** Several checkpoint documents describe PR #13 as open/draft and older main hashes, while GitHub shows PR #13/#14/#15 merged and current main is `cc3e0e1`. `PROFILE-ASSET-VALIDATION.md` says four ULTRA plus four LEGEND although the current validator permits any eight unique ULTRA/LEGEND records.
**Cause:** Multiple branches/checkpoints were merged at different times without one current status ledger.
**Impact:** Subsequent work can target a stale branch, duplicate work or claim incorrect progress.
**Primary fix:** Treat this file as the live audit checkpoint; append progress with exact branch/commit/PR/workflow evidence after each implementation stage. Reconcile old checkpoints rather than deleting history.
**Files/architecture:** `docs/visual/EXECUTION-CHECKPOINT-2026-12-18-AUDIT.md`, `docs/visual/PROFILE-ASSET-VALIDATION.md`, `docs/LEGENDS_PROGRESS_LOG.md`.
**Fallback:** Keep historic checkpoints immutable but label them superseded.
**Validation:** One current status table matches live GitHub main, PRs, workflows and branch refs.

### P2 — Animation payload and display budget need a performance pass
**Evidence:** Current README GIFs total about 7.66 MB for hero, roster and developer dashboard; roster alone is about 5.46 MB.
**Cause:** GIF is a convenient README format but expensive for many colors/frames and cannot provide native playback controls.
**Impact:** Slower profile load, bandwidth and decode overhead, particularly on mobile.
**Primary fix:** Benchmark animated WebP/MP4 companion delivery where supported; retain README-compatible GIF only when required; optimize palette, dimensions, frame cadence and repeated backgrounds; lazy-load expanded studies where possible.
**Files/architecture:** image build pipeline, README, companion player.
**Fallback:** Keep current GIFs until a cross-platform GitHub README test proves a smaller compatible output.
**Validation:** Record byte size, dimensions, frame count, visual quality and load behavior on mobile/desktop. Never trade away face/anatomy fidelity solely to shrink files.

## 3. Current stage ledger

| Stage | Status on audited main | Next exit condition |
|---|---|---|
| Audit/scope | Prior audits and specs merged; this is the reconciled current audit | Keep scope locked |
| Broly source/provenance | BLOCKED; 320x400 pose proof, rights review required | Authorized high-resolution exact-pose master |
| Broly anatomy/rig | NOT STARTED; schema shell only | Reviewed masks, pivots, z-order and rest pose |
| Broly 2.5D pop-out | CONCEPT ONLY; broad mask overlay | True rear/body/front anatomical occlusion |
| Broly body animation | NOT STARTED; aura/FX only in concepts | Independent part movement with reference review |
| Vegito hero | CONCEPT ONLY; rough partitions/static cutout plus FX | Validated anatomy rig and individual aura choreography |
| Eight-character roster | CONCEPT ONLY; old candidate set and small uniform cards | Tier-based approved selection, rights-cleared assets, large individual treatments |
| Developer data motion | AUTOPLAY GIF exists | Confirm real values, optimize, provide working player if requested |
| Player | SCAFFOLD ONLY; no scene, no deployment | Real scene, poster fallback, browser tests, hosted URL |
| Release QA | Structural CI exists; no final visual acceptance | Rights, visual, responsive, performance and user approval |

## 4. Implementation sequence (do not skip gates)

1. Reconcile all source/provenance and rights evidence; do not publish new third-party character assets while unresolved.
2. Obtain a permitted high-resolution exact-pose Broly master. If unavailable, continue with an aura-only concept and do not claim anatomy/body motion.
3. Build manually reviewed Broly anatomy layers, pivots and depth order.
4. Approve a still frame with hair and forward fist crossing the frame.
5. Author independent body movement and per-unit aura/lightning choreography; compare against lawful reference frames.
6. Port the proven compositor/rig discipline to SSB Vegito.
7. Lock the eight-character roster from the dated tier snapshot plus explicit Tier B secondary rule; acquire rights-cleared assets for new candidates.
8. Rebuild large Showcase cards with per-character motion and pop-out treatment.
9. Complete data playback/player, static fallback and deployment.
10. Run desktop/mobile browser QA, performance budget, accessibility and strict provenance gates.
11. Update README only after rendered proof is accepted. Merge to main only after all release gates pass.

## 5. User-supplied motion references

- `broly_aura_motion_reference(1).gif`: 420x415, 9 frames, 180 ms/frame, infinite loop.
- `Broly’s Swirling Energy Aura Animation(1).gif`: 443x443, 8 frames, 140 ms/frame, infinite loop.
These define the desired organic energy/particle direction and forward-fist visual inspiration. They do not establish official game animation timing or rights to redistribute Dragon Ball Legends artwork.

## 6. Completion rule

A green CI run, successful commit, generated GIF or attractive still is not final acceptance. Every issue must be closed with objective evidence and user-facing visual review. The requested 98%/100% resemblance remains a target, never a fabricated status claim.
