# Legends Roster — Editorial v5 Redesign & Visual QA — 2026-12-26

Continuation of `roster-cutout-qa-2026-12-25.md` and the interrupted
`editorial-v5-2026-12-26` session.

## A. Audit of the interrupted work

At the start of this session the working tree had one uncommitted file:
`tools/build_legends_cards.py` (design version `editorial-v5-2026-12-26`).
It had never been run, so `assets/legends/*.svg` and
`generated/legends-cards.json` were still the v4 "portal frame" build
(commit `9f44c55` / `4322a63`). The uncommitted v5 also moved one whole image
with `translateY` / rotation, and used elliptical glow fields, circular shock
rings and generic plumes. It did not deliver real layered depth.

Source bundles in `Downloads/DB` were re-audited:

| Unit | Extra source layers found | Used? |
| ---: | --- | --- |
| 554, 508, 495, 680, 717 | single transparent master (+ `_Character` duplicates) | cutout only |
| 735 | two separate transparent masters (`Chara1` = SSJ3 Goku, `Chara2` = SSJ2 Vegeta) | **yes — split into two layers** |
| 730, 751, 726 | `HopeCard` poster (segmented), official `BG_*` and `Effect_*` textures | no; single cutout only |
| 717 | 3 near-identical `Chara_00..02` frames, `BG_*`, `Effect_*` | no; single cutout only |

The saved bundles do not contain the in-game Spine `.skel`/`.atlas` rigs.
Only unit 735 has clean, non-overlapping source layers for each fighter.
All other units have one flat cutout, so a per-limb 2.5D split is not
possible without inventing anatomy. The redesign therefore implements an
honest depth stack and does not claim true 3D or a skeletal rig.

## B. Final design system (`editorial-v5-2026-12-26`)

- Deep ink backdrop (`#0a0c11` / `#11151d`), one hairline border, no portal
  frame, no corner brackets, no neon outlines, no rotating rings, no scan
  lines, no circular shock waves.
- One type scale: display (`Arial Narrow` / `Roboto Condensed`), body
  (`Segoe UI` / system), meta (`ui-monospace`). One footer layout on every
  card: accent tick, rarity + role, DBL code, display name, full name.
- One accent + one secondary accent per unit. Character artwork is the
  visual focus.

### Layered 2.5D depth stack (every unit)

| Layer | Implementation | Motion |
| --- | --- | --- |
| aura-back | organic aura body silhouette, plumes, wisps, arcs / impact streaks | `lgsPulse`, `lgsPlume`, `lgsArc`, `lgsWisp`, `lgsStreak` |
| depth-ghost | dark blurred copy of the cutout, offset behind | `lgsGhost`, slow |
| accent-rim | two accent-tinted blurred silhouette copies | `lgsRim`, two periods |
| character | the cutout with soft ground shadow | `lgsFloatChar` |
| foreground-haze | bottom fade, one soft front current, close motes | `lgsWisp`, `lgsMote` |

The layers run on different durations and delays, so the figure visibly
separates from the backdrop. This is a parallax/depth illusion over one
cutout. Unit 735 is the exception: SSJ3 Goku (`735a-goku`) and SSJ2 Vegeta
(`735b-vegeta`) are separate source layers that float on independent
durations, amplitudes and delays, and both stay visible.

### Per-unit aura and motion profiles (all nine distinct)

| ID | Aura | Motion profile | Character cue |
| ---: | --- | --- | --- |
| 554 | electric | electric-arc-rise | blue-white flickering arcs, fast tight plumes (hero) |
| 508 | ribbon | ribbon-glide | calm horizontal blue ribbons, drifting motes |
| 495 | eruption | eruption-heavy | broad slow green plumes, violet flecks, heavy float |
| 735 | dual | dual-counter-float | gold left side, blue right side; separate fighter layers |
| 680 | flame | flame-lift | golden rising flames and warm embers |
| 730 | impact | impact-burst-heavy | green burst plumes, base impact streaks, heavy slow float |
| 751 | primal | primal-surge-swirl | crimson/gold surge, motes swirl low |
| 726 | dark | dark-drift-smoke | rose-violet rising smoke, slow drift, sparse arcs |
| 717 | shockwave | shockwave-rise | gold plumes, gold/cyan arcs, radial impact streaks |

