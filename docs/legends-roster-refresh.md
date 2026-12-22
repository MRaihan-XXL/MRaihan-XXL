# Legends roster refresh — source audit

Updated: 2026-12-20  
Branch: `feat/legends-roster-refresh`  
Status: official source inputs ingested into `assets/legends/` (nine units, provenance recorded). Rights review is still a public-release blocker; `public_asset_status` remains `blocked_pending_rights_review`.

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

## Input ingestion (2026-12-22)

`.github/scripts/import_legends_inputs.py --source-dir <folder> --write` reads the
owner-supplied dblegends.net `*_files` bundles and derives one compact WebP per unit
in `assets/legends/characters/<id>.webp`. Each entry in `data/legends-roster-v2.json`
now records the exact source file names, SHA-256 hashes, original dimensions,
output dimensions and output SHA-256. The roster SVGs in `assets/legends/*.svg`
embed that WebP, so no external image URL is needed.

| Unit | Source file(s) | Asset type |
|---|---|---|
| 554 SSGSS Vegito | `0554_VegitoSSGSS_554_Character.png` | transparent cutout |
| 508 SSGSS Gogeta | `0508_GogetaSSGSS_508_Character.png` | transparent cutout |
| 495 LSS Broly | `0495_BrolySS1_495_Character.png` | transparent cutout |
| 735 SSJ3 Goku & SSJ2 Vegeta | `0735_GokuSS3_735_Chara1_KuwaDesigns.png`, `0735_GokuSS3_735_Chara2_KuwaDesigns.png` | dual cutout, both characters |
| 680 SSJ Goku | `0680_GokuSS1_680__by_KuwaDesigns.png` | transparent cutout |
| 730 Broly: Fury | `0730_BrolyB_730_HopeCard.png` | official card composition |
| 751 SSJ4 Goku & Vegeta | `0751_GokuSS4_751_HopeCard.webp` | official card composition, both characters |
| 726 SSJ Rosé Goku Black | `0726_GokuBlackXV2_726_HopeCard.png` | official card composition |
| 717 Super Vegito | `0717_VegitoSV_717_Chara_00.png` | transparent cutout |

Raw bundles, effect atlases and page dependencies are not committed. For 730, 751
and 726 the supplied bundles contain no high-resolution transparent master, so the
official HopeCard art is used inside a rounded card frame. `validate_legends_roster_v2.py`
checks that every asset exists, matches its recorded hash and is embedded in its SVG.

## Next engineering steps

1. Keep this manifest as the new roster source of truth for the migration.
2. Audit the nine source packages visually and identify the correct pose variant for each unit.
3. Build one per-character scene manifest; paired units need two independently positioned subjects.
4. Replace the current generic showcase frame with a restrained, character-specific frame system. The character silhouette—not a glowing rectangle—must drive the pop-out mask.
5. Produce transparent GIFs with loop, alpha, crop, light/dark background, and file-size QA.
6. Migrate `.github/scripts/make_showcase.py`, `validate_showcase.py`, metadata validation, and the README atomically before activating the roster.
7. Keep the main hero (554) separate from the eight supporting units.

No production GIF or official game animation is claimed to be complete by this audit.

## Archive animation-data verification — 2026-12-20

A second pass inspected all nine uploaded ZIP archives by file extension and asset-name patterns. The archives contain character/card renders, transparent sprite variants, background plates, effect textures, thumbnails, and downloaded page dependencies. The following production animation source formats were not found in the supplied ZIPs: Spine scene JSON, skeleton JSON/binary, atlas descriptors, or a standalone character motion timeline. Therefore, the page's “View Assets” collection is useful for visual reference, layer selection, pose study, and compositing inputs, but it is not a complete, directly playable source animation project.

The public repository already contains the staged nine-character roster manifest, the revised README roster, nine original vector concept SVGs, and a player selector. The canonical production generator still reads `data/characters.json` and requires per-character cutouts/aura textures; do not switch it to the staged roster until missing approved cutouts, aura assets, and per-character generator styles are supplied and validated. In particular, adding IDs 735, 751, and 726 to canonical metadata without those dependent assets would break generation and the current QA contract.

The nine source archives remain private working references. Do not commit the ZIPs, copied page bundles, raw game artwork, HopeCards, effect atlases, or extracted proprietary textures to this public repository without documented redistribution permission. Generated public deliverables must be original/cleared artwork, or assets whose redistribution permission is documented. Preserve source-page links and SHA-256 inventory in the private intake record.

## Local production handoff

Use OpenCode v2 with a currently available free coding model selected from `/models`. Recommended first attempt: `opencode/hy4-flash-free`; free-model availability and limits can rotate, so verify the ID before starting. Work in small stages, use local Pillow/OpenCV for image inspection and rendering QA, and never ask the model to repeatedly read every file in the repository. First build a nine-character visual contact sheet and per-archive manifest, then create original/rights-cleared transparent masters and individual scenes. Commit binary GIFs with normal local Git only after alpha, loop, file-size, visual, and rights checks pass.
