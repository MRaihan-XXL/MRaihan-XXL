# Broly Visual Quality Gate — Prototype v1

Status: specification / implementation gate  
Target branch: `feat/broly-visual-quality-gate-v1`  
Base: `main`

## Objective

Build one production-quality Dragon Ball Legends-inspired Broly prototype before applying the pipeline to the SSB Vegito hero and the eight-card Legends Showcase. The prototype is not considered complete merely because a GIF exists or the character/aura moves.

## Non-negotiable visual requirements

1. **Character source fidelity**
   - Use a verified, high-resolution source artwork for the exact selected Broly unit.
   - Preserve the source pose, anatomy, face, costume, silhouette, and characteristic details.
   - Do not redraw, regenerate, stretch, or invent anatomy to fill missing pixels.
   - Record the exact DBL unit ID, rarity, source URL, source dimensions, license/usage notes, and checksum in an asset manifest.
2. **Layered character cutout**
   - Keep a complete original-alpha master.
   - Create individually masked layers only where the source supports clean separation: hair/head, torso, near arm/hand, far arm, lower body/legs, and any additional clearly separable foreground element.
   - Repair occluded pixels only when necessary for the intended motion and only from defensible visual evidence. Never fabricate hidden anatomy.
   - Store pivot, anchor, depth order, mask bounds, and source coordinates per layer.
3. **True frame-crossing 2.5D composition**
   - Use a rear frame behind the character and a foreground frame/mask in front of selected character regions.
   - At least two deliberate silhouette crossings (e.g. hair and forward hand/arm) must be visible at desktop and mobile sizes.
   - Add contact shadows, restrained rim light, and depth separation. Do not use a global glow as a substitute for depth.
4. **Character-specific aura**
   - Build from observed reference motion: silhouette, flame tongues, energy direction, color palette, lightning cadence, and intensity.
   - Aura is independently animated from the character.
   - Avoid generic circular rings, uniform orbiting lines, random debris, and repeated stock particle patterns unless visible in the selected reference.
5. **Body motion**
   - Animate only explicitly separated layers using authored pivots and conservative ranges.
   - Motion should communicate idle/energy tension, not make the character float as one flat sticker.
   - No visible seams, detached joints, mask halos, wobble, or anatomy distortion.
6. **Playback and delivery**
   - README-compatible output must autoplay and loop without a fake Play button.
   - If actual Play/Pause is required, provide a companion HTML demo with video controls; README embeds remain autoplay media.
   - Preserve a high-quality static fallback and respect reduced-motion preferences.

## Pipeline architecture

- `assets/prototypes/broly/source/`: immutable source master and provenance manifest.
- `assets/prototypes/broly/layers/`: transparent PNG/WebP masks with consistent canvas coordinates.
- `assets/prototypes/broly/rig.json`: pivots, layer order, bounds, and per-part motion constraints.
- `assets/prototypes/broly/reference/`: approved reference stills / contact sheets used for visual comparison.
- `.github/scripts/build_broly_prototype.py`: deterministic composition generator.
- `.github/scripts/validate_broly_prototype.py`: structural, alpha, geometry, and animation checks.
- `generated/broly-prototype.svg` and `assets/broly-prototype-animated.gif`: generated deliverables.

Do not modify the production README hero or existing Vegito/Showcase assets during the Broly prototype gate. Promote only after approval and passing validation.

## Root-cause corrections required

| Existing failure mode | Root cause | Required correction |
| --- | --- | --- |
| Character looks static while aura moves | Static fallback cutout is still used by the showcase renderer | Require a validated Broly rig for the prototype; fail closed if layers are missing |
| Pop-out looks like a crop | One clip path is not enough to model foreground/background occlusion | Separate rear frame, character body, and foreground frame occluders with explicit masks |
| Aura looks generic | Procedural energy is authored without a reference-matching review loop | Build a per-character motion reference sheet and tune shape/timing against it |
| Motion looks like a sticker | Whole-image hover transforms dominate | Use independent pivots and small articulated movement on separated parts |
| Small showcase art | Fixed card geometry and conservative artwork bounds | Rework card art area and crop/scale rules after the prototype proves the rig |
| Animation claims exceed actual behavior | Structural tests check classes/frames but not visual quality | Add rendered frame contact sheets and human visual approval gate |

## Automated acceptance tests

The validator must fail the build if any of the following is false:

- Source master exists, checksum matches manifest, dimensions meet the agreed minimum, and alpha is valid.
- Every rig layer exists, shares the master canvas coordinate system, and has a valid pivot and mask.
- At least two explicit foreground crossings are defined and intersect the frame boundary by a measurable amount.
- SVG parses; all IDs are unique; all referenced local assets exist.
- Animation has at least 24 meaningful frames (not merely duplicate frames), correct loop continuity, and no empty/opaque-corner regressions.
- Character layer motion and aura motion are independently observable across the rendered frame sequence.
- Output dimensions, palette, alpha, and file size stay within configured budgets.
- Static fallback is present and reduced-motion behavior remains usable.
- A generated contact sheet is saved for manual comparison.

## Visual approval gate

A human reviewer compares the prototype with the approved Dragon Ball Legends reference at the same crop and scale. Score each dimension from 0–5:

- character identity / silhouette
- anatomy and pose fidelity
- aura silhouette / palette
- aura timing / energy behavior
- 2.5D frame-crossing illusion
- layer integration / shadow / lighting
- motion smoothness / loop quality
- legibility at README desktop and mobile widths

Promotion is blocked if any dimension scores below 4/5 or if any critical artifact (mask seam, wrong anatomy, broken loop, crop, or missing frame crossing) remains. The aspirational “98%” target is treated as a visual-review goal, not an automatically guaranteed metric.

## Rollout sequence

1. Validate source and provenance.
2. Produce layered Broly cutout and rig manifest.
3. Render still composition and approve silhouette / frame crossings.
4. Add aura choreography and approve static frames.
5. Add articulated motion and render contact sheet / GIF.
6. Run automated validation and manual desktop/mobile review.
7. Only then port the proven rig/compositing approach to SSB Vegito.
8. Only after Vegito approval, redesign the eight-card Showcase and then animate Developer Intelligence.

## Safety and integrity constraints

- Never claim official 1:1 game animation unless the source animation data and output have been directly compared.
- Do not bypass access controls or scrape restricted services. Use lawfully accessible references and assets; keep provenance.
- Do not replace original character art with AI-generated approximations when exact DBLegends fidelity is the requirement.
- A failed visual gate is a failed build, even if Python compilation and SVG parsing pass.
