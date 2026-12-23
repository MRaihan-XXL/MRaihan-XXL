# Legends Roster Redesign — 2026-12-23

## 1. Problems in the old design

- Nine cards in one 3-column HTML table, rendered at 180 px wide each. Character artwork was tiny inside large empty card frames.
- The table borders made the section read like a documentation grid instead of a character showcase.
- SSGSS Vegito (554) used the same card template as every supporting unit, so the main hero had no visual hierarchy.
- Every card used the same circular radar-ring aura, so per-character energy identity was weak.
- Label sizes were small and repeating the border lines added visual noise.

## 2. New concept — Cinematic Character Gallery

Chosen layout: **hero banner + 2-column supporting roster** (Concept A/C hybrid).

- **Hero (554 SSGSS Vegito):** full-width 1600 × 900 banner. Identity block on the left
  (ULTRA pill, MAIN HERO, 150 px title, full name, DBL61-01U, character ID), large
  bottom-anchored cutout on the right over a cyan/blue energy field. Corner marks and a thin
  gradient edge replace heavy frames. No filters, no blur, no animation.
- **Supporting roster (8 units):** uniform 760 × 900 collectible cards, two per README row
  via `<p align="center">` + `width="48%"` (no table borders, no custom CSS, no JavaScript).
  Each card: shared art stage (top 636 px), accent glow and diagonal streak, per-character
  accent color, rarity chip (ULTRA gold / LEGEND coral, plus DUO tag), DBL code, large name,
  character ID and "DRAGON BALL LEGENDS" footer. Only top corner marks remain, so the label
  panel never collides with decoration.
- README keeps a collapsible metadata table (all nine units, rarity, DBL code, character ID,
  source page link) and the link to the companion player.

### Design tokens (in `.github/scripts/import_legends_inputs.py`)

| Token | Value |
| --- | --- |
| Background deep / panel / panel-2 | `#04070f` / `#0b1324` / `#070c17` |
| Border line | `#1d2c49` |
| Ink / muted | `#f4f8ff` / `#93a8c8` |
| Rarity ULTRA | `#ffe082` → `#ff9d2f` |
| Rarity LEGEND | `#ff8a8a` → `#ff5d4d` |
| Per-character accents (primary / secondary) | 554 `#35d6ff`/`#6f7bff`, 508 `#4fb4ff`/`#b9e8ff`, 495 `#b8ff45`/`#8a6bff`, 735 `#ffd24a`/`#58c8ff`, 680 `#ffc247`/`#ff7a3c`, 730 `#86ff6e`/`#e6d9ff`, 751 `#ff5d5d`/`#ffd24a`, 726 `#ff5fc8`/`#9b5cff`, 717 `#ffd24a`/`#3fc6ff` |
| Name scale | 54 / 46 / 40 / 36 px by name length |
| Motion | none in README SVGs; aura-only CSS motion in the player, paused under `prefers-reduced-motion` |

## 3. Asset treatment (all nine units)

All artwork is derived from the owner-supplied dblegends.net `*_files` bundles with
`.github/scripts/import_legends_inputs.py`. Source file names and SHA-256 stay in
`data/legends-roster-v2.json`; rights status stays `blocked_pending_rights_review`.

| ID | Unit | Source kind | Derived asset | Card treatment |
| ---: | --- | --- | --- | --- |
| 554 | SSGSS Vegito | transparent cutout, 3880×8192 | 557×1200 WebP | Hero banner, contain, 400×836 art box |
| 508 | SSGSS Gogeta | transparent cutout, 1280×1280 | 340×720 | Card cutout, contain, 600×580 box, bottom-anchored |
| 495 | LSS Broly | transparent cutout, 4096×4096 | 448×720 | Card cutout, contain |
| 735 | SSJ3 Goku & SSJ2 Vegeta | two transparent masters | 720×664 composed duo | Card duo, contain, 640×520 box, both fighters visible |
| 680 | SSJ Goku | transparent cutout | 334×720 | Card cutout, contain |
| 730 | Broly: Fury | official HopeCard 512×1024 | 360×720 | Inset framed 1:2 panel (280×560), no crop |
| 751 | SSJ4 Goku & Vegeta | official dual HopeCard 512×1024 | 360×720 | Inset framed 1:2 panel, both fighters inside the card art |
| 726 | SSJ Rosé Goku Black | official HopeCard 512×1024 | 360×720 | Inset framed 1:2 panel |
| 717 | Super Vegito | transparent cutout 738×1724 | 309×720 | Card cutout, contain |

