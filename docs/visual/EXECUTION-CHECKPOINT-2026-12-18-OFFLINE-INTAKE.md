# Execution Checkpoint — Offline Scene Intake
Date: 2026-12-18
Repository: MRaihan-XXL/MRaihan-XXL
Branch: `feat/offline-scene-intake-2026-12-18`
Pull request: #30
Latest implementation commit at checkpoint creation: `fe02ed405e9e0430c405f709edd13654d8a1ffe0`

## User direction remains locked

- SSB Vegito remains the primary profile hero.
- Broly remains the first half-body anatomy and frame-crossing benchmark.
- Hair/head/hand/fist/forearm/elbow/shoulder may cross the front frame only where real source anatomy supports it.
- Body, aura, lightning, particles, impact and frame planes remain independent.
- Eight ULTRA/LEGEND supporting cards stay in the existing profile structure.
- Developer Intelligence must animate real data; Play/Pause must control real frames.
- No wholesale README redesign.
- 98% remains a human visual acceptance target, not a claim or automatic similarity score.

## User does not have a high-resolution master

The user has confirmed they do not possess a separate high-resolution Broly master. Do not keep asking them to locate or prepare one as a prerequisite for repository audit, infrastructure, or other safe development.

Continue work using the repository's existing code and assets as diagnostic/pose-proof context. Do not upscale the 320x400 Broly cutout and call it a production master. Do not create false anatomical layers or claim the body is articulated when it is not.

The supplied DBLegends references establish the desired visual direction. The repository's source policy prohibits automated DBLegends capture/scraping and AI ingestion of DBLegends page content/artwork. Respect that policy. New public character artwork still requires a lawful source and permission for underlying IP and public distribution. If unavailable, keep character-specific production stages explicitly blocked rather than publishing unauthorized or misleading output.

## Work completed in this branch

1. Added `.github/scripts/import_approved_scene.py`:
   - Offline-only local frame intake.
   - Requires consecutive frame names, 2–600 frames, same registered canvas, decodable PNG/WebP/JPEG, per-frame and aggregate size limits, and SHA-256 inventory.
   - Rejects remote paths, symlinks, missing/gapped frames, malformed images, mismatched canvas dimensions, and unapproved rights.
   - Requires human review, rights-holder permission, permission evidence, permitted public-distribution operations and underlying-IP clearance.
   - Creates the existing player's local frame directory and `player/scene.json` only after validation; refuses to overwrite an existing scene.
2. Added `.github/scripts/test_import_approved_scene.py` using abstract synthetic geometry only.
3. Replaced legacy `.github/scripts/record_play.py` with a fail-closed deprecation stub. It no longer launches a browser, navigates to DBLegends, captures frames or downloads content.
4. Updated `player/README.md` with the offline intake procedure.
5. Updated `.github/workflows/validate-profile-artwork.yml` to compile and test the importer and assert the deprecated capture command exits as disabled.
6. PR #30 is open as a draft; no character art or README layout is changed.

## Validation

- Workflow run `50215968070`: the first importer test step and existing browser smoke test completed successfully.
- Workflow run `50216073855`: follow-up run for the tightened implementation at commit `fe02ed405e9e0430c405f709edd13654d8a1ffe0`; full workflow was still in progress at checkpoint creation.
- Do not mark PR #30 as validated/merge-ready until run `50216073855` completes successfully and the PR head is rechecked.

## Remaining work and honest blockers

| Workstream | State | Exit condition |
|---|---|---|
| Audit and root-cause plan | Persisted in PR #29 | Merge/retain audit checkpoint |
| Offline player scene intake | Implemented; CI pending | Latest CI passes |
| Broly high-resolution source | Blocked; user has no master | A lawful, permission-cleared source becomes available |
| Broly anatomy rig | Not production-ready | Reviewed masks, pivots, hidden pixels and rest-pose QA |
| Broly true 3D pop-out | Concept only | Registered body layers plus front-frame mask passes visual review |
| Broly body/aura motion | Not production-ready | Independent tracks and approved loop |
| SSB Vegito final hero | Concept only | Lawful approved source, rig and custom aura |
| Eight-character Showcase | Existing concept | Individual readable art, motion and rights review |
| Developer Intelligence | Animated dashboard exists | Snapshot parity and fallback validation |
| Interactive player | Safe runtime exists; no real scene installed | Approved frames, manifest and browser playback tests |
| 98% visual acceptance | Not achieved | Human review, no critical veto defects and permission gate |

## Next actions

1. Confirm workflow run `50216073855` and fix any actual test failure.
2. Complete and merge PR #30 only after the latest CI passes.
3. Keep PR #29 audit documentation available; do not claim it changed profile visuals.
4. Continue source-independent code quality work without inventing artwork or bypassing provenance.
5. Resume Broly anatomy and character-specific animation only when an authorized high-quality asset source exists.
6. Apply the proven pipeline to Vegito and the eight supporting characters after their own source/provenance checks.
7. Final integration requires desktop/mobile QA, real player frames, verified data, provenance and owner approval.

## No-false-completion rule

A passing importer, a green workflow, a pushed commit, a concept GIF or a static silhouette is not a completed Broly/Vegito animation. Never claim the 98% target is achieved without documented human acceptance.
