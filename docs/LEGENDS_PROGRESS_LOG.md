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
