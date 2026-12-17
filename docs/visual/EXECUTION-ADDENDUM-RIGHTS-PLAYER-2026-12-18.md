# Execution Addendum — Rights, Player and Release Blockers (2026-12-18)

This addendum supplements `EXECUTION-CHECKPOINT-2026-12-18-RECONCILED.md`. It records additional implementation evidence found on the separate branch `feat/legends-profile-final-rebuild`. These files are not assumed to be integrated into `feat/broly-visual-quality-gate-v1` until copied/reviewed deliberately.

## 1. Asset rights are a release blocker

The separate branch contains `data/asset-provenance.json` and `docs/LEGENDS_CHARACTER_READINESS.md`. The provenance manifest marks all nine current character assets as `rights_status: review_required`, with no permission evidence recorded. It also notes that animation scene paths in metadata are references only; the actual Spine scene/atlas/timeline files have not been verified as locally bundled.

Consequences:
- A public database page, game asset URL, or public repository copy is not permission to redistribute artwork or proprietary animation.
- Do not download/extract proprietary game archives or mirror original game animation assets into the public profile without authorization.
- Before release, obtain documented permission for each asset, use assets supplied/owned by the user with a clear right to use them, or replace them with original commissioned/fan artwork and original animation.
- Do not state that the profile uses official in-game animation unless the exact permitted source timeline is verified.

This is a genuine production blocker, not an optional legal note.

## 2. A companion player prototype already exists elsewhere

The separate branch `feat/legends-profile-final-rebuild` contains:
- `player/index.html`
- `player/player.js`
- `player/player.css`
- `docs/LEGENDS_ANIMATION_PLAYER_ARCHITECTURE.md`

The player implements Play/Pause, seek, loop, speed selection, keyboard shortcuts, same-origin frame validation and reduced-motion behavior. However, its `scene.json` is not present in the inspected file set, so it currently loads an empty/error state rather than a character animation. It is a useful existing prototype, not a completed feature.

Next player steps:
1. Port/review the player into the primary implementation branch after code review.
2. Define and validate the scene manifest contract.
3. Generate a real frame sequence from authorized/original assets.
4. Test Play/Pause, seek, speed, loop, keyboard and reduced-motion in a browser.
5. Link the player from README only after a real scene is available.

Do not add a decorative Play button to a GIF.

## 3. Additional current technical findings

- `validate_profile_assets.py` and `validate-profile-artwork.yml` were hardened on the primary implementation branch. The roster validator now permits any mix of eight unique ULTRA/LEGEND records rather than forcing four of each, matching the user's brief.
- The write-token live-profile workflow no longer has a `pull_request` trigger. PR validation is handled by the separate read-only workflow.
- The newest `Live profile cards` run was pending at the last inspection. The changes must not be called CI-verified until the run completes successfully.
- The implementation branch had 103 commits ahead and 5 behind main after the latest pushes. Recheck before sync; do not force-push or overwrite telemetry.
- PR #13 remains draft and unmerged. Keep it draft while rights, source, rig, body animation, visual QA and main synchronization are unresolved.

## 4. Revised stage ledger

| Workstream | Current status | Exit condition |
|---|---|---|
| Broly pose reference | Confirmed against supplied user reference | Exact DBL unit and permitted high-resolution source recorded |
| Broly art source | 320 × 400 pose-proof asset | Rights evidence + short edge ≥900 px + long edge ≥1400 px |
| Broly anatomy | No masks or pivots; rig schema shell only | Human-reviewed masks, pivots, z-order, rest-pose reconstruction |
| Broly pop-out | Concept silhouette overlay exists | Separate front/back anatomy with frame occlusion and no mask defects |
| Broly motion | Aura/particles move; body is effectively static | Independent source-grounded anatomy movement and seamless loop |
| Vegito hero | Concept exists; six rough image partitions are not a complete rig | Rights-cleared source, reviewed rig, body/aura tracks, visual approval |
| Eight-character roster | Concept exists; candidate selection only | Live data snapshot, documented selection rule, eight unique eligible units |
| Interactive player | Prototype exists on another branch; no scene manifest | Real authorized scene loaded and controls browser-tested |
| Data dashboard | Animated verified-data snapshot exists | Real values validated; interactive controls separate from README GIF |
| CI and security | Workflow/validator fixes pushed; newest run pending | Successful current run plus review of all remaining security findings |
| Release | PR #13 draft, not merged | Main synchronized, all gates passed, user approves rendered desktop/mobile profile |

## 5. No-drift instruction

The controlling creative target remains the user's original request. Do not spend another iteration merely thickening aura ribbons, increasing blur, changing card borders, or adding more random particles. The next visual work must address source quality, anatomy segmentation, body motion and true frame occlusion. If source permission or resolution cannot be resolved, retain a clearly labelled concept and report the blocker honestly.
