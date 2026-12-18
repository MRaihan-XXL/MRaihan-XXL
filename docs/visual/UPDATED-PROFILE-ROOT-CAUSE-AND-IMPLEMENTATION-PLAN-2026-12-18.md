# Updated Profile Root-Cause Audit and Implementation Plan
Date: 2026-12-18
Repository: MRaihan-XXL/MRaihan-XXL
Audited branch: `main`
Main head at audit start: `1d3bae0c54fd8cf8f6c0cfafff276b7880cfd182`
Audit branch: `audit/profile-root-cause-2026-12-18`

## 0. Locked product direction

This audit does not authorize a wholesale redesign. Preserve the current SSB Developer Universe identity, navy/electric-blue palette, typography, README information architecture, GitShine cards, telemetry and existing section order.

The intended result remains:
- SSB Vegito DBL61-01U is the main hero.
- Broly: Fury DBL95-02L is the first 2.5D anatomy/pop-out benchmark.
- Half-body portrait inside the frame; only selected real anatomy (hair/head/hand/fist/forearm/elbow/shoulder) crosses the foreground frame.
- Separate rear frame, body layers, foreground occluders, aura, lightning, impact and particles.
- Eight ULTRA/LEGEND supporting units retain their roster slots and gain per-character motion and depth.
- Developer Intelligence uses real GitHub data and has an actual interactive Play/Pause experience outside the README image.
- The target is a documented human acceptance score of at least 98/100 under the existing protocol, not an invented automated similarity claim.

The user has explicitly stated they do not own a separate high-resolution Broly master. Do not keep asking them to find or prepare one. Continue all source-independent engineering and use the repository's existing cutout only for its documented low-resolution pose-proof role.

## 1. Current repository state verified

- Main head at audit start: `1d3bae0c54fd8cf8f6c0cfafff276b7880cfd182`.
- PR #29 (audit documentation) and PR #30 (offline approved-scene intake) are merged.
- Latest observed `Validate profile artwork` workflow run: `50216477285`, completed successfully.
- Latest observed `Live profile cards` workflow run: `50216477183`, completed successfully.
- The main branch is actively advanced by the five-minute live telemetry workflow; always fetch the current main SHA before creating/rebasing a branch.
- Existing tools include the 2.5D compositor, browser-based rig annotator, visual QA tool, offline frame importer and standalone player.

A green CI run confirms compilation, structural checks, generator execution and synthetic tests. It does not prove the character animation is complete, source rights are cleared, or the visual target is met.

## 2. Visual findings from repository artifacts

### 2.1 Broly: Fury — concept only

Evidence:
- `assets/characters/cut_730.webp` is 320 × 400 px.
- `broly-popout-concept-report.json` explicitly says body motion is none; only 2 px whole-cutout drift, aura pulse, perimeter lightning, particles and a broad silhouette overlay.
- `broly-web-showcase-report.json` says 1 px whole-cutout drift and that the pop-out mask is an upper-silhouette display cue, not anatomical segmentation.
- `assets/prototypes/broly/rig.json` has null canvas/source, empty parts and empty occlusion groups.
- `STAGE-STATUS.json` says no masks, pivots, rest-pose reconstruction, rear frame, foreground occluders or body/aura/lightning rig are created.

Root cause:
- The available cutout is small and flattened; the exact-pose, high-resolution, permission-cleared master is not available in the repository.
- The existing concept uses a broad alpha silhouette, not separately reviewed anatomical masks.

Impact:
- Enlarging the cutout creates blur; whole-image drift is not character animation; the silhouette-only crossing cannot provide convincing hand/hair/forearm depth or joint motion.

Primary solution:
- Keep the current image as a small pose proof only.
- Build a source-independent scene contract and rig pipeline now.
- When a permitted exact-pose master exists, annotate the nine required regions, measure pivots, define z-order/occlusion, reconstruct hidden joint pixels only where necessary, and pass rest-pose reconstruction before animation.

Implementation:
- `assets/prototypes/broly/rig.json`
- `assets/prototypes/broly/segmentation-annotations.template.json`
- `.github/scripts/character_scene_pipeline.py`
- `tools/rig-annotator/`
- `tools/visual-qa/`
- `docs/visual/BROLY-PROTOTYPE-QUALITY-GATE.md`

