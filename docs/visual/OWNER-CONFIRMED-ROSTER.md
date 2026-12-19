# Owner-confirmed Dragon Ball Legends roster

Status: **LOCKED — owner-selected roster**

This file records the exact character selection explicitly confirmed by the repository owner. Implementations, visual layouts, animation scenes, tests, and documentation must preserve these identities and IDs. Do not substitute generic, invented, or different Dragon Ball characters.

## Main hero

- **Super Saiyan God SS Vegito**
- DB Legends character ID: **554**
- DBL code: **DBL61-01U**
- Rarity: **ULTRA**
- Source reference: https://dblegends.net/character/554

The main hero is separate from the eight supporting characters.

## Supporting roster

| Order | Owner-selected display name | DB Legends character ID | DBL code | Rarity | Source reference |
|---:|---|---:|---|---|---|
| 1 | Gogeta | 508 | DBL54-05U | ULTRA | https://dblegends.net/character/508 |
| 2 | LSS Broly | 495 | DBL51-03U | ULTRA | https://dblegends.net/character/495 |
| 3 | UI Sign Goku | 586 | DBL66-04U | ULTRA | https://dblegends.net/character/586 |
| 4 | SSJ Goku | 680 | DBL85-01U | ULTRA | https://dblegends.net/character/680 |
| 5 | Broly: Fury | 730 | DBL95-02L | LEGEND | https://dblegends.net/character/730 |
| 6 | SSGSS Vegeta | 748 | DBL100-01L | LEGEND | https://dblegends.net/character/748 |
| 7 | Majin Vegeta | 754 | DBL102-02L | LEGEND | https://dblegends.net/character/754 |
| 8 | Super Vegito | 717 | DBL92-01L | LEGEND | https://dblegends.net/character/717 |

## Non-negotiable implementation requirements

1. Preserve the exact eight supporting IDs above: four ULTRA and four LEGEND.
2. Preserve SSGSS Vegito (ID 554) as the only main hero.
3. Broly: Fury (ID 730) is a supporting character and may be used as a technical rigging prototype; it must not replace the hero.
4. Match each portrait, aura, palette, pose, and animation to its own character. Do not apply one character's art or rig to another.
5. The target profile experience is a layered 2.5D pop-out composition: character anatomy remains partly behind the frame while selected hair, arm, hand, or other foreground anatomy crosses in front with correct occlusion. Body-part motion and aura/effects must be independently controllable.
6. Keep Play/Pause and accessible reduced-motion behavior in the final interactive experience.
7. Do not claim a character's animation source is locally available merely because a source path is listed in metadata.
8. This roster confirmation establishes identity and selection only. It does **not** grant permission to redistribute copyrighted game artwork, extracted sprites, or game animation. Keep the existing provenance/release gate. Do not fetch, scrape, mirror, hotlink, or publish third-party assets without documented permission for the intended use.

## Data consistency

The machine-readable roster remains in `data/characters.json`; the public profile summary remains in `README.md`. This document is the owner-confirmed selection contract against which those files and future scene manifests should be checked.
