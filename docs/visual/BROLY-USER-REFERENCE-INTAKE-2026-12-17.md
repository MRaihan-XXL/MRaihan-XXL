# Broly User Reference Intake — 2026-12-17

Branch: `feat/broly-visual-quality-gate-v1`
Scope: inspect two user-supplied animated GIF references and reconcile current repository state. No application code, workflow, README, configuration, or visual asset changed.

## User-supplied references inspected

| Reference | Canvas | Frames | Frame duration | Loop | Visual content |
|---|---:|---:|---:|---|---|
| `broly_aura_motion_reference.gif` | 420×415 | 9 | 180 ms | infinite | Broly forward-fist pose, irregular green and purple energy strokes/particles; character silhouette is nearly static across sampled frames |
| `Broly’s Swirling Energy Aura Animation.gif` | 443×443 | 8 | 140 ms | infinite | Same forward-fist pose, green/purple energy strokes, with gold/yellow impact burst under the character; body remains nearly static |

Both files are RGBA GIFs. Their frame durations imply approximate loop durations of 1.62 s and 1.12 s respectively.

## What these references establish

- They establish the desired forward-fist composition and the visual direction for irregular green/purple aura energy.
- The second reference adds an impact/explosion accent beneath the character.
- They are useful as visual targets for color, silhouette, FX placement, and broad composition.
- They do not establish a body-motion rig, independently moving anatomy, authentic in-game animation timing, or a frame-accurate Dragon Ball Legends source sequence.
- The references are small (420–443 px canvas) and should not be treated as production-resolution masters.

## Required production interpretation

1. Preserve the exact character artwork and pose; do not invent anatomy or redraw character features.
2. Separate the artwork into reviewed anatomical masks only when a suitable source and permitted-use basis are available.
3. Animate aura strands, particles, lightning, and impact FX on independent layers with irregular, character-specific movement.
4. For the 3D pop-out effect, keep the torso/body mass behind the front frame while reviewed foreground parts (e.g. hair and forward fist/hand) cross in front. Use explicit rear-frame, front-frame, mask, and z-order layers.
5. Do not describe whole-image drift or broad silhouette overlap as skeletal/body animation or completed anatomical pop-out.
6. Compare against official DB Legends footage/art only where the reference is lawfully accessible; label reconstructions as reference-guided unless exact source animation is verified.

## Repository state reconciliation at intake

- Latest GitHub compare: `feat/broly-visual-quality-gate-v1` is 95 commits ahead of `main`, 0 behind.
- `assets/prototypes/broly/STAGE-STATUS.json` still records 53 commits ahead in its integration section. This is stale and must not be used as the current branch count.
- PR #13 remains open, draft, and unmerged.
- `PRD.md` is absent at the inspected branch path (404); PRD compliance remains unverified.
- Existing stage metadata confirms the Broly source is 320×400, fails the large-hero threshold, and has no completed anatomical masks/pivots/rig.
- Existing Stage 1 read-only investigation remains the source-readiness baseline: `docs/visual/STAGE-1-READONLY-SOURCE-INVESTIGATION-2026-12-17.md`.

## Next gates

- G1: establish canonical PRD and measurable acceptance matrix.
- G2: obtain and verify lawful, high-resolution exact-pose source art and animation references.
- G3: complete source-readiness matrix for Broly, SSB Vegito, and the eight roster candidates.
- G4: review anatomical segmentation, pivots, occlusion and rest-pose reconstruction before any motion implementation.
- G5: implement/test character-specific aura, body motion, 3D pop-out and accessible playback controls only after source and requirements gates pass.

## Scope assurance

This checkpoint records user reference metadata and repository-state reconciliation only. No code, workflow, README, configuration, or visual asset was modified.