Fallback:
- Keep a clearly labeled reference-guided concept at native source scale. Do not upscale and call it a master; do not invent anatomy; do not claim official animation.

Validation:
- Nine individually reviewed regions; measured pivots; registered canvas; source rest-pose reconstruction within the existing error gate; no mask halos/joint gaps; at least two genuine front-frame crossings; independent body and aura tracks; contact sheet and loop review; no critical veto defects.

### 2.2 SSB Vegito — strongest foundation, still not final

Evidence:
- `assets/characters/cut_554.webp` is 629 × 1353 px.
- Six registered image parts exist in `assets/characters/parts/` and the validator reconstructs the source.
- `make_editorial.py` builds a six-part SVG with small per-part translation/rotation, aura, lightning and a foreground pop-out mask.
- The six regions are a rough partition, not a full skeletal/mesh rig with validated anatomical joints.
- `ssb-vegito-hero-report.json` records 24 frames at 100 ms, cyan aura, lightning, particles and a broad upper-silhouette overlay; it does not claim a production skeletal rig.
- The poster concept is a full-body composition; the README cover is a cropped upper-body composition.

Root cause:
- Existing registered regions and small transforms are being treated as if they were a fully authored animation rig.
- More importantly, the README does not display the six-part SVG renderer as its animated hero.

Impact:
- The code contains a more articulated SVG route than the visible profile GIF, so the public result looks less advanced than the repository's engineering foundation.
- Small generic transforms do not provide the intended character-specific motion.

Primary solution:
- Make one canonical Vegito scene definition feed the SVG preview, GIF, contact sheet and player frame sequence.
- Revalidate six current regions, add missing hand/forearm/head/torso separation only where source pixels support it, record pivots and occlusion, then author restrained breathing, shoulder/forearm/head motion and custom cyan electric energy.

Implementation:
- `.github/scripts/make_editorial.py`
- `.github/scripts/render_animated_assets.py`
- `.github/scripts/validate_hero_rig.py`
- `assets/characters/parts/parts_layout.json`
- New canonical scene/renderer contract to be added after the audit.

Fallback:
- Preserve the current cutout and aura animation as a clearly labeled static-character concept until anatomy QA passes.

Validation:
- Rest-pose reconstruction; measured pivots; no joint gaps; real hand/hair/shoulder crossings; body motion visible independently from aura; loop continuity; desktop/mobile review.

### 2.3 Eight-character Legends Showcase — good roster structure, shallow motion

Evidence:
- The README actually embeds `assets/prototypes/roster/preview/roster-showcase.gif`, generated by `.github/scripts/render_roster_showcase.py`.
- That renderer uses 20 frames at 100 ms, eight hardcoded IDs, static character cutouts, generic elliptical aura ribbons and a broad upper-56%-of-silhouette restore above the foreground frame. It does not animate individual anatomy.
- `.github/scripts/make_showcase.py` separately generates `generated/character-showcase.svg` with whole-portrait hover/breath and FX CSS. It is not the README's current roster asset and does not create per-part anatomical rigs.
- `.github/scripts/render_animated_assets.py` separately generates `assets/character-showcase-animated.gif` (12 frames at 140 ms, aura motion around still portraits); this is also not the README's current roster asset.
- The roster report labels the roster as editorial candidates, not a live PvP tier ranking.
- Most cutouts are 320 × 400 px; DBL85-01U is 505 × 1053 px.

Root cause:
- Three showcase outputs (`render_roster_showcase.py`, `make_showcase.py`, and `render_animated_assets.py`) maintain overlapping but different crop, aura, pop-out and timing logic; README selects the prototype GIF rather than the more advanced SVG output.
- The public roster GIF animates effects, not independent character anatomy.
- A single cutout cannot create true part-by-part depth.

Impact:
- Cards look compact; some character silhouettes are too small; movement feels like a poster with moving aura rather than eight living character cards.
- Changes can land in one renderer and not appear in the README output.

Primary solution:
- Consolidate the render paths around one canonical scene/configuration schema.
- Preserve eight roster slots, but give every character a crop, focal point, body-layer map, pivot map, foreground mask, aura profile, motion curve and reduced-motion poster.
- Use the same scene timeline to generate the GIF, preview poster, QA contact sheet and player frames.

