# Execution Checkpoint — Player Runtime Hardening
Date: 2026-12-18
Repository: MRaihan-XXL/MRaihan-XXL
Branch: `feat/player-runtime-hardening-2026-12-18`
Pull request: #17 (draft)
Baseline main at PR creation: `f37bd754c225d98a58bc7743d76ae695f2a8e993`

## User target remains locked
Do not change the requested final direction:
- SSB Vegito remains the primary hero.
- Broly is the first 2.5D half-body, anatomical frame-crossing benchmark.
- Hair/head/hand/fist/forearm/elbow/shoulder may cross the foreground frame only where the source anatomy supports it.
- Aura, lightning, impact, particles, body layers and frame planes are independently authored.
- Eight ULTRA/LEGEND supporting characters must be large, readable and individually animated.
- Data displays must animate real data. Play controls must control actual rendered frames.
- Dragon Ball Legends similarity target is aspirational until measured; never claim 98%/100% without side-by-side visual QA and approval.

## Completed in this stage
Four files changed on the feature branch:
1. `player/player.js`
   - Runtime checks scene object, allowed fields, title length, integer FPS, frame count and unique frame paths.
   - Restricts assets to local files under `player/frames/` (WebP/PNG/JPEG).
   - Rejects traversal segments, remote/data URLs, query/hash paths, malformed paths and unsupported file extensions.
   - Manifest size capped at 64 KB; frame count capped at 600; path length capped at 180 characters.
   - Replaces all-frame preload with an eight-image LRU cache.
   - Keeps keyboard controls, seek, loop, speed and reduced-motion behavior.
2. `player/scene.schema.json`
   - Aligns schema with the same path, uniqueness, count and length policy.
3. `player/README.md`
   - Documents local frame directory, safety limits, cache, controls and the no-fake-scene rule.
4. `.github/scripts/validate_player_contract.py`
   - Tests valid/invalid path patterns and static runtime invariants.

## Validation evidence and correction
- JavaScript syntax check passed on the first PR validation attempt.
- Python compilation passed.
- Asset provenance inventory passed and correctly reports 0/9 rights-cleared assets; this remains a release blocker, not a code failure.
- First player contract run failed because the original JSON Schema regex did not reject traversal in the first path segment. This was a real test finding.
- Second run exposed a second regex edge case: `frames//...` was accepted because the regex began checking after the required `frames/` prefix. The runtime's explicit segment check already rejects it; the schema and test contract needed to agree.
- Schema pattern was tightened again to reject a leading empty segment, repeated slashes and double-dot segments. Latest schema commit: `5e389d7125a041326a37777eb629f47df630205a`.
- Latest GitHub Actions run is still pending/queued at the time of this checkpoint. Do not mark player contract as passed until that run completes successfully.
- No browser-based visual/playback test has been run; there is still no `player/scene.json` or real frame sequence.

## Current progress
| Workstream | Status | Next exit condition |
|---|---|---|
| Audit and root-cause plan | PR #16 merged; audit persisted | Maintain current ledger |
| Player runtime safety | Implemented in PR #17 | Latest CI passes; browser tests later |
| Player real animation scene | Not installed | Approved frame sequence + manifest |
| Player hosting | Not enabled | Deployed smoke-tested player |
| Broly high-res master/provenance | Blocked | Authorized exact-pose master, short edge >=900 px and long edge >=1400 px |
| Broly anatomy rig/pop-out | Not production-ready | Reviewed masks/pivots and rear/body/front composite |
| Broly body/aura choreography | Not production-ready | Per-part motion and character-specific FX |
| SSB Vegito final hero | Concept only | Approved source, rig and aura review |
| Eight-character Showcase | Existing cards are too small/uniform | Current-tier selection and individual larger cards |
| Roster source rights | Blocked | Rights-cleared or user-owned assets |
| README final integration | Not started | Visual and responsive acceptance |

## Next actions
1. Confirm latest PR #17 Actions result; if the contract check fails, inspect logs, fix the cause, and rerun.
2. Add browser tests for scene loading, seek, playback, loop, speed, keyboard, reduced motion, missing frames, malformed manifests and path traversal.
3. Do not deploy or add a fake scene merely to make Play buttons appear active.
4. Resolve source rights and high-resolution Broly source before segmentation; existing 320x400 cutout is pose proof only.
5. Build and approve Broly still compositor before body motion.
6. Reuse the validated compositor architecture for Vegito, then the eight supporting units.
7. Recheck current official Rating Match tiers at roster-release time; seven Tier A plus a documented Tier B selection is the current snapshot-based plan, not a timeless ranking.
8. Update README only after actual visual outputs pass review.

## Release rule
No merge to `main` based solely on a successful syntax check or generated output. PR #17 remains draft until the latest CI passes. Character-art publication remains blocked until provenance is resolved. Final visual acceptance requires desktop/mobile screenshots, side-by-side reference comparison, no seams/halos, legible character identities, real anatomy crossings, loop continuity, performance review and user approval.
