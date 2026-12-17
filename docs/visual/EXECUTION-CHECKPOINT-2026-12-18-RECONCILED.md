# Execution Checkpoint — Reconciled Repository State (2026-12-18)

Repository: `MRaihan-XXL/MRaihan-XXL`  
Primary implementation branch: `feat/broly-visual-quality-gate-v1`  
Current branch head inspected: `a8a6e4b235d951908bcea4240139c87f39b993fb`  
Current main head inspected: `0bebe9ed2ab71a01d2729cbe038bc36a491a838a`  
Existing implementation PR: [#13](https://github.com/MRaihan-XXL/MRaihan-XXL/pull/13)  
Audit-only planning PR: [#14](https://github.com/MRaihan-XXL/MRaihan-XXL/pull/14)

## User objective — scope lock

The final profile must remain focused on the requested Dragon Ball Legends visual direction:

- SSB Vegito remains the main profile identity.
- Broly is the first benchmark/prototype, using the supplied green/purple energy and forward-fist composition as visual guidance.
- Featured characters use upper/half-body framing, with selected genuine anatomy (hair/head/hand/fist/forearm/elbow/shoulder) crossing the frame through correct rear/body/front occlusion.
- Character body movement and aura movement are separate. Aura-only motion is not a completed character animation.
- Aura, lightning, impact and particles must be character-specific and reference-guided.
- The eight-character Showcase must use verified ULTRA and/or LEGEND units, larger readable cards and per-character visual treatment. The selection must be supported by a dated source snapshot and an explicit ranking/curation rule.
- Data animation must show real values. README media may autoplay; real Play/Pause controls must live in a companion HTML player, not be fake controls drawn on an image.
- No unrelated profile redesign. No claim of 98%/100% fidelity without comparative evidence and user review.

## Repository reconciliation

The earlier audit branch `feat/legends-visual-rebuild-roadmap` contains a documentation-only audit and PR #14. It is not the implementation branch.

The substantial implementation work is already in `feat/broly-visual-quality-gate-v1` and PR #13. Continue there to avoid duplicating or replacing existing work.

At the time of this checkpoint:
- Implementation branch head: `a8a6e4b235d951908bcea4240139c87f39b993fb`.
- Main head: `0bebe9ed2ab71a01d2729cbe038bc36a491a838a`.
- GitHub compare reports **98 commits ahead and 4 commits behind** main. This is a moving value; re-check before rebase/merge.
- PR #13 is open and draft, not merged. Its base SHA is older than current main, so branch synchronization is still required.
- PR #13 head checks inspected for the current head: `Live profile cards` and `Validate profile artwork` both completed successfully. These are configured CI checks, not visual sign-off.
- Do not merge PR #13 until the current main divergence, open engineering findings, source-resolution blocker and final visual review are resolved.

## Verified work already present on implementation branch

1. Broly pop-out concept GIF/poster and report are persisted. It is a concept, not production-approved.
2. Broly source currently used is `assets/characters/cut_730.webp`, 320 × 400 px. It is too small for the documented large-hero gate (short edge ≥900 px, long edge ≥1400 px).
3. Broly concept has aura pulse, lightning, particles and a broad silhouette overlay; body motion is none except a 1 px whole-cutout idle drift. No anatomical segmentation or body rig exists.
4. `assets/prototypes/broly/rig.json` is explicitly an unrigged schema shell with no parts or pivots.
5. SSB Vegito hero concept is persisted for DBL61-01U / character 554 using a 629 × 1353 px source. It has cyan aura, lightning, particles and 2 px whole-cutout drift; its pop-out is a broad upper-silhouette overlay, not anatomical segmentation. No skeletal body rig exists.
6. Eight supporting character roster concept GIF/poster/report is persisted. It currently uses four ULTRA and four LEGEND candidates. All eight artwork sources passed alpha checks, but all nine sources (including main Vegito) are below the production large-hero resolution threshold.
7. Existing structural/profile asset validation passed. It does not prove source fidelity, body animation, anatomical pop-out or final aesthetic quality.
8. Current README still describes the Vegito cutout as original still character art with animated aura ribbons. This accurately signals the remaining limitation; do not remove this qualification until the character itself genuinely moves.

## Live reference research recorded on 2026-12-18

The Dragon Ball Legends Database currently reports 722 characters in its character catalogue. Its help page distinguishes the canonical rarity labels: HERO, EXTREME, SPARKING, LEGEND and ULTRA. Preserve the source's canonical `LEGEND` label; do not silently convert it to `LR`.

Verified live character pages:
- SSB Vegito — DBL61-01U, character page `https://dblegends.net/character/554`; listed as ULTRA, RED.
- Broly: Fury — DBL95-02L, character page `https://dblegends.net/character/730`; source page is the exact current prototype unit.

The database's latest Rating Match tier-list article available during this checkpoint includes Broly: Fury (DBL95-02L) as GRN+ and SSB Vegito (DBL61-01U) as RED. This is evidence that current meta/ranking data exists, but it is not a complete eight-character ranking and must not be used to claim the existing eight are the objectively strongest.

Current roster policy:
- Keep the existing eight as a persisted **candidate** only.
- Recheck every candidate's current DBL page and rarity before release.
- Decide whether "best" means current Rating Match tier, usage/popularity, rarity, visual recognizability, or an editorial mix. If the data only supports an editorial mix, label it honestly as editorial picks.
- Save source URL, retrieval date, DBL ID, canonical rarity, element, rank/tier evidence (if available), source artwork checksum/dimensions and selection rationale per candidate.
- Do not change the roster solely to create a superficial 4+4 split.

## Current stage status

| Stage | Evidence | Status | Blocking work |
|---|---|---|---|
| 0. Audit and scope | Root-cause analysis, visual spec, execution checkpoints and this reconciliation | Recorded | Keep this as controlling scope; no drift |
| 1. Broly source intake | Exact pose candidate and SHA-256 recorded; 320 × 400 px | **Blocked** | Obtain permitted high-resolution exact-pose master; verify provenance/terms |
| 2. Broly segmentation and rig | Rig schema shell; no anatomy masks/pivots | **Not started** | Manually review layers, masks, pivots, occlusion and rest pose |
| 3. Broly layered pop-out | Concept GIF/poster exists | **Concept only** | Separate rear frame, body and foreground anatomy; contact shadow and clean masks |
| 4. Broly character animation | Aura/particles move; body does not | **Not started** | Rig-driven independent anatomy motion; reference-guided aura choreography |
| 5. SSB Vegito hero | Concept GIF/poster/report exists | **Concept only** | Higher-quality source, correct anatomical segmentation, body rig, per-part motion and aura |
| 6. Eight-character Showcase | Eight-card candidate roster and animation exist | **Concept only** | Live roster audit, selection rubric, larger cards and per-character motion/pop-out |
| 7. Data playback | Animated dashboard exists | **Partial** | Verify real values and add companion player with real Play/Pause |
| 8. QA and release | Two current PR-head CI checks passed | **Partial** | Security/validator findings, visual QA, mobile/desktop review, sync main, final approval |

## Immediate next actions — ordered

1. Keep all new work on `feat/broly-visual-quality-gate-v1`; do not overwrite main.
2. Reconcile current main commits carefully. The branch is 4 commits behind at this inspection, not 0. Preserve both telemetry and visual work; inspect the exact diff before merging/rebasing.
3. Inspect and fix the open P1 workflow token boundary: separate read-only PR validation from trusted publishing, and scope write permission to a trusted job only.
4. Fix validator false-pass cases: corrupt raster must fail; repository-path escape must fail; malformed report JSON must fail; animation frame/loop/static-fallback requirements must be explicit.
5. Resolve Broly source blocker. Current 320 × 400 cutout is pose-proof/compact-preview only. Do not upscale it as if it were a master.
6. Only after permitted high-resolution source is obtained, create manually reviewed anatomy masks, pivots, z-order and rest-pose proof.
7. Pass still-frame anatomical pop-out review before building body animation.
8. Implement and visually approve Broly body/aura motion, then apply the proven pipeline to Vegito and the roster.
9. Re-evaluate the eight candidates from a dated DBL snapshot and explicit ranking rubric.
10. Build a companion player for genuine Play/Pause; keep GitHub README-compatible autoplay media and static fallback.
11. Run automated QA and human visual review at desktop/mobile sizes.
12. Update PR #13 with accurate evidence; merge only after user-facing visual acceptance.

## Release gate

A green workflow, generated GIF, or successful push is not a release. Final acceptance requires:
- source provenance and resolution pass;
- clean anatomy masks/pivots and no invented hidden anatomy;
- real body movement independent from aura;
- frame crossing with clear rear/body/front depth;
- character-specific aura and timing;
- legible eight-character cards and verified roster data;
- data-driven animation and real playback controls in the companion player;
- no critical alpha, seam, crop, clipping, loop or responsive defects;
- final GitHub desktop/mobile inspection and user approval.

**Checkpoint conclusion:** substantial concepts and repository QA already exist, but the production character animation and anatomical 3D pop-out are still blocked by source quality and missing rig layers. The next correct action is source intake and rig preparation, not another cosmetic aura pass.
