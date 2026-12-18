# Execution Checkpoint — 2.5D Compositor and Local Rig Annotator
Date: 2026-12-18
Repository: MRaihan-XXL/MRaihan-XXL
Current main at checkpoint: `d698c1e74ffe486a2dcba2d5cfd6217350b2a92c`

## Locked creative target

- SSB Vegito (DBL61-01U) remains the primary profile identity.
- Broly remains the first anatomy / half-body / frame-crossing benchmark.
- The intended visual is a half-body portrait: torso and base anatomy behind the frame, with only supported hair/head/hand/fist/forearm/elbow/shoulder regions crossing the front frame.
- Body motion, aura, lightning, particles and impact effects must remain independent tracks.
- Eight supporting character slots remain part of the Showcase, using the existing project structure.
- The user requested the DBLegends ULTRA+LEGEND filter as the only character-reference source and a 98% likeness target. A percentage is an aspirational visual acceptance target; no score is claimed until a lawful reference can be reviewed at matched scale and a human comparison is completed.
- External apps are supporting tools only. They must not replace the existing GitHub profile layout or its architecture.

## Completed and merged

### PR #16 — audit and roadmap
Merged. The current root-cause, solution, risk, fallback and validation ledger is in:
`docs/visual/EXECUTION-CHECKPOINT-2026-12-18-AUDIT.md`.

### PR #17 — player runtime hardening
Merged. The standalone player now restricts frame paths to local `player/frames/` assets, enforces scene limits and uses a bounded LRU image cache. The player is still infrastructure only: no approved `scene.json` or real frame sequence has been installed.

### PR #19 — registered-layer 2.5D compositor
Merged as `db17eace0b4a5ecdd8878cd0b4c4f3c4726759ab`.
Files:
- `.github/scripts/character_scene_pipeline.py`
- `.github/scripts/test_character_scene_pipeline.py`
- `.github/workflows/validate-profile-artwork.yml`
- `.github/workflows/live-profile.yml`
- `docs/visual/CHARACTER-SCENE-COMPOSITOR.md`

Capability:
- Full-canvas registered layers and explicit z-order.
- Independent keyframe tracks for anatomical parts and aura layers.
- Foreground pop-out pass using a separately authored mask of an actual anatomy layer.
- Parent graph, motion limits, asset paths, frame dimensions and pop-out z-order validation.
- Optional source/rest-pose reconstruction comparison.
- Deterministic PNG frame, poster and optional GIF output.
- Synthetic tests use abstract geometry only; no character assets or external DB content.

CI evidence:
- PR #19 latest head workflow passed all jobs, including compositor tests, player syntax/contract, artwork generation and SVG/showcase checks: run `50195009223`.
- Post-merge main validation passed: run `50195162769`.

### PR #20 — local rig annotator
Merged as `d698c1e74ffe486a2dcba2d5cfd6217350b2a92c`.
Files in `tools/rig-annotator/`:
- `index.html`
- `rig-annotator.css`
- `rig-annotator.js`
- `README.md`

Capability:
- Opens a local PNG/WebP/JPEG source image in the browser.
- Traces polygon masks for anatomy regions.
- Records pivots at visible joint centers.
- Traces a separate pop-out mask for the foreground crossing region.
- Exports annotation JSON, selected anatomy PNG and selected pop-out mask PNG.
- No network upload, external libraries, or character art bundled.

PR #20 validation passed on head `d41cef8dd2bc9430346b016819c7f8360065f78a`, workflow `50195440317`.
The post-merge main validation workflow for `d698c1e74ffe486a2dcba2d5cfd6217350b2a92c` was running at checkpoint time: `50195596525`.

## DBLegends source / rights restriction

The current DBLegends.net Terms of Service (last updated 2026-10-27) prohibit automated scraping/crawling/bulk download/mirroring and prohibit using the database/content to feed AI answers or build datasets. They also state that listing the game's art does not grant redistribution rights to that art.

Therefore:
- Do not use an AI workflow to scrape, ingest, mirror, or transform the DBLegends catalogue/API/card art/animation data.
- PR #18 (DBLegends catalogue snapshot/roster validator) remains open and draft/on hold; it is not merged. It requires written authorization for the intended AI-assisted and redistribution use, or a revision that removes copied database content entirely.
- User-provided visual references can guide the intended look, but they do not grant rights to redistribute game artwork.
- Use only user-owned/licensed/commissioned source assets for public production. Visible attribution is not a substitute for permission.
- If written permission covering the intended operation is obtained, record the permission scope/evidence before resuming that source workflow.

## Current true stage status

| Workstream | Status | Exit condition |
|---|---|---|
| Audit, root cause, roadmap | Complete and persisted | Maintain this ledger |
| Player runtime safety | Merged and CI validated | Real scene and browser interaction testing |
| 2.5D registered compositor | Merged and CI validated using synthetic fixture | Use on approved real character layers |
| Local anatomy/pivot/mask annotator | Merged and CI validated statically | Manual browser interaction/export check |
| Broly source master | Blocked | Exact-pose, permitted high-resolution master |
| Broly masks and pivots | Not started on a permitted production master | Human-reviewed anatomy contours and pivots |
| Broly rest-pose reconstruction | Not started | Pixel/alpha reconstruction gate passes |
| Broly true pop-out | Pipeline available; no production anatomy mask | Hair/fist/forearm crosses the foreground frame with correct occlusion |
| Broly body and aura motion | Not implemented as a character scene | Independent body and aura animation tracks and loop QA |
| SSB Vegito final hero | Existing rough concept only | Authorized master, anatomy rig and individualized aura |
| Eight supporting Showcase units | Existing concepts only | Confirmed permitted sources, enlarged cards and per-character treatment |
| Data animation/player scene | Player scaffold only | Real approved data/frames, scene manifest and browser QA |
| README final visual update | Not done | Only after visual acceptance and rights gates |

