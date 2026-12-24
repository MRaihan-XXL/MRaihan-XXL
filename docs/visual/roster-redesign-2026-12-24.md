# Legends Roster Redesign v4 — Cinematic Breakframe (2026-12-24)

Supersedes the layout-only pass of `roster-redesign-2026-12-23.md`. This pass rebuilds
the artwork treatment, the aura system, the character presentation, the interactive
player and the visual QA tooling.

## A. Initial visual audit (before this pass)

Evidence: `docs/visual/roster-redesign-2026-12-23/after-roster-1280.png`,
`.../after-roster-390.png`, `.../player-desktop-1280.png`.

| Severity | Finding |
| --- | --- |
| P1 | Player loaded the whole static SVG card as one image. The aura sat behind a rectangle; the character could not move or pop out of any frame. |
| P1 | Player facts said "Motion: aura layer only — the card does not move"; controls were pause + speed only (no aura toggle, no intensity). |
| P1 | Card SVGs had one generic effect (radial glow + two diagonal streaks) with only a color change per unit. No per-character aura identity. |
| P1 | No depth separation: character, frame and background were a single flat picture; no pop-out composition, no pointer/touch depth response. |
| P2 | Character, frame and label panel were stacked below each other; artwork never crossed the inner frame edge, so every card read as a poster inside a box. |
| P2 | Three units (730, 751, 726) are full-card HopeCard art with baked-in backgrounds, mixed with transparent cutouts without a separate, honest treatment. |
| P2 | No motion in the README artwork, no reduced-motion path inside the SVGs. |
| P3 | Metadata line small; uniform color-only differentiation between units. |

## B. Nine-character asset audit

Sources: owner-supplied `*_files` bundles in `Downloads/` (9 pages, verified present).
Derived assets live in `assets/legends/characters/<id>.webp`; full provenance, hashes
and audit fields are in `data/legends-roster-v2.json` under `local_inputs`,
`public_asset` and `asset_audit`.

| ID | Unit | Source master | Source alpha | Derived | Asset class | Aura motif | Motion tier |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 554 | SSGSS Vegito | `0554_VegitoSSGSS_554_Character.png` 3880×8192 RGBA | genuine | 557×1200 | transparent cutout | electric | B |
| 508 | SSGSS Gogeta | `0508_GogetaSSGSS_508_Character.png` 1280×1280 RGBA | genuine | 340×720 | transparent cutout | ribbon | B |
| 495 | LSS Broly | `0495_BrolySS1_495_Character.png` 4096×4096 palette+alpha | genuine | 448×720 | transparent cutout | eruption | B |
| 735 | SSJ3 Goku & SSJ2 Vegeta | `0735_..._Chara1/2_KuwaDesigns.png` 4096×4096 palette+alpha | genuine | 720×664 | dual cutout | dual | B |
| 680 | SSJ Goku | `0680_GokuSS1_680__by_KuwaDesigns.png` 4096×4096 | genuine | 334×720 | transparent cutout | flame | B |
| 730 | Broly: Fury | `0730_BrolyB_730_HopeCard.png` 512×1024 | none | 360×720 | full card artwork | eruption | C |
| 751 | SSJ4 Goku & Vegeta | `0751_GokuSS4_751_HopeCard.webp` 512×1024 | none | 360×720 | full card artwork | dual | C |
| 726 | SSJ Rosé Goku Black | `0726_GokuBlackXV2_726_HopeCard.png` 512×1024 | none | 360×720 | full card artwork | dark | C |
| 717 | Super Vegito | `0717_VegitoSV_717_Chara_00.png` 738×1724 RGBA | genuine | 309×720 | transparent cutout | flame | B |

## C. Background segmentation results

- **554, 508, 495, 735, 680, 717** — genuine alpha preserved from the source master.
  No background removal was needed. No flattening, no invented pixels.
- **730, 751, 726** — the bundles contain no transparent character master for these
  units (only 256 px icons, HopeCard 512×1024 art and effect atlases). No matting
  model is installed and a blind mask would damage the energy backgrounds that are
  part of the artwork. Per the brief, the official card artwork is retained and gets
  a separate, honest **framed portal** treatment instead of a fake cutout. This is
  recorded per unit in `data/legends-roster-v2.json` (`segmentation_method`,
  `mask_quality_status`, `source_kind`).
