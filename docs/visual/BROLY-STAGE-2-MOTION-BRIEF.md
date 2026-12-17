# Broly prototype — Stage 2 visual reference and motion brief

Status: reference mapping prepared; production animation blocked by approved high-resolution master and reviewed rig.

## Reference identity
- Character: Broly: Fury, LEGEND, DBL95-02L, character ID 730.
- Official character page: https://dble.bn-ent.net/news/en/character/7262/
- Official embedded introduction video: https://www.youtube-nocookie.com/embed/iaCCJK-lgpg
- Official wallpaper-gift announcement: https://dble.bn-ent.net/news/en/other/7324/

## Verified character progression
The official Bandai Namco page describes two transformations:
1. Base Broly: Fury → first Autocounter → Super Saiyan Broly.
2. Super Saiyan Broly → second Autocounter → Super Saiyan Broly: Full Power.

The page also identifies the Full Power form's Guard Action. These are factual reference points for identity and form continuity; they are not a substitute for a frame-by-frame animation capture.

## Visual target from the project brief
- Upper-body cinematic portrait.
- Forward fist/hand, hair and selected shoulder/arm silhouettes break the frame.
- Green/purple energy character remains recognizable; effects must not obscure face, fist silhouette or costume details.
- Separate body, aura, lightning, particles, impact flash and contact shadow.
- 24 fps target, 2.4-second loop, with a reduced-motion still fallback.
- The loop must be authored as reference-guided motion, not represented as extracted original game animation.

## Proposed 2.4-second motion timing (design proposal, not source footage timing)
| Time | Body | Aura / FX | QA focus |
|---|---|---|---|
| 0.0–0.4s | Hold strong forward-fist pose; subtle breathing | Aura begins low-intensity pulse | Preserve face and hand silhouette |
| 0.4–0.9s | Small shoulder/torso anticipation | Green energy rises behind torso | No joint seams |
| 0.9–1.3s | Controlled forward depth accent, no limb bending until rig-approved | Purple edge accents and restrained lightning | Fist crosses front frame cleanly |
| 1.3–1.8s | Settle into hero pose | Aura peaks, particles travel outward | No frame clipping / no flicker |
| 1.8–2.4s | Ease back to exact start pose | Aura and particles return to loop phase | First/last frame continuity |

## Non-negotiable gates
1. Obtain an approved higher-resolution exact-pose master or a permitted original 3D/2D source.
2. Trace and review anatomical masks; no rectangle-based joint cuts.
3. Record pivots and z-order from the source pose.
4. Reconstruct hidden joints and compare the assembled still with the master.
5. Prove hair and fist foreground occlusion in a static composition before animation.
6. Render contact sheets and inspect every frame, especially loop seam and silhouette intersections.
7. Check reduced-motion, mobile crop, file size and README rendering.

## Source and rights handling
- The official Bandai Namco pages are preferred for identity, transformation sequence and visual reference.
- The official wallpaper page offers wallpapers/icons for personal wallpaper use; do not assume it grants permission to extract a character cutout or redistribute modified assets.
- Do not use unverified third-party asset packs as production sources. Verify package provenance, terms and exact contents first.
- Any animation authored without the original licensed animation source must be labelled “reference-guided reconstruction,” not “original DB Legends animation.”
