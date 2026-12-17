# CI Evidence — Legends Profile Rebuild

Verified: 2026-12-18

## Workflow run
- Workflow: Live profile cards
- Run ID: 50182792181
- Run number: 330
- Branch: feat/legends-profile-final-rebuild
- Head SHA: 29278a5af007dc0ee39af919ee5f8389ec69b2c9
- Overall run: completed / success
- Render job: completed / success (job ID 154759786665)

## Completed steps confirmed
- Checkout and feature-branch sync
- Python setup
- Prepare DBL85-01U artwork
- Report-only asset provenance audit
- Install artwork-generator dependencies
- Build cinematic hero and Legends Showcase
- Validate generated SVG and Python
- Upload visual review artifacts
- Render live SVG cards
- Collect Developer Intelligence snapshot
- Commit generated visual assets on feature branch

## Review artifact
- Artifact name: legends-showcase-preview
- Artifact ID: 17174734242
- Size: 10,331,709 bytes
- SHA-256: 436cfd41366073cdd684475830bb08a72a7bf3e1910a91c55fbf68cc56214c19
- Expires: 2026-12-24T23:26:15Z

## What this proves
The existing automated build pipeline completed successfully for the feature-branch head above and produced a preview artifact. This confirms the current renderer/build/structural validation workflow is operational.

## What this does NOT prove
- It does not certify that the visual result matches the requested Dragon Ball Legends quality.
- It does not prove true skeletal or articulated character motion; existing renderer limitations remain documented.
- It does not clear copyright or redistribution rights for character assets. Provenance audit is report-only on development builds.
- It does not prove the new standalone player has been browser-tested with a real character frame sequence.
- It does not mean the final README/player deployment is complete or that main has been changed.

## Next engineering gates
1. Download and visually inspect the preview artifact at desktop and mobile display scale.
2. Inspect all hero/showcase animation frames and separate character-region motion from aura-region motion.
3. Close asset provenance/permission gate.
4. Build the authorized Vegito layer rig and connect the canonical timeline to the player.