- Rights status is unchanged: all nine units remain `blocked_pending_rights_review`.

## D. Animation tier per character

- **Tier A (skeletal/puppet rig): not used.** No separated body-part masters exist for
  the roster. The existing Vegito cover rig (`assets/cover-editorial.svg`) is a separate
  cover asset and was not touched.
- **Tier B — 2.5D layered depth (554, 508, 495, 735, 680, 717):** cutout floats as one
  whole layer over a portal frame, pointer parallax shifts background, aura, portal,
  character and foreground at different depths, plus character-specific aura motion.
- **Tier C — cinematic still (730, 751, 726):** official card artwork in a framed portal
  with layered aura, light sweep and gentle float; no anatomy is animated.

## E. Aura and character-motion implementation

Per-unit aura motifs in both the SVG generator (`.github/scripts/import_legends_inputs.py`)
and the player (`player/legends.html`):

| Unit | Aura identity |
| --- | --- |
| 554 SSGSS Vegito | Cyan/blue electric: bright pulse, 4+ sharp lightning arcs, rising sparks, energy ring |
| 508 SSGSS Gogeta | Blue-white flowing ribbon bands, drifting particles, one focused arc |
| 495 LSS Broly | Green eruption: upward spikes, burst particles, violet accents, shock ellipse |
| 735 SSJ3 & SSJ2 duo | Dual fields: gold on one side, blue-white on the other, split lightning |
| 680 SSJ Goku | Golden flame tongues, rising embers, warm glow, amber arcs |
| 730 Broly: Fury | Violent green eruption + dense burst particles around framed poster |
| 751 SSJ4 duo | Crimson + gold dual fields with dual bolts |
| 726 Goku Black Rosé | Magenta/crimson dark aura: drifting wisps, thin bolts, dotted distortion ring |
| 717 Super Vegito | Gold + blue flame aura, rising energy, blue accent arcs |

Common layers: background atmosphere → distant glow → secondary aura → portal frame →
character → foreground arcs/sweep/sparks → vignette → stage labels. Layers run on
independent timings and directions. Motion uses transform/opacity only; no frame-by-frame
random flicker.

In the README SVGs motion is declared with CSS keyframes (`lgsPulse`, `lgsDrift`,
`lgsFlicker`, `lgsRise`, `lgsBurst`, `lgsFloatChar`, `lgsSweep`) and disabled under
`prefers-reduced-motion`. The static frame is complete without animation.

## F. 2.5D / pop-out implementation (not true 3D, not a skeletal rig)

- **README SVGs:** cutout is drawn *over* an inner portal frame at a larger box, so
  hair, shoulders and silhouettes cross the portal border (pop-out). A ground shadow
  and a soft accent glow sit behind the character; foreground arcs cross in front.
- **Player:** stage uses `perspective` + per-layer depth factors. Pointer movement
  (mouse) and drag (touch) set `--px/--py`, which translate each layer by a different
  amount and add a small rotateX/rotateY on portal and character. Leaving the stage
  resets smoothly. Tilt is limited (≤ ~3.2°) so the character never shakes.
- Units 730/751/726 stay inside the framed portal (no fake cutout) and float as a card.

## G. Typography and design system

- Display/UI: `'Segoe UI','Helvetica Neue',Arial,sans-serif` (system stack; no new
  external dependency, works on GitHub and offline).
- Tokens: deep `#04070f`, panel `#0b1324`, panel-2 `#070c17`, line `#1d2c49`,
  ink `#f4f8ff`, muted `#9db0cf`; ULTRA chip `#ffe9a8 → #ff9d2f`; LEGEND chip
  `#ff9aa0 → #ff5d4d`; per-unit accent pairs unchanged from v3.
- Hierarchy: display name 56→28 px gradient ink (`nameInk`), full name 20 px muted,
  chip 20 px / 800, DBL code 22 px / 700, metadata row 20 px / 700 (not tiny uppercase).
  Corner marks, portal frame, accent bar, chip and glows are shared by all nine units.
