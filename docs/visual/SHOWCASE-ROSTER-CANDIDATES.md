# Legends Showcase — eight-character roster lock (candidate)

Status: candidate roster persisted; final order/artwork approval pending.
Source of truth: `data/characters.json` in this branch.
Selection policy: four ULTRA + four LEGEND (the user's "LR" shorthand is mapped to the source's LEGEND category where the database uses that label). Keep canonical rarity exactly as the source reports it; do not silently rename rarity labels.

## Candidate roster

| Slot | Character | DBL ID | Source rarity | Element | Existing art |
|---:|---|---|---|---|---|
| 1 | Super Saiyan God SS Gogeta | DBL54-05U | ULTRA | PUR | `assets/characters/cut_508.webp` |
| 2 | Legendary Super Saiyan Broly | DBL51-03U | ULTRA | PUR | `assets/characters/cut_495.webp` |
| 3 | Ultra Instinct -Sign- Goku | DBL66-04U | ULTRA | YEL | `assets/characters/cut_586.webp` |
| 4 | Super Saiyan Goku | DBL85-01U | ULTRA | YEL | `assets/characters/cut_680.webp` |
| 5 | Broly: Fury | DBL95-02L | LEGEND | PUR | `assets/characters/cut_730.webp` |
| 6 | Super Saiyan God SS Vegeta | DBL100-01L | LEGEND | YEL | `assets/characters/cut_748.webp` |
| 7 | Majin Vegeta | DBL102-02L | LEGEND | RED | `assets/characters/cut_754.webp` |
| 8 | Super Vegito | DBL92-01L | LEGEND | PUR | `assets/characters/cut_717.webp` |

The main SSB Vegito hero (DBL61-01U / ID 554) is separate from these eight supporting cards.

## Important data-quality note
- The repository dataset calls the rarity `LEGEND` for DBL95-02L.
- The official Bandai Namco abilities page also labels Broly: Fury as LEGEND.
- The official wallpaper announcement uses the wording "LR Broly: Fury". This is a source-label discrepancy; preserve canonical dataset/API terminology and record the official page wording rather than silently rewriting metadata.
- Recheck the live DB Legends character listing immediately before final showcase release. The current list is a candidate snapshot, not a claim that these are objectively the eight strongest units by current PvP tier or current meta.
- The user's phrase "best from data" is interpreted as the best eight from the repository's curated ULTRA/LEGEND dataset unless a separate current-meta ranking is explicitly requested.

## Visual acceptance per card
- Artwork source identity, pose and crop verified against the corresponding DBL character page.
- Card art area materially larger than the current small thumbnail presentation.
- Each character has an individually tuned portrait crop and frame-crossing plan.
- Pop-out must be silhouette-aware, not a generic rectangle or global glow.
- Aura palette and behavior must be character-specific.
- Body motion is only claimed when reviewed body layers/rig exist; otherwise label the card as aura-only motion.
- Each card passes desktop and mobile legibility, no-face-obstruction, alpha-edge, file-size and loop QA.

## Required next actions
1. Recheck all eight units against the live character database.
2. Inspect each artwork's dimensions and alpha quality; do not assume all sources have equal quality.
3. Build a per-character asset and motion readiness matrix.
4. Approve the large-card layout after Broly and SSB Vegito hero prototypes pass.
