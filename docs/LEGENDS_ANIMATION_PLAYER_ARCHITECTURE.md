# Stage 3–4 Technical Implementation Plan

**Status:** design only; no production animation/player code has been released.  
**Depends on:** authorized artwork and an approved Vegito layer pack.

## Proposed scene data contract

A character scene is a JSON document with:
- `schema_version`
- `character_id`, `display_name`, `rarity`
- `canvas` width/height and reference scale
- `assets` mapping semantic layer names to local transparent images
- `parts` with parent, pivot, anchor, z-index, bounding box and mask path
- `tracks` with time, transform keyframes, easing and loop behavior
- `occlusion` definitions for rear frame, front frame and pop-out anatomy
- `aura_layers` with palette, depth, masks, motion tracks and blend behavior
- `provenance` with source, owner, permission evidence and allowed distribution

Example semantic parts for the hero (actual parts depend on the supplied source artwork):
- torso_base
- neck
- head_base
- hair_back
- hair_front_popout
- shoulder_near
- arm_near_upper
- forearm_near
- hand_near_popout
- arm_far
- clothing_front
- aura_back
- aura_mid
- aura_front

Do not create a part where the source image cannot support a clean mask and hidden-pixel reconstruction.

## Renderer responsibilities

- Parse and validate scene JSON.
- Resolve local asset paths only.
- Render deterministic frames at a fixed frame rate.
- Apply transforms around authored pivots.
- Respect parent-child hierarchy and z-order.
- Composite rear frame, body, front frame and foreground pop-out parts in a deterministic order.
- Render character, aura and particle passes separately for QA.
- Export contact sheets, transparent PNG frames and GIF/WebP previews.
- Export a manifest consumed by the browser player.

## Browser player responsibilities

- Load the generated local frame sequence or sprite atlas.
- Implement Play/Pause, seek, loop, speed selection and keyboard shortcuts.
- Respect prefers-reduced-motion and expose a static poster.
- Avoid autoplay audio.
- Provide accessible labels and focus indicators.
- Never claim interactivity when only a GIF is embedded.

## Build and test gates

1. Schema tests: invalid paths, missing parts, duplicate IDs, invalid parent graph and out-of-bounds pivots fail.
2. Render tests: deterministic frame hashes for fixed inputs.
3. Alpha tests: no holes at authored overlap zones; transparent canvas preserved.
4. Motion tests: at least one character-region track and one aura-region track are independently non-static for an animated character.
5. Player tests: Play/Pause, seek, speed and loop state work with keyboard and pointer.
6. Visual review: contact sheet and desktop/mobile captures approved by a human.
7. Release tests: strict provenance gate passes before publishing any character asset.

## Current blocker

No user confirmation or documentary evidence has yet cleared the existing third-party artwork for redistribution. Do not build the public hero from those files until that issue is resolved. The renderer/player architecture can be implemented against original test geometry or user-supplied authorized artwork without embedding third-party game art.
