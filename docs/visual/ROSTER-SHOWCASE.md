# Eight-character Legends roster showcase

The profile README now integrates the eight-character showcase on `main`. SSB Vegito (ULTRA DBL61-01U / character 554) remains the separate main hero; the supporting roster contains four ULTRA and four LEGEND units.

## Current implementation

- `.github/scripts/make_showcase.py` generates `generated/character-showcase.svg`.
- Each character has an individual aura profile, color pair, cadence, lightning treatment and particle placement.
- Transparent character cutouts are retained at native scale or downscaled; the renderer does not upscale compact sources as if they were high-resolution masters.
- The open-frame card uses a controlled silhouette crossing. Without a reviewed per-character rig manifest, body art remains a source cutout with restrained whole-cutout motion; this is not anatomical skeletal animation.
- `assets/character-showcase-animated.gif` is the primary README roster visual, rendered from the same canonical character data with character-specific aura choreography and silhouette pop-out. `generated/character-showcase.svg` is the layered vector showcase source used for structural and motion QA.

## Roster integrity

The canonical source is `data/characters.json`. The asset validator cross-checks the eight showcase report records against the canonical support roster, confirms the separate Vegito hero, allowed ULTRA/LEGEND rarity values, unique DBL IDs and artwork-path existence.

The current roster is an editorial selection of eligible ULTRA/LEGEND units, not a claim that these are the eight highest-ranked current PvP units. A future ranking claim requires a dated live source snapshot and a documented selection metric.

## Production limitations

Artwork publication rights remain subject to the underlying source terms. Attribution or a public asset URL alone does not establish permission for redistribution. Compact source art is suitable for card-scale display but does not qualify as a large hero master. A 98/100 human visual score requires the documented comparative review and owner sign-off.
