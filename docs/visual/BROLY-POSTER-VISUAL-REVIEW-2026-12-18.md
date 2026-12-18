# Broly Concept Poster — Visual QA Review (2026-12-18)

Reviewed artifacts on `main`:
- `assets/prototypes/broly/preview/broly-popout-concept-poster.png`
- `assets/prototypes/broly/preview/broly-web-showcase-poster.png`
- `assets/prototypes/broly/preview/broly-popout-concept.gif`
- `assets/prototypes/broly/preview/broly-web-showcase.gif`

This is a visual review of the current concept outputs, not a claim of official-game equivalence or final approval.

## Findings, causes and fixes

### 1. The character reads too small inside the card
- Evidence: the web-showcase poster reserves a large left text column and places the character in a relatively narrow card; the character occupies only part of the available vertical canvas.
- Cause: composition is designed as a branded editorial poster rather than a character-first hero/card.
- Impact: the character does not dominate the profile and facial/anatomical detail is lost at README scale.
- Primary fix: make the character card the dominant visual region; reduce header/footer copy, enlarge the half-body crop, and align the crop around face + forward fist.
- Validation: character silhouette should occupy at least 72% of card height at desktop size without clipping important anatomy; face and fist remain legible at 100% zoom.

### 2. The aura reads as thin decorative orbit lines
- Evidence: the poster shows sparse green/purple contour arcs and small particles around the cutout.
- Cause: the effect treatment relies on broad vector paths and low-density accents rather than a layered energy volume.
- Impact: the energy does not feel attached to the character or like a powerful DB Legends-style aura.
- Primary fix: create separate backlight, irregular flame tongues, turbulent inner glow, energy wisps, foreground sparks and directional lightning; anchor emission origins to the character silhouette and keep face/hand safe zones clear.
- Validation: aura remains visibly dimensional at thumbnail scale, has distinct near/far layers, and does not obscure face, fist or silhouette.

### 3. The frame crossing is visible but not anatomically convincing
- Evidence: the flattened cutout overlaps the card border, but no independently segmented hair/hand/forearm layers are visible.
- Cause: the concept uses a broad silhouette/whole-cutout overlay; `assets/prototypes/broly/rig.json` has no parts, pivots or source master.
- Impact: it resembles a sticker placed over a card rather than body parts physically breaking the frame.
- Primary fix: once a permitted high-resolution master exists, segment hair, head, forward fist, near forearm, far arm, torso, waist, lower body and legs; put the torso behind the foreground frame and selected anatomy in front.
- Validation: at least two source-supported anatomical crossings (hair and forward fist/forearm), clean alpha edges, no doubled contours, correct occlusion at every intersection.

### 4. The current source is visibly soft when enlarged
- Evidence: the production status records `cut_730.webp` at 320 × 400 px.
- Cause: a small flattened cutout is being used for a large presentation concept.
- Impact: edges and linework cannot sustain a large profile hero.
- Primary fix: obtain an exact-pose source with short edge ≥900 px and long edge ≥1400 px, plus documented permission for processing, modification, display and repository distribution.
- Validation: source-resolution gate and provenance review pass before segmentation or hero use.

### 5. The composition is not yet the requested half-body portrait
- Evidence: the current poster exposes most of the lower-body silhouette and leaves substantial unused card space below.
- Cause: existing pose-proof art is fitted as a whole cutout, not rebuilt around a torso-first portrait.
- Impact: the frame-break effect is diluted and the visual hierarchy is weaker.
- Primary fix: use a half-body crop only if the source supports it; retain torso inside the frame and let the hair/head/fist/forearm cross the border. Do not fabricate missing anatomy from the low-resolution cutout.
- Validation: clear torso occlusion, purposeful anatomy crossings, balanced card composition.

### 6. No proof of independent body animation
- Evidence: asset metadata describes Broly concept motion as 1 px whole-cutout drift; no anatomical masks or pivots exist.
- Cause: no approved rig and no production frame sequence.
- Impact: the character itself does not perform articulated motion.
- Primary fix: create and approve the still rig first, then animate restrained head/shoulder/arm movement separately from aura/lightning.
- Validation: frame-by-frame comparison shows independent motion without joint gaps, stretching, detached parts or pose drift.

## Acceptance verdict

- Character identity/pose reference: **PASS for concept identification**
- Aura presence: **PARTIAL**
- Aura quality / character-specific energy: **FAIL for final acceptance**
- Out-of-bounds silhouette concept: **PARTIAL**
- Anatomical 3D pop-out: **FAIL**
- Half-body composition: **FAIL**
- Independent body animation: **FAIL**
- Production source resolution and rights: **BLOCKED**
- 98/100 visual acceptance: **NOT ACHIEVED**

## Required next move

Do not spend another iteration only adding more thin aura paths or glow. The highest-leverage dependency is the approved high-resolution exact-pose source. In parallel, refine the renderer on an original test subject so the card depth, frame occlusion, layered aura and animation timing can be validated without misrepresenting an unapproved DB-derived asset.