Implementation:
- `.github/scripts/render_animated_assets.py`
- `.github/scripts/render_roster_showcase.py`
- `.github/scripts/make_showcase.py`
- `data/characters.json`
- `assets/prototypes/roster/`

Fallback:
- Until a character has validated anatomy layers, show a polished still cutout with its own aura; label it as an FX animation, not articulated body motion.

Validation:
- Eight unique eligible IDs; per-card portrait area and readable labels at desktop/mobile; unique per-character aura; genuine part-level motion where available; frame crossing with no mask defects; 12+ meaningful frames is only a technical minimum, not visual proof.

### 2.4 Developer Intelligence — data is real, controls are absent

Evidence:
- `render_dashboard()` reads `generated/snapshot.json` and progressively reveals contribution trend, language byte shares, activity heatmap and repository ranking.
- `intel-dashboard-animated.gif` is a GIF; README embeds it directly.
- GitHub README cannot host executable JavaScript controls.
- The standalone player has Play/Pause, seek, loop, speed and keyboard support, but `player/scene.json` and `player/frames/` are intentionally absent. The UI correctly shows no scene and disables playback.

Root cause:
- The GIF is autoplay media; it has no user-controlled playback.
- The companion player has no real frame manifest and is not integrated into the README through a deployed web page.

Impact:
- User cannot press Play/Pause for the data animation, despite the visual animation already existing.

Primary solution:
- Build a companion data-intelligence page/player from the real snapshot values, with actual Play/Pause, seek, loop, speed and reduced-motion controls.
- Deploy it through the repository's GitHub Pages workflow only after confirming Pages configuration; retain the GIF as README fallback.
- Do not put fake buttons in an image.

Implementation:
- `player/index.html`
- `player/player.js`
- `player/player.css`
- `player/scene.schema.json`
- `generated/snapshot.json`
- `.github/scripts/render_animated_assets.py`

Fallback:
- Keep the autoplay GIF in README and provide a documented local player launch until Pages is enabled.

Validation:
- Browser test: play/pause actually starts/stops; seek changes frame; loop and speed work; data equals snapshot; no invented zeroes; reduced-motion shows static state; mobile controls fit.

### 2.5 Dual-renderer mismatch — visible profile does not use the best hero path

Evidence:
- README references `assets/cover-animated.gif`.
- `render_animated_assets.py::render_hero` explicitly describes an original still character with animated aura.
- `make_editorial.py` separately builds a six-part SVG with small independent transforms and pop-out.
- `render_hero.py` injects the live data strip into `assets/cover-editorial.svg`, while the README displays the GIF instead.
- The SVG and GIF are not generated from the same frame timeline.

Root cause:
- Two independent hero renderers have become separate sources of truth.

Impact:
- The most capable layer-based work is not what the visitor sees in the README; live strip and motion details can diverge.

Primary solution:
- One scene definition and one renderer core; output SVG/PNG/GIF/player frames as deterministic targets.
- Ensure README points to the reviewed GIF and SVG preview is generated from the same scene.

Validation:
- Compare source SHA, layer count, canvas, frame timeline, and keyframe state across every output; no renderer-specific visual drift.

### 2.6 Metadata references missing local animation files

Evidence:
- `data/characters.json` contains animation paths under `assets/animatedarts/<id>/...`.
- The `assets/` directory on main has no `animatedarts/` folder.
- `data/asset-provenance.json` correctly marks several references as `reference_only_not_bundled`.

Root cause:
- Character metadata mixes external/reference paths with local files and available runtime scenes.

Impact:
- Future code or reviewers may assume official animation scenes are locally available when they are not.

Primary solution:
- Replace ambiguous free-text animation fields with structured fields: `source_reference`, `local_assets_available`, `local_scene_path`, `motion_mode`, `rights_status`, `verification_status`.
- Use `null` for missing local paths and never state a frame/layer count unless the file exists and has been inspected.

Validation:
- CI verifies every non-null local path exists; external reference fields are never treated as local assets.

### 2.7 Rights/provenance is a release blocker, but CI is report-only

