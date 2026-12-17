# Project SANG PANGERAN — Current Review & Execution Checkpoint

Date: 2026-12-18
Repository: `MRaihan-XXL/MRaihan-XXL`
Working branch: `feat/broly-visual-quality-gate-v1`
Reviewed branch head before this checkpoint: `6d7bf3d417dd95a1a412d5ab45f664c313b8587d`
Main head observed: `0bebe9ed2ab71a01d2729cbe038bc36a491a838a`
PR: [#13](https://github.com/MRaihan-XXL/MRaihan-XXL/pull/13)
PR state: OPEN / DRAFT / NOT MERGED.

## Scope assurance

This is a documentation-only checkpoint. No application code, generator, workflow, README, configuration, character artwork, animation, or generated production asset was changed. The checkpoint records the current review state and the original visual target so the next stage does not drift.

## Non-negotiable creative direction

1. Preserve SSB Vegito DBL61-01U / character 554 as the primary profile identity and hero.
2. Use Broly: Fury DBL95-02L / character 730 as the first production prototype for proving the visual pipeline.
3. The final character treatment is an upper-body/half-body composition. The torso/body mass sits behind the frame; selected real foreground anatomy such as hair, head, hand/fist, forearm, elbow or shoulder crosses in front using separately reviewed masks and correct z-order.
4. The 3D out-of-bounds effect must be a genuine layered occlusion composition, not a single broad polygon, a top-half alpha mask, or an enlarged sticker.
5. Character identity, pose, anatomy, costume and signature aura must match the correct DB Legends unit. Do not invent hidden anatomy, use unrelated art, or claim official animation when the source is not verified.
6. The supplied Broly GIF references establish forward-fist composition and irregular green/purple energy/particle styling. They do not prove official frame timing or body animation.
7. Body movement, aura, lightning, particles and impact effects are independent animation layers. Whole-image drift or FX-only motion is not body animation.
8. After Broly passes the production gates, apply the validated approach to SSB Vegito and then the eight selected supporting ULTRA/LEGEND characters.
9. The eight supporting units must be selected from the live DB Legends character data using an explicit selection rule. Do not assume the current hard-coded IDs are objectively the best. Do not treat LEGEND and LR as interchangeable without source evidence.
10. Developer Intelligence visuals must animate only verified GitHub data. README GIFs may autoplay/loop; a real Play/Pause control belongs in a companion HTML player, not a fake control in an image.
11. Preserve a static fallback, responsive readability, reduced-motion support where the playback surface allows it, transparent backgrounds where appropriate, and reasonable file sizes.
12. 98–100% visual fidelity is an aspiration and acceptance target, not a claim to make without frame-by-frame reference comparison and user visual approval.

## Requirements traceability

No canonical `PRD.md` or approved equivalent requirements document was found in the current `main` tree or feature-branch tree. The existing `docs/visual/PROFILE-VISUAL-ROADMAP.md` contains the fixed creative direction, stage plan, accuracy policy and objective gates and is the current working specification. PRD compliance must remain **UNVERIFIABLE** until a canonical PRD is supplied or the roadmap is explicitly approved as the controlling requirements document.

## Git state at checkpoint

- Feature branch head before this checkpoint: `6d7bf3d417dd95a1a412d5ab45f664c313b8587d`.
- Main head: `0bebe9ed2ab71a01d2729cbe038bc36a491a838a`.
- Feature branch comparison: 97 commits ahead and 2 commits behind main.
- The two main-only commits are scheduled telemetry/developer-intelligence refreshes:
  - `284d1fefdb39bb51af1c7a9a11867a5034565fd8`
  - `0bebe9ed2ab71a01d2729cbe038bc36a491a838a`
- Their changed files are generated telemetry visuals and `generated/snapshot.json`; no product renderer, security workflow or feature implementation file was changed by those two commits.
- PR #13 remains open, draft, and unmerged.
- Latest PR-head workflows for `6d7bf3d417dd95a1a412d5ab45f664c313b8587d` completed successfully:
  - Live profile cards run 50093301747.
  - Validate profile artwork run 50093301785.
- A green result only proves the configured checks passed. It does not close the known false-pass/security/visual-acceptance findings.

## Review findings that remain open

### P1 — Pull-request token boundary
`.github/workflows/live-profile.yml` grants workflow-level `contents: write`, runs on `pull_request`, and passes `GITHUB_TOKEN` into PR-controlled Python scripts. Split read-only PR validation from trusted publishing and grant write only to a narrowly scoped trusted job.

### P2 — Corrupt raster false PASS
`.github/scripts/validate_profile_assets.py` catches Pillow read failures as `not-raster` without making overall validation fail. Fail closed for corrupt or mislabeled raster assets.

### P2 — Repository path escape silently skipped
The same validator ignores local references resolving outside repository root. Such references must fail validation.

### P2 — Incomplete animation contract
The validator does not enforce all required artifact paths, valid frame counts/durations, meaningful per-frame movement, loop continuity, static fallback, or reduced-motion/playback behavior. Add a canonical manifest and deterministic checks.

### P2 — Non-anatomical pop-out and no body rig
Broly uses a broad hand-authored silhouette mask; roster cards use a top-56%-alpha mask; Vegito uses a broad upper-silhouette mask. No reviewed anatomical masks/pivots or body rig are present. These must not be called production 2.5D anatomy or articulated animation.

### P2 — Body animation absent
Broly/Vegito concepts use minimal whole-cutout drift; roster characters are static while aura/particles move. Implement separate, reviewed body-part animation only after the source/segmentation/rig gates pass.

### P2 — Vegito GIF persistence mismatch
The renderer creates the concept GIF, but the workflow persists the poster and JSON report, not the GIF in the durable preview directory. Persist the GIF or explicitly mark it artifact-only.

### P2 — Stage status stale
`assets/prototypes/broly/STAGE-STATUS.json` records old branch heads, old ahead/behind counts, and mixed pending/PASS states. Keep a single current checkpoint and append historical records separately.

### P2 — Source selection is not robust
The Broly source preparation selects the first existing candidate before verifying it can be decoded and meets the declared source gate. Validate each candidate before selection and record rejected candidates.

### P2 — SSB report JSON needs parser verification
The Vegito report writer has a suspicious escaped-newline expression; add JSON parse validation to the workflow and verify the generated report with `python -m json.tool`.

### P3 — Audit Markdown table width mismatch
`.github/scripts/audit_showcase_artwork.py` emits seven cells per row against a six-column header.

### P3 — Actions not pinned to immutable commit SHAs
Pin external Actions to reviewed full commit SHAs and add a policy check.

## Current stage progress

| Stage | Current evidence | Remaining gate |
|---|---|---|
| 0. Audit/specification | Roadmap, source intake, root-cause review and engineering review saved | Approve canonical PRD / working specification |
| 1. Broly source and rig | Pose confirmed; source cutout 320×400; source checksum and annotation template saved | Obtain permitted high-resolution exact-pose master; reviewed anatomical masks, pivots, rest-pose reconstruction and rig |
| 2. Broly pop-out and motion | Concept GIF/poster persisted; aura/particles move | True separate anatomy masks, rear/front frame occlusion, body-part motion, authentic/reference-guided FX and loop QA |
| 3. SSB Vegito | Hero poster/report and cyan FX concept exist | Validate six-part rough partition, source, pivots, hidden pixels, body motion, aura and durable GIF |
| 4. Legends Showcase | Eight-card GIF/poster/report integrated; 4 ULTRA + 4 LEGEND invariant passes | Recheck live database, explicit best-character ranking, larger cards, per-unit anatomy/pop-out/body motion |
| 5. Developer Intelligence | Data dashboard animation exists | Accessible companion player with working Play/Pause; verify data-driven animation and reduced-motion alternative |
| 6. Integration QA | Current configured validators pass | Fix validator false-pass paths; desktop/mobile GitHub rendering; accessibility, file budget, static fallback and final user visual approval |
| 7. Release | Draft PR exists; no merge | Close P1/P2 findings, sync main, final approval, then merge |

## Immediate next sequence — no implementation before review gates

1. Reconcile the two main-only telemetry commits without overwriting newer generated telemetry.
2. Resolve the canonical PRD/working-specification authority.
3. Close the P1 workflow token exposure and P2 validator false-pass findings.
4. Correct the stage checkpoint schema and current branch metadata.
5. Acquire and verify Broly's permitted high-resolution exact-pose source.
6. Produce manually reviewed anatomical segmentation, pivots, z-order and rest-pose proof.
7. Pass Broly's still-frame pop-out review before implementing body/aura animation.
8. Port the proven process to Vegito, then to the eight supporting characters.
9. Add actual playback controls for the data/character demo in a companion player and keep README fallback assets.
10. Run visual QA on GitHub desktop/mobile and obtain user approval before merge.

## Reproducible commands

```bash
git fetch origin
git switch feat/broly-visual-quality-gate-v1
git status --short
git rev-parse HEAD
git rev-parse origin/main
git rev-list --left-right --count origin/main...HEAD
git diff --check origin/main...HEAD
```

For the current expected branch relationship before synchronization, the left/right count should report 2 main-only commits and 97 feature-only commits. Re-check after any push or rebase; do not assume these counts remain current.

## Explicit no-change record

This checkpoint adds documentation only. It does not fix or alter any implementation finding. Do not describe the project as production-ready, do not merge PR #13, and do not advance to character animation production until the source, security, validator and anatomy gates above are satisfied.
