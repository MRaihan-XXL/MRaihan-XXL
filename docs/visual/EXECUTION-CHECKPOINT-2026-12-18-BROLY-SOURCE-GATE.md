# Execution Checkpoint — Broly Source Intake Permission Gate
Date: 2026-12-18
Repository: MRaihan-XXL/MRaihan-XXL
Branch: `feat/broly-source-intake-permission-gate-2026-12-18`
Base at branch creation: `03d94c57c17003801eef79058790f1181e1665ee`

## Objective

Close the production intake gap before further Broly artwork work. The old segmentation preparation script selected a file merely because it existed at a preferred path, and the Broly review workflow immediately ran concept renderers. This made source existence look too much like source approval.

The new pipeline is fail-closed. It does not collect assets, scrape DBLegends, use another catalogue, call an AI tool, upscale the 320x400 fallback, or make a legal determination.

## Implemented

- `.github/scripts/broly_source_gate.py`
  - accepts only the three declared local Broly master paths;
  - validates exact character ID / DBL identifier, path, SHA-256 and dimensions;
  - requires PNG, WebP or TIFF with real alpha;
  - requires 900 px short edge / 1400 px long edge minimum;
  - enforces 4096 px maximum edge, 16 MP maximum canvas and 32 MB maximum file;
  - requires a provenance sidecar with approved status, named rights holder, permission basis and evidence reference;
  - requires declared permission for local processing, modification, public display and public repository distribution from the artwork source owner;
- requires explicit permission evidence from the underlying Dragon Ball character IP rightsholder for every source origin;
- if the source origin is DBLegends.net or a subdomain, additionally requires separate DBLegends administrator permission;
- requires a separate human reviewer attestation recording reviewer, date, evidence reference and confirmation that the permission scope, exact character/pose identity, image geometry/alpha, licence evidence and non-upscaling were checked;
- if the source origin is DBLegends.net or a subdomain, requires separate permission evidence from both the DBLegends administrators and the applicable Dragon Ball game-art rightsholder;
  - rejects automated source collection and AI-processed input;
  - caps the manifest at 64 KB;
  - distinguishes technical/declaration preflight from human production approval.
- `.github/scripts/test_broly_source_gate.py`
  - uses synthetic RGBA images only;
  - tests valid intake, missing/empty/oversized manifest, checksum mismatch, low resolution, unapproved rights, incomplete permission scope, automated source collection, AI processing, wrong character, wrong path and malformed metadata types.
- `.github/scripts/prepare_broly_segmentation.py`
  - no longer selects `assets/characters/cut_730.webp` as a production fallback;
  - refuses to prepare a review pack without a master that passes source preflight;
  - keeps human rights review, mask review, pivot review and rig approval as separate gates.
- `.github/workflows/broly-segmentation-review.yml`
  - runs `broly_source_gate.py --require-production`;
  - prepares only a coordinate grid and nine-part annotation template from the exact same approved source;
  - uploads a GitHub Actions review artifact (access follows repository visibility/permissions) and does not render character concepts, update README assets or push generated art.
- `.github/workflows/validate-profile-artwork.yml`
  - compiles the new gate, test and preparation script;
  - runs the synthetic source-gate tests;
  - asserts the gate implementation contains no HTTP/client request code.
- `assets/prototypes/broly/source/provenance.template.json`
  - provides a deliberately unapproved sidecar template.
- `docs/visual/BROLY-SOURCE-INTAKE.md`, `assets/prototypes/broly/asset-manifest.json` and `assets/prototypes/broly/STAGE-STATUS.json`
  - record the new fail-closed contract and current blockers.

## Current measured source state

- Existing repository cutout: `assets/characters/cut_730.webp`, 320x400 px, SHA-256 `50ece63b9da51b1290a4259178caa195192eceeb7692995a08459e5ed4240de0`.
- It remains a pose-proof asset only. It is not a large-hero master and is no longer used as the automatic production fallback.
- No file currently exists at the approved production master paths.
- No `assets/prototypes/broly/source/provenance.json` exists.
- The source gate's expected current result is therefore `BLOCKED`.
- Existing nine character artworks remain rights-review items; no permission evidence is added by this PR.

## DBLegends source-use boundary

The current DBLegends.net Terms of Service (last updated October 27, 2026) permit personal reading, page links and sharing an individual page/screenshot/gameplay clip with a clear link back. They prohibit automated scraping/crawling/bulk downloading/mirroring, bulk reuse to build another app/database/dataset, and use of database content as AI input. They also state that listing third-party game assets does not grant redistribution rights.

Official terms: https://dblegends.net/terms

No DBLegends catalogue, page, API or asset was fetched by this branch. PR #18 remains a draft/on-hold; its bulk roster snapshot must not be merged or used as AI input. A master based on DBLegends content requires explicit permission covering the intended processing and distribution from the applicable rights holders and, where DBLegends proprietary content is reused, the DBLegends administrators.

## Validation plan

The required GitHub Actions validation is the existing `Validate profile artwork` workflow:
1. Python compilation of the source gate, source tests and Broly preparation script.
2. Synthetic-only tests for all source gate cases.
3. Existing compositor, browser tool, player, artwork and SVG/showcase regression suites.