Evidence:
- `data/asset-provenance.json` says `release_blocker: true`.
- All nine character entries are `review_required`; permission evidence is null.
- `validate_asset_provenance.py` defaults to inventory/report mode; `--strict` fails when unresolved assets exist.
- The standard validation workflow invokes the report-only mode, so a green CI run can coexist with an unresolved publication gate.
- README says fan use with attribution; that statement is not a permission record.

Root cause:
- Development validation and release authorization are intentionally separate, but the profile's visible status can be misunderstood.

Impact:
- A green workflow may be mistaken for approval to distribute more game-derived artwork or animation.

Primary solution:
- Keep ordinary development CI green with an explicit unresolved-rights report.
- Add a separate strict release job/tag gate that invokes `validate_asset_provenance.py --strict`.
- Do not add new third-party game art, extracted animation, mirrored sprites or derivative public files without documented permission. Existing assets remain subject to their own terms.

Validation:
- Strict release job fails while any asset is unresolved and passes only with exact permission evidence or replacement with assets whose licenses permit the intended use.

### 2.8 Automatic external artwork fallback is unsafe

Evidence:
- `.github/scripts/fetch_character_art.py` downloads a third-party X image and runs anime segmentation.
- `.github/workflows/live-profile.yml` invokes that script if `assets/characters/cut_680.webp` is missing.

Root cause:
- An unattended production workflow can retrieve and derive artwork without a fresh human rights review.

Impact:
- A missing local file can silently turn into a new public derivative with unverified rights.

Primary solution:
- Remove remote fetching from the live workflow; require an already-reviewed local file.
- If the file is missing, fail with a clear message rather than downloading it.
- Keep any manual ingestion path local-only and gated by provenance.

Validation:
- Network-disabled test proves the profile build uses only checked-in files; missing artwork fails closed.

### 2.9 Visual QA is structurally strong but not final visual acceptance

Evidence:
- CI checks SVG XML, asset presence, reconstruction error, JavaScript syntax, browser behavior, frame limits and synthetic test fixtures.
- The existing 98 protocol requires human review of identity, face/hair, costume, pose/anatomy, aura, frame depth and motion.
- No completed owner sign-off for the final eight cards, Broly rig, Vegito rig or full profile desktop/mobile render is recorded.

Root cause:
- Automated tests validate implementation invariants, not aesthetic similarity or exact character identity.

Impact:
- CI success can be confused with the user's 98% visual target.

Primary solution:
- Keep the existing rubric and require a review pack: same-pose reference alignment performed locally by the owner, 100% crop, contact sheet, mask overlay, desktop/mobile screenshots and a signed human score.
- Do not ask the AI workflow to scrape or ingest DBLegends screenshots, assets or animation. Follow the existing source-handling restrictions in the 98 protocol.

Validation:
- Weighted human score ≥98/100 (≥4.9/5 average), no critical veto defect, owner approval recorded.

### 2.10 Tool choice — Canva is not the missing component

Root cause:
- The bottleneck is not typography or a template; it is source resolution/permission, anatomical masks, pivots, occlusion, and a single animation timeline.

Primary solution:
- Keep `tools/rig-annotator/`, `tools/visual-qa/` and `.github/scripts/character_scene_pipeline.py` as the core.
- If external authoring help is needed and rights are clear, use Photoshop for precise mask cleanup and After Effects for motion timing/compositing. Canva may help with static layout polish only; it does not replace a registered anatomical rig or a frame renderer.
- Any external application remains an optional authoring aid; GitHub remains the delivery and source-of-truth repository.

## 3. Ordered implementation plan

### Stage A — Audit and baseline (this document)
State: complete.
Exit: current main, artifacts, workflows and blockers are recorded.

### Stage B — Metadata and source safety
Work:
1. Make animation availability explicit in `data/characters.json`.
2. Remove the unattended X image fetch fallback from `live-profile.yml`; keep local assets only.
3. Add a strict release-only provenance gate while keeping development inventory checks report-only.
4. Add CI checks that non-null local animation paths actually exist.
Exit: no false local animation claims; no unattended external art download; release gate fails closed.

