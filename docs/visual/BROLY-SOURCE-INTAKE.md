# Broly source intake specification

Status: fail-closed intake contract. No production master is currently accepted.

Character target: Broly: Fury / DBL95-02L / character ID 730.

## Approved local intake paths

Place one manually supplied, authorized source master at the first available path:

1. `assets/prototypes/broly/source/master.png`
2. `assets/prototypes/broly/source/master.webp`
3. 

The source must be accompanied by:

`assets/prototypes/broly/source/provenance.json`

A blank structure is provided in `provenance.template.json`. It is intentionally not approved and will fail the gate until every field is completed with real evidence.

## Technical gates

- Exact selected character and pose: Broly: Fury, DBL95-02L, forward-fist pose.
- PNG or WebP with a real transparent alpha channel. These are the only production master formats accepted by the source gate and the browser-local annotator; JPEG is excluded because it cannot preserve transparency.
- Minimum short edge 900 px and long edge 1400 px.
- Maximum 4096 px per edge, 16 megapixels total, and 32 MB file size.
- SHA-256 must match the source bytes exactly.
- Manifest dimensions and source path must match the decoded image.
- The source must not be upscaled from `assets/characters/cut_730.webp` and relabelled as an original master.

## Required provenance and permissions

The sidecar must record:
- exact source filename, SHA-256 and dimensions;
- origin type (user-owned, commissioned, licensed or supplied by the rights holder);
- creator/rightsholder;
- the permission or licence basis and an evidence reference;
- rights status set to `approved`;
- permission scope covering local processing, modification, public display and public repository distribution;
- that the source was supplied manually, not collected through automated requests;
- that AI processing is not used by this pipeline.

The source gate checks declared information and technical properties and requires explicit permission evidence from the underlying Dragon Ball character IP rightsholder for every source origin. DBLegends-derived sources additionally require DBLegends administrator permission. It also requires a human-review attestation before allowing production rendering. The reviewer must explicitly affirm exact Broly identity/pose, image geometry/alpha, underlying licence/permission evidence, and that the file was not upscaled from the low-resolution pose-proof cutout. It does not make a legal determination or independently verify a licence. The attestation must be completed only after a person inspects the underlying evidence; CI cannot certify that evidence by itself. Keep the underlying permission evidence available for human review. Do not put confidential contracts, private contact details or personal data in the public repository; use a non-sensitive evidence reference and retain the original evidence privately.

## DBLegends source boundary

The owner may read DBLegends pages personally and link to individual pages. Its Terms also allow sharing an individual page, screenshot or gameplay clip with a clear link back. They prohibit automated scraping, crawling, bulk downloading, mirroring, automated requests, bulk reuse to build another app/database/dataset, and use of the site's database/content as AI input. Third-party Dragon Ball art and models remain with their rights holders; availability on DBLegends does not grant redistribution rights.

Reference terms: https://dblegends.net/terms

This repository must not fetch the DBLegends catalogue or API, bulk-copy unit records, extract/download proprietary game assets, hotlink DBLegends assets, or feed its screenshots/assets to AI. A manually viewed reference page is not by itself permission to extract, modify, or publish game artwork. For a public production master, obtain explicit written permission covering the intended processing and distribution from the applicable Dragon Ball character IP rightsholder. When the source itself is DBLegends-derived, obtain separate written permission from the DBLegends administrators as well. A commission from an illustrator or ownership of a source file does not by itself document rights to the underlying Dragon Ball character.

No other catalogue or asset site is substituted as a new content source. Other apps may be used only for supplemental authoring/QA after the source itself is authorized.

## Fail-closed behavior

- The production workflow runs `.github/scripts/broly_source_gate.py --require-production` before any character concept renderer.
- Missing source, missing sidecar, checksum mismatch, inadequate resolution, invalid alpha, incomplete permission scope, or missing human-review attestation blocks the production workflow.
- The 320x400 `assets/characters/cut_730.webp` file remains a historical pose-proof asset only. It is not a fallback production master.
- `assets/prototypes/broly/segmentation-annotations.template.json` is explicitly marked pose-proof-only; `assets/prototypes/broly/rig.json` has no production master assigned until a new source passes intake.
- The segmentation preparation script refuses to create a review pack unless the master and declared permission evidence pass technical checks and a human reviewer attestation is recorded.
- No anatomical masks, hidden pixels, pivots, body rig, or game-animation claims are fabricated to bypass a failed gate.

## What happens after acceptance

1. Human reviewer checks source and permission evidence.
2. The gate verifies the image dimensions, alpha channel, SHA-256, manifest fields and permission scope.
3. A coordinate grid and nine-part annotation template are generated.
4. A human traces the nine anatomical regions and frame-crossing occlusion groups.
5. Every pivot and z-order is reviewed against the actual pose.
6. Hidden joint pixels are reconstructed only where necessary and with defensible source evidence.
7. The assembled rest pose must match the untouched master before animation is allowed.