The Broly review workflow is intentionally blocked until an authorized, sufficiently large source plus provenance sidecar is supplied. Its automatic push trigger is now limited to source intake path changes on `main`, so code changes do not produce a misleading failed build when no source has been supplied. No new character artwork is rendered or committed by this source-intake change.

## Remaining production work

1. Obtain a legitimate exact-pose source master with permission covering modification and public repository display.
2. Complete the sidecar and have a human reviewer inspect the actual permission evidence.
3. Pass the source preflight and human source approval.
4. Trace the nine anatomical regions, record pivots and z-order, and reconstruct hidden pixels only where justified.
5. Pass exact rest-pose reconstruction and true front-frame occlusion QA.
6. Only then build Broly's body/aura/lightning animation.
7. Port the proven pipeline to SSB Vegito, then the eight supporting cards and interactive player.

No README layout or character artwork is redesigned in this stage. Existing structure and the user's target remain unchanged.


## Latest PR head validation (2026-12-18)

- Latest full head workflow run `50202949135` completed successfully.
- Passed: Python compilation; provenance inventory; compositor tests; 18 synthetic Broly source-gate tests; static no-network checks; Rig Annotator + Visual QA Chromium smoke test; player contract; artwork generation; SVG/showcase invariants.
- The source gate's final policy explicitly distinguishes technical/declaration preflight from human signoff. Production approval requires:
  - complete technical/source and declared permission fields;
  - underlying Dragon Ball character IP permission evidence for every source origin, plus separate DBLegends administrator permission when the source origin is DBLegends;
  - human reviewer, date, non-sensitive review evidence reference, permission-scope confirmation, and explicit checks for exact character/pose, image geometry/alpha, license, and no upscaling.
- The Broly review workflow now triggers on `main` only when one of the three exact master paths or `provenance.json` changes. Manual dispatch remains available.
- The post-merge workflow run `50203355630` stopped at the gate because there was no production master; every render and upload step was skipped. This was the expected fail-closed result, not a segmentation failure.
- A follow-up correction removes all legacy Broly/Vegito/roster renderers from this workflow. Those scripts used repository cutouts; they must not be allowed to produce output from a different source than the one approved by intake.
- The corrected workflow only prepares a coordinate grid and nine-part annotation template from the same approved master, then uploads the review pack as a 30-day GitHub Actions artifact. It has read-only repository permissions and never pushes generated visuals.
- No production master or provenance sidecar has been supplied. Broly production source status remains BLOCKED; this PR fixes the unsafe intake path, it does not generate a source asset.


## Follow-on correction — source consistency (2026-12-18)

A second audit found that the old Broly workflow still called legacy concept scripts after the new master gate. Those scripts explicitly read `assets/characters/cut_730.webp` (320x400), independent of the newly accepted master path. This would have allowed a source mismatch after the gate passed.

The follow-up branch `fix/broly-review-workflow-source-consistency-2026-12-18` corrects this:
- segmentation preparation now requires `production_approved`, not only technical preflight;
- the Broly workflow runs only the gate and coordinate-grid/annotation-template preparation;
- no stale concept renderer, Vegito renderer, roster renderer, README mutation, or Git push runs in this workflow;
- generated source-review files are uploaded only as a private Actions artifact;
- CI tests enforce the workflow shape and source-approval condition;
- README copy now labels the current Broly display as a silhouette-based concept, not a completed anatomical rig;
- stage ledger is synchronized to `main` and marks all unresolved production steps explicitly.

This keeps the existing profile layout intact while preventing an approved master from being silently bypassed by old renderers.


## PR #25 — source-locked template import (2026-12-18)

Merged PR: https://github.com/MRaihan-XXL/MRaihan-XXL/pull/25
Merge commit: `42ddde1df483099f28230895e892da5f7c95ae2b`

The existing Local Rig Annotator now imports the nine-part Broly annotation template from the approved-source review artifact. It checks:
- exact Broly: Fury / DBL95-02L identity and template type;
- source path and source SHA-256 against the exact locally loaded PNG/WebP bytes;
- exact master canvas dimensions;
- recorded source-gate PASS, production approval and human-rights-review attestation;
- production resolution thresholds;
- nine unique semantic anatomy region IDs, z-indexes, and valid polygon/pivot data.

Browser tests use synthetic images only and verify successful import, wrong checksum rejection without mutation, missing production approval rejection, stable IDs/z-order, preset tracing, annotation export preserving source SHA, and the 512x512 layout-study image being blocked from production template import. The local annotator performs no remote asset requests.

The workflow validation on the final PR head completed successfully twice:
- `50209812865`: success;
- `50209821613`: success.

Post-merge validation on `main`:
- `50210100732`: Validate profile artwork — success;
- `50210100830`: Live profile cards — success.
The subsequent live automation produced telemetry head `60b68018b6f09478621c43601c9a4c7c65346654`; the README structure and character artwork were not redesigned in this stage.

## Current progress after PR #25