Cutouts use `contain`; card artwork keeps its native 1:2 proportion. Perceived character
height is matched by placing cutouts in a 580 px stage and the card panels at 560 px.

## 4. Visual QA (local browser preview, not real GitHub rendering)

Screenshots were taken with headless Chrome through DevTools viewport emulation against a
local HTML harness that copies GitHub README styles (`max-width: 900px` content, 16 px
padding, dark theme). Real GitHub rendering (camo proxy, sanitizer) was **not** visually
verified from this machine.

Screenshots in this folder:

- `before-roster-900.png` — old 3-column table at 900 px.
- `after-roster-900.png` — new roster at 900 px README content width.
- `after-roster-1280.png` — desktop 1280 px.
- `after-roster-768.png` — narrow 768 px.
- `after-roster-390.png` — mobile 390 px.
- `player-desktop-1280.png`, `player-mobile-390.png` — `player/legends.html`.

Review cycle performed:

1. First render showed the bottom-right corner mark overlapping the card footer text.
   Fixed by moving both corner marks to the top corners.
2. Hero title was optically 10 px left of the rest of the text block. Fixed to x=96.
3. Player v1 showed a small hero preview and a 7+2 roster grid. Fixed with a 500 px preview
   cap, 5-column desktop roster and 2-column mobile roster.

Result at 900 px / 1280 px: hero is unmistakably the centerpiece; supporting artwork is
roughly 2.5–3× larger than before; names are 20–22 px; dual units (735, 751) show both
fighters; no clipping or stretched artwork. At 390 px the layout stays two cards per row;
names are readable (~11–12 px), while the small ID/footer line is decorative only and is
duplicated in the README metadata table.

## 5. Companion player

`player/legends.html` was rebuilt:

- Large card preview with a character-colored aura layer behind it.
- Roster of nine buttons with thumbnails; arrow keys move, Enter/Space select, `P` toggles motion.
- Pause/resume aura motion, speed select (0.75×–1.5×), open full-size SVG, source page link.
- Fact panel states the real artwork type per unit.
- Honest motion label: only the aura layer moves; the card is a still image; no anatomical rig is claimed.
- `prefers-reduced-motion` pauses the aura by default.

## 6. Validators

Run after the redesign:

- `validate_legends_roster_v2.py` — PASS (9 units, asset hashes, embedded base64, metadata, source URL).
- `validate_readme_media.py` — PASS.
- `validate_profile_assets.py` — PASS.
- `validate_asset_provenance.py`, `validate_character_metadata.py`, `validate_player_contract.py`,
  `validate_hero_rig.py` — PASS.
- `test_project_discovery.py`, `test_character_scene_pipeline.py`, `test_broly_source_gate.py`,
  `test_import_approved_scene.py`, `test_dashboard_only_render.py` — PASS.
- `node --check player/player.js`, `player/data/dashboard.js` — PASS.
- `validate_showcase.py` — fails locally against the committed (stale) legacy
  `generated/character-showcase.svg` (old 586/748/754 roster, missing `rig-status`
  metadata). Not caused by this change: in CI the workflow step "Generate artwork"
  regenerates that file with `make_showcase.py` before validation, and the workflow passed.

## 7. Remote verification

- Commit: `bb66b87` on `main` (https://github.com/MRaihan-XXL/MRaihan-XXL).
- `Live profile cards` (push): success — run 51276783360.
- `Validate profile artwork` (push): success — run 51276783573.
- Real GitHub README rendering was not viewed from this machine; screenshots are a local
  browser preview that mimics GitHub README styling. Treat visual acceptance on GitHub as pending.

## 8. Remaining blockers

- Artwork rights review is still pending for all nine units (`blocked_pending_rights_review`).
- Real GitHub README rendering was not visually verified from this machine.
- `validate_showcase.py` still needs the generator run first (stale committed legacy SVG locally).
