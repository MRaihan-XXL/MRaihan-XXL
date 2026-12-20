# Legends roster refresh — asset intake

Status: **intake recorded; production assets are not yet release-cleared**.

## Revised nine-character lineup

| Role | Character | DBL ID | Rarity | Element | Source |
|---|---|---:|---|---|---|
| Main hero | Super Saiyan God SS Vegito | 554 | ULTRA | RED | [DBL61-01U](https://dblegends.net/character/554) |
| Support | Super Saiyan God SS Gogeta | 508 | ULTRA | PUR | [DBL54-05U](https://dblegends.net/character/508) |
| Support | Legendary Super Saiyan Broly | 495 | ULTRA | PUR | [DBL51-03U](https://dblegends.net/character/495) |
| Support | Super Saiyan 3 & Super Saiyan 2 Goku & Vegeta | 735 | ULTRA | BLU | [DBL97-01U](https://dblegends.net/character/735) |
| Support | Super Saiyan Goku | 680 | ULTRA | YEL | [DBL85-01U](https://dblegends.net/character/680) |
| Support | Broly: Fury | 730 | LEGEND | GRN | [DBL95-02L](https://dblegends.net/character/730) |
| Support | Super Saiyan 4 Goku & Vegeta | 751 | LEGEND | YEL | [DBL101-01L](https://dblegends.net/character/751) |
| Support | Super Saiyan Rosé Ultra Supervillain Goku Black | 726 | LEGEND | BLU | [DBL94-04L](https://dblegends.net/character/726) |
| Support | Super Vegito | 717 | LEGEND | PUR | [DBL92-01L](https://dblegends.net/character/717) |

The eight supporting units remain balanced at four ULTRA and four LEGEND. Vegito 554 remains the separate main hero.

## Uploaded archive intake

Nine user-provided ZIP archives were inspected locally. Their archive SHA-256 values, file counts, uncompressed sizes, and selected asset counts are recorded in [`data/legends-roster-plan.json`](../../data/legends-roster-plan.json).

The archives contain a mixture of character layers, HopeCard images, background layers, effect textures, web assets, and other page resources. The inventory is not a grant of copyright or redistribution permission.

## Public-repository boundary

The source site and game assets are third-party copyrighted material. The repository must not mirror or redistribute extracted character artwork, background plates, effect textures, animation timelines, atlases, HopeCards, or copied site bundles without documented permission covering public redistribution.

Until that evidence exists:
- Keep original ZIPs and extracted proprietary assets in private local storage.
- Keep only source URLs, IDs, technical metadata, hashes, and provenance notes in this public repository.
- Use independently created artwork and effects for public previews, with clear fan-art attribution.
- Do not claim official animation reproduction.

## Visual direction

- Replace the current generic neon rectangular frame with a restrained open-frame / broken-frame treatment.
- Make the character the dominant visual element; the frame should support the pose, not compete with it.
- Prefer a character-specific three-quarter crop where the source pose supports it.
- Use per-character pose, silhouette, aura palette, energy rhythm, and foreground mask.
- Build the depth order as rear atmosphere → rear frame accents → character → foreground body masks → front frame accents → particles.
- Never fake 3D depth by uniformly scaling a flat image.
- Keep README previews lightweight and place true Play/Pause, seeking, and speed controls in the GitHub Pages player.

## Production gates

1. Verify rights and intended public use for each asset.
2. Inspect alpha, dimensions, crop, and silhouette.
3. Identify pose and visible body regions before segmentation.
4. Create character-specific rig/masks only when source pixels support them.
5. Render a transparent animation and static fallback.
6. Run frame-by-frame visual QA, loop checks, responsive checks, and player tests.
7. Enable the new roster in `data/characters.json` only when all referenced public assets exist and the generator/validators pass.

This intake commit intentionally does **not** replace the production roster or remove current frame code; doing so before the new approved assets exist would break the current profile build.
