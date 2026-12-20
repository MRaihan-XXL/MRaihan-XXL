# Legends roster refresh — source audit

Updated: 2026-12-20  
Branch: `feat/legends-roster-refresh`  
Status: staging metadata only; production media is not yet activated.

## Scope

The nine supplied page bundles have been inventoried locally. Together they contain hundreds of image assets per page and include character renders, card art, backgrounds, effect textures, thumbnails, and third-party page dependencies. They are not a clean, permission-cleared export package.

The new roster is recorded in [`data/legends-roster-v2.json`](../data/legends-roster-v2.json). This staging manifest intentionally does not replace the active `data/characters.json` until the renderer, metadata validator, README media, and release gate are migrated together.

## Roster

| DBL ID | Unit | Role | Intended treatment |
|---|---|---|---|
| DBL54-05U / 508 | SSGSS Gogeta | Support | Forward attack pose; cyan electric aura |
| DBL51-03U / 495 | LSS Broly | Support | Broad silhouette; green eruption, purple accents |
| DBL97-01U / 735 | SSJ3 Goku & SSJ2 Vegeta | Support | Paired composition; independent silhouettes |
| DBL85-01U / 680 | Super Saiyan Goku | Support | Golden flame aura |
| DBL95-02L / 730 | Broly: Fury | Support | Distinct pose from LSS Broly; green-white fury |
| DBL101-01L / 751 | SSJ4 Goku & Vegeta | Support | Paired composition; crimson/gold primal energy |
| DBL94-04L / 726 | SSJ Rosé Goku Black | Support | Magenta/violet aura |
| DBL92-01L / 717 | Super Vegito | Support | Gold/blue impact energy |
| DBL61-01U / 554 | SSGSS Vegito | Main hero | Cyan-blue electric hero treatment |

The previous supporting entries 586, 748, and 754 are retired from the staging roster and replaced by 735, 751, and 726.

## Findings from the uploaded ZIPs

- Gogeta 508: `0508_GogetaSSGSS_508_Character.png`, 1280×1280 RGBA with alpha.
- LSS Broly 495: `0495_BrolySS1_495_Character.png`, 4096×4096 palette PNG; transparency needs conversion/verification.
- SSGSS Vegito 554: `0554_VegitoSSGSS_554_Character.png`, 3880×8192 RGBA with alpha.
- SSJ Goku 680: bundle contains multiple numbered card-art PNGs and a 512×1024 HopeCard; no simple `_Character.png` was identified in the initial inventory.
- Super Vegito 717: multiple transparent character layers, three background layers, and a large effect texture sequence.
- Goku Black Rosé 726: character variants, three background layers, and effect textures.
- Broly: Fury 730: multiple character variants, seven background layers, and effect textures.
- SSJ3/SSJ2 pair 735: paired character-design PNGs and a HopeCard; the visible page bundle does not expose a ready-made articulated rig.
- SSJ4 pair 751: two character variants, multiple background layers, and effect textures; character thumbnails are not full-size masters.

## Publishing boundary

The ZIPs include proprietary game artwork/effects and unrelated downloaded website dependencies. Do not commit the raw ZIPs, raw character PNGs, effect atlases, animation files, or copied page JavaScript/CSS to this public repository without explicit redistribution rights.

Safe repository work can include:
- roster IDs and public source-page links;
- a source inventory and SHA-256 audit report;
- original project-owned rendering code;
- original fan-art outputs only after reviewing applicable rights and repository policy;
- rig manifests for artwork that the project is authorized to use.

## Next engineering steps

1. Keep this manifest as the new roster source of truth for the migration.
2. Audit the nine source packages visually and identify the correct pose variant for each unit.
3. Build one per-character scene manifest; paired units need two independently positioned subjects.
4. Replace the current generic showcase frame with a restrained, character-specific frame system. The character silhouette—not a glowing rectangle—must drive the pop-out mask.
5. Produce transparent GIFs with loop, alpha, crop, light/dark background, and file-size QA.
6. Migrate `.github/scripts/make_showcase.py`, `validate_showcase.py`, metadata validation, and the README atomically before activating the roster.
7. Keep the main hero (554) separate from the eight supporting units.

No production GIF or official game animation is claimed to be complete by this audit.
