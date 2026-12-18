# Local Visual Reference QA — Execution Checkpoint
Date: 2026-12-18
Repository: MRaihan-XXL/MRaihan-XXL
Branch: `feat/local-visual-reference-qa-2026-12-18`

## Purpose and scope

Add a supporting local-only comparison tool for the owner to review a candidate render against an individual screenshot they personally selected from an allowed reference page. This tool does not change the profile README layout, compositor architecture, player architecture, or character roster.

The reference URL is stored only as text. No URL navigation, HTTP fetch, crawler, scrape, database/API access, AI ingestion, external image service, or image upload exists in the tool.

## Files

- `tools/visual-qa/index.html`: local image inputs, comparison modes and review rubric.
- `tools/visual-qa/visual-qa.css`: responsive review UI.
- `tools/visual-qa/visual-qa.js`: local overlay/difference rendering, weighted score, local PNG and JSON report export.
- `tools/visual-qa/README.md`: source handling, safe usage and score meaning.
- `.github/scripts/test_rig_annotator_browser.cjs`: extended Chromium smoke test for both rig annotator and visual QA.
- `.github/workflows/validate-profile-artwork.yml`: static syntax/no-network contract checks for the new tool.

## Features

- Local PNG/WebP/JPEG reference and candidate input.
- 32 MB/file, 4096 px/edge, 16 MP/image safety limits.
- Side-by-side, overlay and difference-map modes.
- Candidate opacity, scale and X/Y offsets.
- Local PNG comparison export.
- Eight-criterion human rubric with weights: 20/15/12/15/10/12/12/4.
- Six critical veto gates.
- JSON report captures the source URL as text and records that it was never fetched.
- A human 98/100 score requires a weighted average of >=4.9/5 and every critical gate clear. It is not an AI score, machine-vision result or objective pixel match.
- No selected reference or candidate image is sent off-device.

## DBLegends source boundary

The owner can manually browse the individual DBLegends page and select an individual screenshot for personal local review within the site's permitted use. The tool does not automate or assist with collection.

DBLegends.net Terms last updated 2026-10-27 prohibit automated scraping/crawling/bulk download/mirroring and prohibit use of its database/content as AI input or dataset/training/validation/testing material. Third-party Dragon Ball artwork and animation are not cleared for redistribution by their listing on the site. Do not feed DBLegends content to AI tools or publish screenshots/artwork without the relevant permissions. Keep the individual page URL with any private review.

## Browser test extension

The existing Playwright Chromium smoke test first tests the Rig Annotator, then opens Visual Reference QA with a synthetic 512x512 raster:
- Loads the same synthetic local file as reference and candidate.
- Cycles side-by-side, overlay and difference-map modes.
- Sets weighted ratings to produce a controlled 98.0/100 example.
- Checks all six critical gates.
- Verifies the local PNG and JSON report exports.
- Verifies that the filter URL is stored as text and no external network requests were made.

The test fixture contains only abstract synthetic geometry; it does not include DBLegends or character artwork.

## Current status

Implementation is on a dedicated feature branch. No README/profile art, character data, candidate artwork or player scene has been changed. CI must pass before merge. Browser smoke tests demonstrate application behavior with synthetic assets only; human visual judgment and public-use rights review remain the owner's responsibility for every actual candidate.


## Merge and post-merge verification update

- PR #22 merged to main as `9511987df0928286fd01e78e012162219e624f8e`.
- Latest PR #22 feature-branch browser test passed on run `50199039257`. It verified the Rig Annotator and Visual Reference QA pages with synthetic images only, produced a controlled 98.0/100 rubric result, exported comparison PNG and JSON, and observed no HTTP(S) request to an external origin.
- Post-merge `Validate profile artwork` completed successfully on the exact merge commit `9511987df0928286fd01e78e012162219e624f8e`: run `50199266075`.
- Post-merge `Live profile cards` completed successfully on the exact merge commit: run `50199266074`.
- The live-profile workflow then generated a telemetry-only bot commit `1373e70260da7f8327bc4c8a25aa81129f2779ed`. Its changed files were telemetry SVG/JSON and the developer-intelligence GIF; it did not modify character artwork, character data, or the README layout.
- Current main head after that telemetry refresh: `1373e70260da7f8327bc4c8a25aa81129f2779ed`.
- PR #18 remains open as a draft/on-hold and is not merged. Do not use it to ingest DBLegends data with AI or publish its catalogue snapshot/assets.
- No Broly or Vegito production rig, final 2.5D character scene, or new character-specific animation has been created by these tool PRs. The next content-production stage still requires a source master that is legitimately usable for the intended processing/publication, human-approved masks/pivots, hidden-pixel reconstruction, and character-specific visual QA.

## Available local tools

- Rig annotation: `tools/rig-annotator/index.html`
- Manual reference comparison and human rubric: `tools/visual-qa/index.html`
- 2.5D compositor: `.github/scripts/character_scene_pipeline.py`
- Player: `player/index.html` (still has no production scene/frame sequence)