## Next execution sequence

1. Complete the post-merge main validation for PR #20.
2. Manually open `tools/rig-annotator/index.html` in a desktop browser and test local image load, contour creation, pivot placement, pop-out mask export and annotation JSON. Do not call browser interaction passed until this is actually tested.
3. Obtain or create a source artwork master with documented rights for the intended use. For Broly target production threshold remains short edge >=900 px and long edge >=1400 px; do not fake upscale the existing 320x400 pose-proof image.
4. Annotate Broly anatomy, export full-canvas layers/masks, repair hidden joint pixels in an image editor, then validate rest-pose reconstruction.
5. Approve a static 2.5D composition before animating. The torso remains behind the frame while only the chosen anatomical mask areas cross the foreground.
6. Add per-part body motion and separate Broly aura/lightning choreography; produce contact sheets and inspect edge/seam/loop quality.
7. Reuse the proven pipeline for SSB Vegito, then the eight supporting characters.
8. Add actual rendered frames to the player only when the approved sequence exists; deploy Pages only after browser tests.
9. Perform visual comparison against references that may lawfully be used, at matched crop and scale. Do not claim 98% likeness without a documented review method and human sign-off.
10. Update README and profile GIFs only after the new output passes desktop/mobile visual QA, performance and rights gates.

## Release / merge rule

Passing CI means code and structural invariants passed. It does not mean a character looks like Dragon Ball Legends, that an animation is finished, or that asset redistribution rights exist. Preserve current live profile assets until a replacement is visually accepted. A generated image, a green workflow, and a merged PR are not final visual acceptance.


## Post-merge verification update

- Local Rig Annotator PR #20 was merged into main as `d698c1e74ffe486a2dcba2d5cfd6217350b2a92c`.
- Post-merge main validation completed successfully on that exact commit: workflow run `50195596525` (2026-12-18). It passed Python compilation, provenance inventory, synthetic 2.5D compositor tests, JavaScript syntax checks for both the player and local annotator, player contract validation, artwork generation, and SVG/showcase invariants.
- Browser interaction of the annotator has not yet been manually tested with a permitted source image. CI confirms static code/contract behavior, not user interaction quality or export fidelity.
- Main now contains this checkpoint update in commit history. Current artwork rights inventory remains 0/9 rights-cleared; no production character art or character animation scene has been newly published.


## PR #21 — Rig Annotator hardening, compositor export bridge and visual acceptance protocol

Merged to main as `ac930f885326753c56ca7078be3fe80fdaa812a4`.

Changes:
- Source file ceiling 32 MB; canvas edge ceiling 4096 px; canvas area ceiling 16 MP.
- Images below the 900 px short-edge / 1400 px long-edge target are explicitly study-only, not final masters.
- Polygon input limited to 1000 points; degenerate contours rejected.
- Pivot placement must be inside its anatomy contour.
- Pop-out mask vertices and edge midpoints must remain within the anatomy contour.
- Polygon completion uses an explicit button to avoid duplicate point insertion from double-click event sequences.
- Export JSON now includes compositor-compatible anatomy layer and pop-out pass entries, suggested front-frame/pop-out z-values, missing pivot/contour checks, and required missing background/frame/aura layers.
- Added a human 98% visual-acceptance protocol with weighted criteria and critical veto defects.
- CI now installs Playwright 1.61.0 (supports the GitHub Ubuntu 26.04 runner), runs a real Chromium smoke test with a synthetic 512x512 raster, checks polygon/pivot/mask interaction, and verifies local JSON/PNG downloads.

CI evidence:
- Latest PR #21 head workflow run `50198169022` completed successfully. The browser smoke test and all remaining profile checks passed.
- The earlier browser run `50197954607` failed on an overly strict test assertion requiring exact integer pivot coordinates; the actual browser correctly returned a fractional sub-pixel coordinate. The assertion was corrected to a <0.5 px tolerance and re-run successfully.
- Earlier setup attempt `50197871685` exposed Ubuntu 26.04 incompatibility in Playwright 1.57 and an over-escaped grep expression. The workflow now pins Playwright 1.61.0, which officially supports Ubuntu 26.04, and uses a simpler network-API guard. These were corrected rather than ignored.

## Latest live repository state

- Current main head after PR #21: `ac930f885326753c56ca7078be3fe80fdaa812a4`.
- PR #19, #20 and #21 are merged.
- PR #18 remains open as a draft/on-hold; it must not be merged. The DBLegends.net Terms of Service prohibit automated access and use of database content as AI input/datasets, and listing third-party game artwork does not confer redistribution rights. Do not use this branch to feed AI or publish its data/assets. The owner may continue personal manual browsing and link to individual pages within the site's permitted-use conditions.
- Post-merge main validation for PR #21 was queued when this checkpoint was updated; do not label post-merge validation complete until its workflow succeeds.
- No actual Broly or Vegito rig, character animation scene, or final README artwork has been produced in this stage. The tools are now stronger, and the next production gate remains a permitted high-resolution master plus owner-reviewed anatomy masks/pivots/hidden-pixel reconstruction.