### Stage C — One canonical scene/renderer contract
Work:
1. Define a versioned per-character scene manifest for canvas, crop, layer IDs, source checksums, pivots, z-order, occlusion masks, motion tracks and aura profiles.
2. Generate SVG, GIF, poster, contact sheet and player frames from the same scene/timeline.
3. Deprecate duplicate renderer-specific logic only after outputs match.
Exit: the README hero/showcase and preview/player use the same scene definition; deterministic builds.

### Stage D — Data Intelligence player
Work:
1. Build a companion HTML dashboard/player using `generated/snapshot.json`.
2. Implement working Play/Pause, seek, loop, speed and reduced-motion.
3. Test with real snapshot values and no synthetic metrics.
4. Add GitHub Pages deployment after confirming Pages availability; keep README GIF as fallback.
Exit: live URL or documented local player with browser tests proving controls.

### Stage E — Broly anatomy/pop-out
State: blocked for production art by absent high-resolution, permission-cleared source. Do not block source-independent work.
Work after lawful source exists:
1. Nine region masks on one registered canvas.
2. Measured pivots and hidden-pixel reconstruction.
3. Rear frame, torso behind frame, hair/head/fist/forearm/shoulder in front only where supported.
4. Rest-pose and mask QA.
5. Independent body/aura/lightning/impact tracks.
Exit: no critical mask/joint defects; actual character movement; contact sheet/loop reviewed.

### Stage F — SSB Vegito hero
Work:
1. Re-audit six existing partitions and add missing anatomical separation where justified.
2. Replace tiny arbitrary offsets with measured pivots and controlled movement.
3. Create original cyan electric aura choreography distinct from Broly.
4. Feed all outputs from the canonical renderer.
Exit: half-body hero, selective pop-out, independently moving anatomy and aura, visual approval.

### Stage G — Eight-character Showcase
Work:
1. Keep the eight slots and verify each unit's canonical ID/rarity from permitted owner-side reference checks.
2. Give each character its own crop, aura, layers, pivots, foreground mask and motion curve.
3. Build and review cards individually before combining.
4. Preserve compact readable metadata and improve character scale.
Exit: eight readable character-specific cards; no generic one-mask pop-out; no character described as articulated unless it is.

### Stage H — Final release
Work:
1. Desktop/mobile README review.
2. GIF frame count, file-size, loop and static fallback checks.
3. Player controls and real scene checks.
4. Strict rights gate.
5. 98/100 human rubric and owner sign-off.
Exit: every critical gate passes; no false claims.

## 4. What can proceed now vs. what is blocked

Can proceed without a new character master:
- source/metadata correctness;
- renderer consolidation architecture;
- dashboard Play/Pause;
- player UX and test coverage;
- build reproducibility;
- strict release-gate wiring;
- local synthetic rig tests;
- documentation and stage tracking.

Cannot honestly be marked complete without a permitted exact-pose source:
- final Broly anatomical masks and body rig;
- final Broly 3D pop-out;
- official-like Broly character motion;
- new public Vegito/roster derivatives where rights remain unresolved;
- 98% character fidelity sign-off.

The user has no separate Broly master. Do not turn that into repeated requests to the user. Keep the 320×400 cutout as pose proof only and keep the production gate blocked until a lawful high-resolution source is available.

## 5. No-false-completion rule

A green Actions run, a generated GIF, a moving aura, a broad silhouette overlay, a passing SVG validator or a player shell is not a completed 2.5D character animation. Only the evidence and human acceptance criteria above can close a stage.


## 6. Execution progress after the audit (2026-12-18)

### Stage A — Audit
- Completed and persisted in this document.
- Audit PR: #31, open draft at the time of this update.

### Stage B — Metadata and source safety
Implementation branch: `fix/profile-source-metadata-2026-12-18`
Implementation PR: #32 (open draft; CI pending at the time of this update).

Completed code changes on the branch:
1. `.github/scripts/fetch_character_art.py` is now a fail-closed deprecation stub; it no longer downloads from X or runs a segmentation model on a remote image.
2. `.github/workflows/live-profile.yml` now requires the checked-in local DBL85-01U cutout and fails with a clear message if it is missing.
3. `data/characters.json` now distinguishes source-animation references from local scene availability, rendered README motion and anatomical-rig status. Missing local scenes are represented as null rather than implied as bundled files.
4. `.github/scripts/validate_character_metadata.py` validates the structured metadata and ensures non-null local scene paths actually exist.
5. `.github/workflows/validate-profile-artwork.yml` runs the metadata validator and asserts the remote artwork fetcher remains disabled.
6. `.github/workflows/release-provenance-gate.yml` adds a strict tag/manual release gate using `validate_asset_provenance.py --strict`. It is expected to block release while the nine character assets remain unresolved.

