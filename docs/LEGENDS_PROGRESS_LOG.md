# Legends Profile Rebuild — Progress Log

Updated: 2026-12-18

## Locked end goal
Keep the original target: ULTRA SSGSS Vegito hero with selective anatomy crossing a premium frame (real 3D pop-out/occlusion), independently animated character and aura, plus eight large ULTRA/LEGEND showcase cards with character-specific motion and aura. Preserve existing developer identity, metrics, project spotlight, Developer Intelligence, and telemetry. Do not merge into main before visual review and approval.

## Branch safety
- Work branch: feat/legends-profile-final-rebuild
- Main baseline: 0bebe9ed2ab71a01d2729cbe038bc36a491a838a
- Work branch baseline before this update: 4d989de7582593589389d10aa2fa6d7a5a51e866
- Main must remain unchanged until final approval.

## Completed and saved
- Stage 0: goal lock, baseline and isolated feature branch.
- Stage 1 (partial): repository renderer and asset audit; provenance manifest and validator; release blocker for unresolved rights.
- Stage 2 (specification): visual direction, hero layer/occlusion concept, showcase layout and acceptance criteria.
- Stage 3–4 (architecture): scene/timeline contract and browser-player architecture.
- Stage 4 (infrastructure increment): standalone accessible frame-sequence player in `player/` with Play/Pause, seek, loop, speed, keyboard stepping, reduced-motion handling, same-origin asset guard and no autoplay.
- Progress log and implementation contract are saved in this repository.

## Remaining work to final
1. Stage 1 closeout: inspect all existing GIFs frame-by-frame; verify actual local source layers/timelines; obtain asset-specific permission evidence or replace assets with authorized originals/commissioned/user-supplied assets.
2. Stage 2 closeout: inspect the original Broly reference images at full resolution and produce a reviewed visual benchmark. If the originals are not attached to this work session, request re-upload rather than claiming review.
3. Stage 3: build the Vegito layered hero prototype from authorized layered art; create semantic masks, pivots, hidden-pixel repairs, depth ordering, front/rear frame occlusion, contact shadows and rim light; validate anatomy crossing the frame.
4. Stage 4: connect canonical renderer output to player; test actual character-region motion independently from aura motion. Generate README GIF/WebP from the same timeline.
5. Stage 5: select/verify eight ULTRA/LEGEND units against reliable current game data; build larger responsive cards and individual character rigs/aura treatments.
6. Stage 6: run schema, renderer, visual, alpha, motion, responsive, accessibility and strict-provenance checks; review contact sheets and rendered GitHub README at actual display scale.
7. Stage 7: deploy via GitHub Pages/player hosting, update README embeds, preserve developer content, obtain user approval, then merge.

## Honest current status
- Player source code is committed as infrastructure, not a completed character animation.
- No authorized Vegito/Broly layered art pack has been verified.
- Existing character art provenance is unresolved; strict public release remains blocked.
- No final visual prototype, eight-card animated showcase, player deployment, or main-branch merge is complete.
- Do not report CI as passed unless a real workflow run and its jobs are inspected.

## Reconciled GitHub state — 2026-12-18

A later repository inspection corrected the earlier branch assumptions:

- PR #13 (SSB hero, animated roster and Broly concept) was **merged** into `main` on 2026-12-17 23:34:52 UTC. It is not still an open draft.
- PR #14 (audit/roadmap) was also **merged** into `main` on 2026-12-17 23:32:05 UTC.
- The main branch has since advanced to a newer commit than the original audit baseline. Re-check the current head before any further synchronization.
- The merged README now shows SSB Vegito as the main identity, the eight supporting characters, a Broly study, Developer Intelligence and the existing developer sections. The README explicitly describes Vegito as still character artwork with animated aura; this is an honest concept disclosure, not proof of body animation.
- The Broly report still records a 320×400 source, no anatomical segmentation and no body motion beyond a tiny whole-cutout drift. `rig.json` remains an unrigged schema shell.
- The Vegito report still records a 629×1353 cutout, cyan aura and a 2px whole-cutout drift; it is not an anatomical rig.
- The eight-card roster remains an editorial candidate set, not a reproducible live PvP top-eight ranking. Do not claim otherwise.
- The main branch's latest Live profile cards and Validate profile artwork workflows were observed running; do not record them as passed until their final conclusions are checked.

## Preserved player/provenance work on this branch