Completed engineering stages:
1. Fail-closed Broly source intake and separate permissions.
2. Source-consistent annotation preparation workflow.
3. Local Rig Annotator hardening and source-locked template import.
4. Local Visual QA comparator with manual weighted acceptance rubric.
5. Feature/fix branch validation on push; Live Profile publishing restricted to `main`.

Still blocked or not completed:
1. No authorized high-resolution exact-pose Broly master exists in the repository intake path.
2. No `provenance.json` with underlying Dragon Ball character IP permission and human reviewer approval exists.
3. The 320x400 cutout is pose-proof only; do not segment, upscale or build a final rig from it.
4. Actual masks, pivots, hidden-pixel reconstruction and true 2.5D front-frame occlusion are not yet created.
5. Independent anatomical body animation remains unbuilt; aura motion is not a substitute.
6. SSB Vegito's final production master/rig, eight final character source/rights checks, and playable frame sequence remain.
7. 98% is an aspirational human-review target, not a current measured acceptance score.

The README layout and selected main hero direction remain unchanged.


## Final checkpoint — PR #25 and current main (2026-12-18)

- PR #25 is merged: https://github.com/MRaihan-XXL/MRaihan-XXL/pull/25
- Merge commit: `42ddde1df483099f28230895e892da5f7c95ae2b`.
- Final PR head: `e0b893bba43f78e386993ad5f7668740f6a0d1d1`.
- Full validation runs for the final PR head: `50209812865` and `50209821613`, both successful. Browser test, including the Broly source-locked template import/rejection cases, passed.
- Post-merge main validation: `50210100732`, successful.
- Post-merge Live Profile workflow: `50210100830`, successful.
- Latest observed main checkpoint commit: `00fb780d62955e751456aadcdefe7e8de90cd2a8`; Validate profile artwork run `50210404606` completed successfully.

### Implemented in PR #25

The existing Local Rig Annotator has a local-only Broly template import. It verifies the loaded PNG/WebP bytes by SHA-256, exact canvas, Broly identity, production resolution, source-gate status, production approval/human-review record, and the complete nine-region schema. Wrong checksums or unapproved templates are rejected before existing annotations are modified. The output JSON retains the source checksum.

The browser regression now uses a production-sized synthetic 1400x900 source and a separate 512x512 study fixture. It tests successful nine-layer import, invalid checksum rejection, unapproved template rejection, preset tracing/export, low-resolution production-import blocking, and no external network requests. No game character art or DBLegends database content is used in these tests.

### Current state

- Existing README/profile structure and the eight supporting cards remain intact.
- Main hero remains SSB Vegito (DBL61-01U).
- Broly remains the first intended half-body 2.5D anatomy/pop-out production benchmark.
- Current Broly 320x400 asset remains historical pose-proof only.
- Broly production-source gate remains BLOCKED: no approved high-resolution PNG/WebP master, no provenance sidecar with underlying character IP permission, and no human rights-review approval are present.
- Real Broly anatomy contours, pivots, hidden-pixel reconstruction, frame occlusion, independent body animation, aura/lightning motion, and human 98% visual acceptance are not complete.
- Eight-card production animation polish and final human source/pose review remain.
- PR #18 remains draft/on hold; do not merge catalog-derived DBLegends snapshot work without resolving source permissions and removing prohibited collection/AI-input material.

The next safe production action is to supply an exact-pose, high-resolution source and its written permissions through the documented intake, then run the gated annotation workflow. Until then, using the low-resolution cutout or automated DBLegends collection as a substitute would violate the production-source rules recorded in this checkpoint.


## Final main verification — 2026-12-18

The documentation checkpoint PR #26 is merged. Current `main` is `35223cfc094f19fb2004623cda4af7b7dcea7fca`. The complete `Validate profile artwork` workflow run `50213506697` completed successfully, including Python compilation, asset provenance audit, registered-layer compositor tests, Broly source-gate tests, JavaScript syntax checks, Chromium browser tests, player contract validation, artwork generation and SVG/showcase invariants.

The ledger now records this exact main commit and validation run. Production artwork status is intentionally unchanged: Broly still has no approved high-resolution PNG/WebP master, provenance evidence or human rights review. No anatomy rig or 98% visual acceptance is claimed.


## Latest main checkpoint — PR #27 (2026-12-18)

- PR #27 merged as `2766524bc4a5d4d603c54c9f6f208a473eaf6997`.
- The exact main commit passed `Validate profile artwork` run `50214120606`.
- Full run steps passed: source inventory, compositor, Broly intake gate, annotator JS/browser tests, player contract, generator, SVG and showcase invariants.
- Current stage ledger now points to this exact verified commit and run.

### Source terms re-check

DBLegends Terms of Service still identifies its latest update as October 27, 2026. It permits personal reading and sharing an individual page with a link back, but prohibits automated scraping/crawling/bulk downloads/mirroring, bulk reuse, and using database content as AI input. It also states that Dragon Ball assets remain the property of the respective rights holders and that availability on DBLegends does not grant redistribution rights. See https://dblegends.net/terms.

No character catalog, API, card-render collection or asset was fetched or used as AI input in this checkpoint. The project keeps individual page links and a manual, local authoring workflow, while requiring appropriate written rights for public derivative use.
