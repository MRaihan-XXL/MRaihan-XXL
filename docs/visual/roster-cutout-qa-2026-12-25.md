# Legends Roster Cutout QA & Animation Release — 2026-12-25

Continuation of `roster-redesign-2026-12-24.md`. This pass repairs the three
segmented cutouts, verifies the other six, switches the README to genuinely
animated GIFs and records the browser acceptance evidence.

## A. Source bundles

Owner-supplied `dblegends.net` page bundles in `Downloads/DB` (`*_files`) were
re-inspected for all nine units. They hold the official character masters,
`HopeCard` art, `BChaCut` banner strips (1024×256, cropped torso art) and
256 px `Chara` icons. The banner strips and icons are not full-body art and
were not used. Transparent masters used per unit:

| ID | Master | Treatment |
| ---: | --- | --- |
| 554 | `0554_VegitoSSGSS_554_Character.png` 3880×8192 RGBA | source alpha kept |
| 508 | `0508_GogetaSSGSS_508_Character.png` 1280×1280 RGBA | source alpha kept |
| 495 | `0495_BrolySS1_495_Character.png` 4096×4096 RGBA | source alpha kept |
| 735 | `0735_GokuSS3_735_Chara1/2_KuwaDesigns.png` RGBA | dual, source alpha kept |
| 680 | `0680_GokuSS1_680__by_KuwaDesigns.png` 4096×4096 RGBA | source alpha kept |
| 717 | `0717_VegitoSV_717_Chara_00.png` 738×1724 RGBA | source alpha kept |
| 730 | `0730_BrolyB_730_HopeCard.png` 512×1024 | segmented (no transparent master) |
| 751 | `0751_GokuSS4_751_HopeCard.webp` 512×1024 | segmented (no transparent master) |
| 726 | `0726_GokuBlackXV2_726_HopeCard.png` 512×1024 | segmented (no transparent master) |

The official site shows the in-game Spine animation; the saved bundles do not
include those `.skel`/`.atlas` files. No new animation data was claimed from
them.

## B. Cutout visual review (726, 730, 751 plus the other six)

Each derived asset (`assets/legends/characters/<id>.webp`) was composited over
dark navy `#080e1e`, light gray `#d6dae0` and magenta `#ff00c8`. Evidence:
`docs/visual/_audit/final-preview.jpg`, `fin-726.jpg`, `fin-730.jpg`,
`fin-751.jpg`, `new-cutouts.jpg`; browser sheets in
`docs/visual/roster-cutout-qa-2026-12-25/` (`after-roster-*.png`).

- **730 Broly: Fury** — clean silhouette, no source background, no halo, both
  arms and hair intact. PASS.
- **751 SSJ4 Goku & Vegeta** — both fighters kept, tail and hair intact, no
  background residue, no alpha holes. PASS.
- **726 SSJ Rosé Goku Black** — silhouette complete at head, torso, hand and
  legs. Some of the original dark energy mist remains at the lower-left leg
  edge as semi-transparent pixels; it reads as aura, not as a rectangular
  background. PASS with note.
- **554, 508, 495, 735, 680, 717** — genuine source alpha, no missing limbs or
  alpha holes, edges clean on all three backgrounds. 735 keeps both fighters.
  PASS.

## C. Animation architecture (dual rendering)

Browser probe result from the previous pass: direct SVG open advances frames;
SVG in an `<img>` or iframe did not visibly advance in Chrome; the interactive
player advances (`animPlayer` frames differ).

Resolution:

1. **README** now embeds `assets/legends/<slug>.gif` for the hero and all eight
   supporting cards. GIFs are rendered with the real browser from the animated
   SVGs by `tools/visual-qa/render_legends_gifs.py` (headless Chrome, CSS
   animations paused and stepped on a shared timeline, 34 frames over 6.8 s,
   shared 128-color palette, infinite loop). Every GIF has 33/33 frame pairs
   that differ, showing character float, aura pulse, rotating arcs, rising
   particles and the foreground sweep. Sizes 443–1071 KiB (9 files, ~5.3 MiB).
2. **Click-through** on every README card still opens the full-size animated
   SVG.
3. **Interactive player** (`player/legends.html`) is unchanged: animated aura,
   character float, 2.5D pointer tilt, pause/resume, aura toggle, intensity,
   speed, reduced-motion support and responsive layout.

The GIFs are generated from the same SVG animation system, so README and player
share one design language and one canonical roster.

## D. Browser acceptance (`tools/visual-qa/capture_legends.mjs`)

Evidence folder: `docs/visual/roster-cutout-qa-2026-12-25/`.

- Roster desktop 1280, 900 and 768; mobile 390: `after-roster-*.png`. PASS.
- Player desktop 1280 and mobile 390: `player-desktop-1280.png`,
  `player-mobile-390.png`; units 726/730/751 and duo 735: `player-726.png`,
  `player-730.png`, `player-751.png`, `player-duo-735.png`. PASS.
- Control checks (`player-checks.json`): 8 support entries (hero not
  duplicated), hero button returns to 554, animation time advances, pause and
  resume work, aura off hides the layer, speed and intensity change, 726/751/730
  load as transparent assets, duo 735 loads, keyboard next switches unit,
  reduced-motion starts paused, 0 console errors. PASS.
- Animation frames in `anim-*.png` show the player advancing; `anim-svg-img-*`
  and `anim-svg-iframe-*` are the evidence for the SVG-as-image limitation that
  led to the GIF path.
- GIF proof: every GIF re-opened with Pillow — format GIF, 34 frames, loop=0,
  all sampled frames distinct. `render_legends_gifs.py` checks 33/33 changed
  pairs per unit.

## E. Roster integrity

`test_legends_roster_integrity.py` verifies nine unique canonical IDs, one hero
(554), eight supporting cards (no duplicated hero), README links each SVG once
and embeds each animated GIF once, and every GIF loops with distinct frames.