A new branch `feat/profile-release-readiness-player-v1` was created directly from the current `main` and now contains 13 files ported from the earlier rebuild work:
- asset provenance manifest and report/strict validator;
- full visual specification, asset audit, character readiness matrix, rebuild plan, CI evidence, animation/player architecture and progress log;
- standalone accessible player HTML/CSS/JS and usage guide.

This branch is currently 13 commits ahead and 0 behind the main head used at creation. It intentionally does not add a scene manifest: without an approved source and actual generated frame sequence, a playable scene must not be faked. It also does not modify README or claim the player is live.

## Updated stage truth

| Stage | Current state |
|---|---|
| 0 — goal lock and audit | Saved; PR #14 merged |
| 1 — visual/source/rights audit | Audit saved; asset-specific permission remains unresolved |
| 2 — visual specification | Saved; Broly and Vegito visual target remains unchanged |
| 3 — Broly anatomical rig | Not complete; source too small and no reviewed masks/pivots |
| 4 — Vegito articulated hero | Concept only; six broad partitions are not a full rig |
| 5 — eight-character Showcase | Existing animated aura concept; not eight articulated characters and not a verified competitive top eight |
| 6 — player | Accessible player code preserved on this branch; no approved scene/frame sequence yet |
| 7 — final visual QA and release | Not complete; require source clearance, real motion, visual review and desktop/mobile checks |

## Next actions, without changing the creative target

1. Keep `main` stable; review the new readiness/player branch as a separate draft PR.
2. Confirm permission for each existing third-party character asset or replace it with authorized/user-supplied/commissioned original artwork.
3. Obtain high-resolution Broly and Vegito source masters that can legally be used. Never upscale the 320×400 Broly cutout and present it as a master.
4. Segment and manually review anatomy masks, pivots, hidden-pixel repairs and z-order; prove still-frame pop-out first.
5. Implement independent body and aura tracks and export one canonical frame sequence for both README preview and the player.
6. Apply the validated rig pipeline to the eight cards; verify roster ranking/selection from a dated data snapshot and explicit rule.
7. Run CI, inspect contact sheets and browser-test the player; then obtain user visual approval before changing the main profile presentation again.

**Do not mark the profile complete based on merged PRs or green structural CI alone. The target is the rendered final GitHub profile, not the number of commits.**

## Current roster evidence — official Rating Match season (2026-12-18)

A dated snapshot is now saved at `data/roster-ranking-snapshot-2026-12-18.json`, using the official Dragon Ball Legends Database tier update dated 2026-12-16 (season window through 2026-12-23).

The eight currently displayed supporters are all valid ULTRA/LEGEND records, but they are **not** the current eight strongest by official usage tier:
- Tier A: SSB Gogeta (DBL54-05U), Legendary Super Saiyan Broly (DBL51-03U).
- Tier B: Super Saiyan Goku (DBL85-01U).
- Tier C: UI Sign Goku (DBL66-04U), Broly: Fury (DBL95-02L), SSGSS Vegeta (DBL100-01L), Super Vegito (DBL92-01L).
- Featured (not usage-ranked): Majin Vegeta (DBL102-02L).
- Main hero SSB Vegito (DBL61-01U) is Tier C in the same snapshot.

The official source says usage tiers use the previous two seasons and update once per season. It explicitly says Featured placement is not based on usage rates. Therefore, the roster cannot honestly be labelled “the best eight” from this source alone. A new roster should be curated from current Tier A/B eligible ULTRA/LEGEND characters using a clear rule; the existing eight remain visual candidates until that curation is complete. Source: https://www.dblegends.net/news/5906.

## CI and ranking update — 2026-12-18

- The read-only `Validate profile artwork` workflow passed on commit `f4b1a992c24b66e9da115dade37feaf751993dde` (run 50184867498). Confirmed passing steps: Python compilation, asset-provenance inventory, player JavaScript syntax, player contract, artwork generation, SVG/showcase invariants and GIF structure.
- This is structural CI evidence only. It does not approve the aesthetics, prove anatomical body animation, clear copyright permissions or provide a real player scene.
- A new workflow run is queued for the latest commit containing the official Rating Match roster snapshot. Check that run before treating the latest branch head as green.
- The official current tier audit is stored in `data/roster-ranking-snapshot-2026-12-18.json`; it proves the existing roster is not the top eight by official usage tiers. Do not silently call it top eight.

The same roster snapshot also stores the full eligible pool from the current official usage tiers: seven ULTRA/LEGEND candidates in Tier A and fifteen in Tier B. The official source groups units by tier but does not publish an ordering within each tier. Therefore, a defensible “top eight” can begin with the seven Tier A units, while the eighth requires a declared secondary selection rule rather than an invented rank.
