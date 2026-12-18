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
  - requires declared permission for local processing, modification, public display and public repository distribution;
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
  - runs `broly_source_gate.py --require-production` before any character concept renderer.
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
  - separate DBLegends administrator and Dragon Ball rightsholder permission evidence when source origin is DBLegends;
  - human reviewer, date, non-sensitive review evidence reference, permission-scope confirmation, and explicit checks for exact character/pose, image geometry/alpha, license, and no upscaling.
- The Broly review workflow now triggers on `main` only when files under `assets/prototypes/broly/source/**` change. Manual dispatch remains available. This avoids running renderers or producing false CI failures for unrelated code changes while no production master exists.
- No production master or provenance sidecar has been supplied. Broly production source status remains BLOCKED; this PR fixes the unsafe intake path, it does not generate a source asset.