Validation at update time:
- Workflow #50217502843: Python compilation, provenance/metadata inventory, compositor tests, Broly source gate and JavaScript syntax checks passed; browser smoke test was still running.
- Do not merge PR #32 until its latest full workflow is green and the PR head is rechecked.

No README artwork, GIF, profile layout or telemetry asset was modified by this implementation branch.

### Remaining immediate work
- Consolidate the README hero and roster output pipelines so the visible GIFs use the same scene definitions as the more advanced SVG/rig previews.
- Build an interactive Developer Intelligence player from the real snapshot; confirm GitHub Pages availability before claiming a hosted URL.
- Broly high-resolution source, permission evidence, anatomical masks and body rig remain blocked. The user has no separate master; do not ask them to produce one again.
- Vegito and the eight-character body rigs remain incomplete; continue source-independent code and QA work without claiming final 98% acceptance.


## 7. Additional renderer/validator finding and visible README fix

A second pass through `make_showcase.py` and `validate_showcase.py` found that:
- `make_showcase.py` looks for `assets/characters/rigs/<character-id>/rig.json`.
- The current rig directory contains only the layer-contract README; no per-character rig manifests are present for the eight support characters.
- Therefore all eight cards take the fallback branch: one complete character image receives whole-image hover/breath transforms. The SVG still contains a broad upper 42% pop-out clip.
- `validate_showcase.py` checks that motion classes, two SMIL transforms and eight pop-out groups exist, but does not require or report a positive count of actual `rigged-character` cards. A passing showcase validation can therefore coexist with 0/8 articulated rigs.

This is a validator semantic gap, not a Python/runtime failure. The next validation improvement must report the actual rigged count and distinguish whole-image fallback from part-by-part motion. A future strict visual release gate should require 8/8 rigs only after each character's layers, pivots and rights pass review.

### README roster correction in PR #33

The README previously displayed the stale concept file `assets/prototypes/roster/preview/roster-showcase.gif`. The repository already generated `assets/character-showcase-animated.gif` from the live profile workflow, with larger upper-body portraits, open-frame silhouette pop-out and per-character aura styles.

PR #33 changes only the README media reference to that existing canonical generated GIF and adds `.github/scripts/validate_readme_media.py` to check local README image paths, GIF decoding/frame counts, the media size budget and the absence of the stale prototype reference.

This is a visible presentation improvement, not body articulation: the canonical GIF still animates aura/particles around still character cutouts. The README structure and character artwork remain unchanged.


### Rig coverage validation correction (PR #33)

The same PR adds explicit rig coverage metadata to `generated/character-showcase.svg` and updates `.github/scripts/validate_showcase.py`:
- The generator records the number of actual `rigged-character` cards.
- The validator counts real rigged groups, compares them with the declared count, and prints both articulated rigs and whole-cutout fallbacks.
- `--require-full-rigs` is available for a future strict visual-release gate.

Current expected state is 0/8 part rigs and 8/8 whole-cutout fallback cards. Ordinary CI can pass while accurately reporting this incomplete stage; a strict full-rig check must fail until all eight have reviewed part manifests.


## 8. Scheduled publication workflow and provenance mismatch

A further audit of `.github/workflows/live-profile.yml` found that the five-minute scheduled workflow was rebuilding and publishing the character hero, roster, aura plates and SVG previews, then uploading those character previews as workflow artifacts. The strict provenance gate only ran on tagged/manual release; it did not stop the scheduled public regeneration path.

Cause:
- Character media generation and real-data dashboard refresh shared one script and one write workflow.
- The workflow had no branch between snapshot-backed data visuals and character-art derivatives.

Impact:
- Unresolved character art could be regenerated and published on every live-profile cycle despite `release_blocker: true`.