- Hero: 1600×900, 150 px title, ULTRA pill + MAIN HERO, 28 px metadata.

## H. Screenshots (local Chrome, CDP device emulation)

Folder: `docs/visual/roster-redesign-2026-12-24/`

- `after-roster-1280.png` — desktop 1280 viewport (900 px README content column).
- `after-roster-900.png` — 964 viewport → 900 px content width.
- `after-roster-768.png` — tablet.
- `after-roster-390.png` — mobile.
- `player-desktop-1280.png`, `player-mobile-390.png`, `player-card-726.png`,
  `player-card-751.png`, `player-duo-735.png`.
- `player-checks.json` — machine-readable control/behavior checks.
- Before evidence: `docs/visual/roster-redesign-2026-12-23/` (previous iteration) and
  `before-roster-900.png` (original).

Review cycle performed during this pass:

1. First player render showed the character ~950 px tall inside a 586 px stage
   (percentage height failed inside the grid flex-to-grid wrapper). Fixed by switching
   the hero layer to a flex container; verified char box 336×722 in a 628×780 stage
   and 194×418 in a 362×453 mobile stage.
2. Card-type stage name overlapped the poster bottom. Fixed by reducing card height
   to 69% and raising it with a 15% bottom margin; re-rendered and inspected 726.
3. Mobile capture was initially clipped because headless Chrome enforces a ~512 px
   minimum window width. Capture script now uses CDP `Emulation.setDeviceMetricsOverride`;
   mobile metrics confirm `scrollWidth = innerWidth = 390`.
4. Aura-off check ran during the opacity transition; CSS now hides visibility
   immediately and fades opacity only.

## I. Desktop/mobile review

- 1280: hero is the visual anchor; eight support cards form 2×4; character artwork
  fills the stage; portal labels and stage UI stay readable. No horizontal overflow
  (`scrollWidth = innerWidth = 1280`).
- 960/768: layout stacks stage above panel; stage keeps 4:5; roster stays two columns.
- 390: stage 362×453, character 194×418, name readable, controls full-width, roster
  2 columns; metadata inside roster cards is secondary (full data is in the panel and
  README table). No horizontal overflow.
- Dual units 735 and 751 show both fighters in every view; 751 remains framed card art.

## J. Player functionality (verified via CDP, values from `player-checks.json`)

| Control | Observed result |
| --- | --- |
| Initial state | `Motion running · SSGSS VEGITO`; character animation count 1, `playState = running` |
| Pause/Resume button | status `Motion paused`, class `stage paused`, animation `paused`, `aria-pressed=true` |
| Aura toggle | class `stage no-aura`, aura opacity fades to ~0, status `aura off`; toggles back |
| Intensity slider | output `1.5`, CSS `--intensity: 1.50`, particle count rises to 20 |
| Speed slider | output `2×`, `--t-pulse` becomes `3.50s`; particle durations scale |
| Roster selection | 726 loads `characters/726.webp` with `is-card`; 735 loads duo cutout |
| Pointer tilt | `--px=-0.165`, `--py=-0.236`, class `tilting`; reset to 0 on leave |
| Keyboard | arrows/Home/End move roster, Enter/Space native select, `P` toggles motion |
| Reduced motion | initial status `Motion paused … reduced-motion preference active`; animation `paused`; user may still resume |

## K. Performance and accessibility

- Player weight: `42 KB` HTML (CSS+JS inline, no dependencies). Selected artwork is
  one WebP (49–107 KB); all nine roster thumbnails total 802 KB and load lazily.
- README SVGs: 1.2 MB total for nine embedded artwork files (largest 206 KB); WebP
  assets total 802 KB. Motion uses transform/opacity only; blur is limited to 3 aura
  blobs in the player and none in the SVGs.
- Accessibility: visible `:focus-visible` outlines, `aria-pressed` on toggles,
  `aria-live` status, keyboard roster navigation, meaningful image alt text, stage
  `aria-label`, decorative layers `aria-hidden`, `prefers-reduced-motion` honored in
  both SVGs and player, controls still usable without animation.