Aura art is an original recreation from the unit palette. No official game
effect texture is embedded, and none is claimed as original game art.

## C. Play button and autoplay

- README embeds real animated GIFs. They start automatically, loop
  (`loop=0`) and need no click. There is no `<video>` element.
- The previous "play button" look came from the README link
  `▶ Open the interactive Legends Breakframe Player` (a play glyph). It is
  now the plain link `Open the interactive Legends Character Player`.
- The standalone player auto-starts motion unless `prefers-reduced-motion`
  is set. Pause/resume is a small control. There is no audio or video.
  Reduced motion pauses the stage and keeps the complete static art.

## D. Browser QA evidence (`tools/visual-qa/capture_legends_editorial.py`)

Headless Chrome (Playwright), output in `docs/visual/roster-editorial-2026-12-26/`.
Checks are recorded in `qa-checks.json`:

- Roster harness: desktop 1280, tablet 768, mobile 390. One hero image (554)
  and eight supporting GIFs; no overflow; no play glyph.
- Every SVG at t = 0 / 1.7 s / 3.4 s (`frames/<slug>-t*.jpg`): 23–28 CSS
  animations per unit; changed pixel fraction between t0 and t1.7 s is
  0.16–0.43, so character and aura motion is visible on all nine units.
- Reduced motion: 0 running animations for the hero and 730; static art
  stays complete (`reduced-motion-*.jpg`).
- Player: 8 supporting cards (no duplicated 554), hero default 554, motion
  auto-starts (animation time advances), pause/resume works, aura toggle
  hides the layer, duo 735 loads, no portal/ring markup, no console errors,
  no horizontal overflow on desktop or mobile 390.
- GIFs: all nine are GIF, 34 frames, `loop=0`, 9/9 sampled frames distinct,
  556–1409 KiB (under the 2 MiB budget). Outer corners use the ink backdrop
  instead of white.

Before/after: the v4 build used portal frames with corner brackets and
neon rings; v5 removes them, widens the ink negative space, adds the depth
stack and gives every unit its own aura direction. Comparison shots from the
previous pass are in `docs/visual/roster-cutout-qa-2026-12-25/`.

## E. Duplicate 554 guard

`tools/validate_legends_presentation.py` checks presentation, not only JSON
IDs: manifest hero/cards, SVG metadata per file, README source (hero GIF and
SVG once, never in the supporting grid), the rendered README harness, and the
player roster (554 at index 0 only, grid skips index 0). It also rejects a
play glyph or video element in the README and requires Super Vegito 717 as a
separate support unit.

## F. Validation run locally

- `python -m py_compile` on the generator, validators and integrity test: pass.
- SVG XML parse for all nine SVGs: pass.
- `validate_legends_roster_v2.py`: pass (9 units, 1 hero, 8 supports).
- `test_legends_roster_integrity.py`: pass (depth stack tokens, 735 layers,
  README GIFs, player controls).
- `validate_legends_presentation.py`: pass (no duplicate 554).
- `validate_readme_media.py`: pass.
- `validate_asset_provenance.py` / `validate_character_metadata.py` /
  `validate_profile_assets.py`: pass (rights review still required for all 9).
- `validate_player_contract.py`: pass.
- `test_project_discovery.py`: 50 tests pass.
- `validate_showcase.py` needs `make_showcase.py` to run first, as the
  workflow does; it was not changed by this pass.

## G. Known limits

- All units except 735 have one flat cutout. Per-limb layering is not
  claimed; the depth is a parallax stack.
- Rights review is still pending for all nine units
  (`blocked_pending_rights_review`).
- The official `Effect_*`/`BG_*` textures found in the owner bundles were
  not committed or embedded; only the canonical cutouts and the 735 split
  parts (`assets/legends/characters/parts/`) are used.
