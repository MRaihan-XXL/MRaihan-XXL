# Character rig layer contract

The showcase renderer supports true part-by-part motion only when a character has a verified rig folder at assets/characters/rigs/<character-id>/.

## Required structure

    assets/characters/rigs/748/
      rig.json
      head.webp
      torso.webp
      upper-arm-left.webp
      forearm-left.webp
      hand-left.webp
      upper-arm-right.webp
      forearm-right.webp
      hand-right.webp
      upper-leg-left.webp
      lower-leg-left.webp
      upper-leg-right.webp
      lower-leg-right.webp

Every layer must be a transparent PNG/WebP exported from the same registered canvas as the source cutout. Hidden pixels under joints should be reconstructed so rotation does not expose holes. Do not split a flattened image with rough rectangles or crop through a joint.

## Manifest format

Coordinates use the original character cutout canvas (296 × 294 in the current renderer). position is the layer's top-left; size is its rendered width and height; pivot is the joint anchor in the same canvas coordinate system.

Example schema only — these coordinates are not actual character masks:

    {
      "canvas": [296, 294],
      "parts": [
        {
          "name": "torso",
          "asset": "assets/characters/rigs/748/torso.webp",
          "position": [74, 72],
          "size": [148, 132],
          "pivot": [148, 112],
          "motion": {
            "axis": "rotate",
            "values": "-0.8 0 0;0.8 0 0;-0.8 0 0",
            "duration": "5.8s",
            "begin": "-0.4s"
          }
        }
      ]
    }

The example geometry must not be copied onto another character. Use only manually verified segmentation and pivots. Motion should be subtle and pose-preserving.

## QA before adding a rig

- Confirm every part has transparent alpha and the original registration.
- Reconstruct hidden shoulder, elbow, wrist, hip, knee, and ankle regions.
- Check the assembled still pose against the untouched source image.
- Animate one joint at a time and inspect for gaps, detached limbs, or rubbery deformation.
- Keep the full original cutout as a fallback.
- Test the final SVG in GitHub's rendered README, not only a local browser.

Until a verified manifest exists, the renderer deliberately uses an intact source cutout with 2.5D depth and aura motion. This is preferable to fake anatomical animation that damages the artwork.