- Console errors: none observed in CDP evaluations (all evaluated expressions
  succeeded; page loaded and scripts executed).

## L. Regression tests / validators

| Check | Result |
| --- | --- |
| `validate_legends_roster_v2.py` | PASS — 9 units, asset hashes, embedding, metadata |
| `validate_readme_media.py` | PASS |
| `validate_profile_assets.py` | PASS (all local README images valid) |
| `validate_character_metadata.py` | PASS |
| `validate_player_contract.py` | PASS (separate `player/index.html` contract untouched) |
| `validate_hero_rig.py` | PASS (cover rig untouched) |
| `validate_asset_provenance.py` | unchanged gate: REVIEW REQUIRED / release blocked pending rights (expected) |
| `validate_showcase.py` | FAIL as before — committed legacy `generated/character-showcase.svg` is stale; CI regenerates it before validation. Pre-existing, not caused by this pass. |

## M. GitHub Actions

Pushed to `main` as commit `98ee101` (rebased on the four automation telemetry
commits that landed in the meantime). Push-triggered workflows for that commit:

| Workflow | Run | Result |
| --- | ---: | --- |
| Live profile cards | 51537251011 | success |
| Validate profile artwork | 51537251090 | success |

Real GitHub README rendering (camo proxy, SVG CSS animation behavior) was **not**
visually inspected from this machine — status **PENDING**. Local harness screenshots
approximate GitHub README styling only. The live workflow did rewrite the
automatically generated telemetry cards after the push; the Legends roster SVGs and
player are not touched by that automation.

## N. Changed files

- `.github/scripts/import_legends_inputs.py` — v4 renderer, aura motifs, desktop/mobile
  stage metadata, asset audit fields.
- `assets/legends/*.svg` (9 files, regenerated).
- `data/legends-roster-v2.json` — `asset_audit` per unit, updated date.
- `player/legends.html` — rebuilt layered player, controls, keyboard/touch support.
- `README.md` — updated roster description and audit links.
- `docs/visual/roster-redesign-2026-12-24.md` + screenshots/checks folder.
- `tools/visual-qa/legends-roster-harness.html`, `tools/visual-qa/capture_legends.mjs`.

## O. Remaining blockers

1. **Rights review** — all nine units remain `blocked_pending_rights_review`. Visual
   completion must not be read as clearance.
2. **Real GitHub README rendering** — PENDING; SVG CSS animation and camo behavior
   must be checked on github.com.
3. **730 / 751 / 726 transparency** — no transparent master exists in the supplied
   bundles; segmentation was not attempted. A future high-resolution cutout source
   would upgrade them from Tier C to Tier B.
4. **Tier A rig** — not attempted; no separated body-part masters for the roster.
5. **Full-loop motion review** — CSS animations were verified as running/paused/
   resumed via `getAnimations()` and captured at frames; a human review of the whole
   loop in a live browser is still recommended.
6. `validate_showcase.py` local stale legacy SVG (pre-existing CI-order dependency).

## P. Objective visual quality scores (1–10, evidence-based)

No score reaches 9–10 because GitHub rendering is pending and three units have no
transparent master.

| Category | Score | Basis |
| --- | ---: | --- |
| Background separation | 7 | Six clean alpha cutouts; three card units intentionally framed, not cut out |
| Character presentation | 8 | Large artwork, pop-out framing, consistent stage and label panel across all nine |
| Aura motion | 8 | Nine distinct motifs, multi-layer; verified running and controllable |
| Character movement | 6 | Tier B float + parallax and Tier C float only; no anatomical rig (honestly documented) |
| Depth / pop-out | 7 | Portal break-out + pointer parallax verified; static screenshots cannot show motion depth |
| Typography | 8 | Unified scale and hierarchy; readable metadata |
| Graphic consistency | 8 | Shared frame, corner marks, chips, accent rules, aura grammar |
| Responsive design | 8 | 1280/900/768/390 captured; no overflow measured at 390/1280 |
| Player interaction | 8 | All controls verified functionally by CDP; keyboard/touch paths implemented |
| Overall portfolio presentation | 8 | Distinct visual signature inside an intact engineering profile |
