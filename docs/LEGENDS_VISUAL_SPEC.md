# Legends Visual Direction & Prototype Specification

**Version:** 1.0  
**Date:** 2026-12-18  
**Target:** GitHub profile hero + eight-card Legends Showcase  
**Status:** Stage 2 specification drafted; visual prototype not yet rendered.

## Goal lock

The profile's existing developer identity, live telemetry, project spotlight and technical sections remain intact. Only the Dragon Ball Legends presentation system is in scope.

The required visual result:
- Main hero: ULTRA SSGSS Vegito, DBL61-01U identity, half-body portrait.
- Reference direction: user-supplied Broly examples for energetic aura and layered composition.
- Eight supporting cards: four ULTRA and four LEGEND, with roster selection revalidated before release.
- Character artwork and aura must both move.
- Selected anatomy (hair/head/hand/forearm/elbow/shoulder, as the pose permits) visibly crosses the frame boundary.
- Play/Pause must control actual animation in a separate web player; README may show an autoplay preview and link to it.
- The result must be legible at desktop and mobile widths.

## Visual language

### 1. Hero composition

Canvas target: 1600 × 900 logical pixels, rendered at 2× for crisp edges.

Layer stack from back to front:
1. Deep blue/indigo atmospheric background with restrained gradient.
2. Distant energy haze and low-frequency glow.
3. Rear aura silhouette and thin energy filaments.
4. Rear card frame with bevel, corner details and subtle metallic edge.
5. Character half-body base layers (torso, rear arm, neck, head/hair base).
6. Independently masked foreground anatomy (hair tips, near hand/forearm, selected shoulder/upper arm).
7. Front frame rails that overlap the portrait but sit behind pop-out anatomy.
8. Contact shadows and narrow rim highlights at frame crossings.
9. Foreground particles and restrained energy sparks.
10. Identity typography and ULTRA/DBL metadata, kept outside the character silhouette.

The pop-out effect must be anatomical, not a global overflow trick: the crossing part needs a foreground mask, visible depth edge, contact shadow and a plausible attachment to the body. Avoid random rectangular crops through joints.

### 2. Character motion

Motion hierarchy:
- Primary: subtle pose/breath/weight shift, character-specific and low amplitude.
- Secondary: hair tips, cloth, shoulder/forearm or hand movement where source art permits safe separation.
- Tertiary: aura deformation, pulsing, arcs and particles.
- Camera/depth: restrained parallax, not a repeated bob/tilt of the complete character.

Do not animate a single flat cutout and label it articulated. If a pose cannot be separated safely, keep anatomy still and animate only layers that can be isolated without visible seams.

### 3. Aura design

- Aura silhouette must be irregular and character-specific.
- Use layered translucent shapes at different depth planes.
- Blue Vegito: cool blue/cyan core, brighter edge accents, sparse white-blue arcs.
- Broly reference direction: green energy mass with violet/purple secondary accents and aggressive outward flow.
- Avoid generic concentric radar rings, uniform circular loops, random debris overload or identical motion curves across all cards.
- Aura should react to the character's movement and remain behind the body except for intentionally foreground energy wisps.

### 4. Eight-card showcase

Desktop target: two columns × four rows or an equivalent featured responsive grid; do not keep the existing four tiny columns if character visibility suffers. Each card must show:
- Large upper-body/pose-aware portrait.
- Rarity and verified DBL ID.
- Individual aura palette and movement profile.
- At least one selective frame crossing when the art supports it.
- Accessible text fallback and reduced-motion static image.

Mobile target: one card per row with portrait occupying most of the card width. Labels remain readable without hover.

## Animation and player architecture

One canonical scene/timeline must drive:
- Character layers.
- Aura layers.
- Particles.
- Frame occlusion.
- GIF/WebP preview export.
- Interactive browser player.

The player should provide Play/Pause, scrubber, playback speed, loop toggle, keyboard controls and reduced-motion handling. It must never display a decorative play triangle that does not control playback.

Preferred implementation order:
1. Authorized source animation frames/rig data if permission and availability are verified.
2. User-supplied/commissioned layered art with manually authored 2.5D rig.
3. Conservative layered parallax using only cleanly isolated regions.
4. Static fallback with clear disclosure if a character cannot be animated safely.

No scraping, mirroring or bulk reuse of DBLegends.net content. Existing repository assets remain blocked from public release until asset-specific permission is evidenced or they are replaced.

## Prototype acceptance criteria (Vegito)

- [ ] Uses authorized/user-owned/commissioned source art.
- [ ] Half-body composition at 1600×900 logical canvas.
- [ ] At least two deliberately selected anatomy regions cross the frame edge.
- [ ] Crossing parts have correct z-order, contact shadow and rim highlight.
- [ ] No transparent holes, seams, detached joints or rectangular crop artefacts.
- [ ] Character motion is independently visible from aura motion.
- [ ] Aura has at least three depth layers and non-uniform movement.
- [ ] Player controls actually pause, resume, seek and change speed.
- [ ] README preview and player render from the same timeline.
- [ ] Desktop and mobile screenshots reviewed.
- [ ] Provenance and permission are recorded.

## Visual QA method

1. Render a 12–24 frame contact sheet and inspect every frame.
2. Compare silhouette bounds and anatomy pivots across frames.
3. Detect alpha holes at joints and frame crossings.
4. Check frame-to-frame motion energy separately for character and aura regions; both must show intentional movement.
5. Review at 100% scale and at GitHub README display scale.
6. Check reduced-motion behavior and keyboard accessibility.
7. Require human visual approval; structural CI alone cannot certify aesthetic fidelity.

## Stage 2 decision record

The supplied Broly screenshots are treated as a directional reference, not an asset source. The DBLegends site is treated as a manually viewed visual benchmark only. Exact replication of copyrighted game art or animation is not promised. The project targets a high-quality original recreation with the requested composition, energy language, and 3D pop-out behavior.