Correction in PR #33:
- `render_animated_assets.py` now supports `--dashboard-only`.
- The scheduled live-profile workflow uses that mode after collecting the real snapshot.
- The scheduled workflow no longer regenerates or commits the hero/roster character GIFs, SVGs, aura plates or remote character artwork.
- Character preview artifacts are no longer uploaded by the scheduled workflow.
- GitHub telemetry SVGs and the snapshot-backed Developer Intelligence dashboard continue to refresh.

This freezes existing public character media in place; it does not remove or claim permission for those existing files. New character derivatives remain blocked until the provenance gate is cleared.


## 9. Developer Intelligence Play/Pause implementation in PR #33

The data-player stage is now implemented as a standalone companion page:
- `player/data/index.html`, `dashboard.css`, and `dashboard.js` create a responsive SSB-styled dashboard.
- It fetches the latest public `generated/snapshot.json` from this repository at runtime; values are not invented or hardcoded.
- Play/Pause, seek, loop, 0.5×–2× speed, keyboard controls and reduced-motion behavior are implemented.
- Contributions, language mix, activity heatmap and repository rows progressively reveal from the snapshot.
- `.github/scripts/test_data_dashboard_browser.cjs` uses the existing Playwright CI browser to test snapshot loading, play, pause, seek, speed, loop, real metrics and reduced-motion fallback.
- `.github/workflows/deploy-data-player.yml` deploys the companion page to GitHub Pages and requests Pages enablement. A public URL must not be announced or linked in README until the deployment workflow succeeds.

The README GIF remains the no-JavaScript fallback. This interactive page is a data player only; the character scene player remains separate and awaits real approved character frames.


## 10. Data player hosting status

The interactive data dashboard implementation and Playwright browser tests pass. The first GitHub Pages deployment attempt (`50218895694`) failed at `actions/configure-pages` with `Resource not accessible by integration` while trying to create the Pages site. The repository's current GitHub Actions token does not have repository-administration permission to enable Pages.

Correction:
- Keep the deploy workflow manual-only until hosting permission is available, avoiding repeated red workflow runs.
- Do not add a live URL to README until a deployment has succeeded.
- The Vercel connector is an alternative host and has been surfaced for the owner to connect. After connection, deploy the existing `player/data/` page without changing the repository's profile architecture.

Current status:
- Dashboard HTML/CSS/JS: implemented.
- Real snapshot fetch: implemented.
- Play/Pause/seek/speed/loop/reduced motion: browser-tested.
- Public hosted URL: blocked by hosting authorization, not by dashboard code.


Vercel fallback preparation:
- `vercel.json` now declares `player/data/` as the static output directory.
- The page and all source files remain in GitHub; the Vercel connector must be connected by the owner before a deployment can be performed through that service.


## 11. Verified execution checkpoint — after PR #33

- PR #33 merged into `main`; README now points at the existing canonical animated roster GIF.
- Validation workflow `50218685207` completed successfully for the PR #33 head. It passed README media validation, metadata/provenance checks, rig-status validation, the dashboard-only non-mutation test, browser playback tests and the full artwork validation suite.
- Live profile workflow `50218895750` completed successfully after merge.
- Post-run SHA checks confirm `assets/cover-animated.gif` and `assets/character-showcase-animated.gif` remained unchanged while `assets/intel-dashboard-animated.gif` and `generated/snapshot.json` refreshed. This verifies the scheduled workflow now updates data without regenerating character derivatives.
- GitHub Pages run `50218895694` did not deploy because the current GitHub Actions integration token cannot create the Pages site. The workflow is changed to manual-only in PR #34; `vercel.json` prepares the Vercel static deployment path.

Current stage snapshot:
| Stage | Status |
|---|---|
| Root-cause audit and ordered plan | merged |
| Metadata/source-fetch safety | merged |
| README roster media reference | merged |
| Rig coverage false-positive correction | merged |
| Data dashboard Play/Pause implementation | browser-tested |
| Public hosting for data player | waiting on Vercel connector or Pages admin permission |
| Broly production anatomy | blocked by absent high-resolution, permission-cleared source |
| Vegito full anatomical motion | incomplete; six rough registered regions only |
| Eight support-character anatomical rigs | 0/8 |
| 98/100 visual acceptance | not achieved |

Do not convert the above into a completion percentage. The visual stages have different dependencies and only close on their own acceptance criteria.
