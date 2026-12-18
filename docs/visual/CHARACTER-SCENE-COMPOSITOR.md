# Registered-Layer 2.5D Character Compositor

Status: reusable pipeline implemented; no character-specific scene is approved or installed.

## Purpose

This compositor preserves the existing profile structure and supplies the missing technical stage between a rights-cleared source illustration and the existing frame player. It is asset-agnostic: it does not fetch, scrape, mirror, or derive art/data from a character database.

The first production scene remains Broly as the anatomy / frame-crossing benchmark. SSB Vegito remains the main profile hero. The eight-character Showcase remains a later stage after the first rig and visual acceptance gate pass.

## Required depth order

The scene manifest controls z-order. The intended composition is:

1. Background and rear atmospheric energy.
2. Rear particles and lightning.
3. Registered anatomy layers (torso, far arm, head/hair back, near arm/hand).
4. Rear frame / card structure.
5. Foreground frame sections.
6. Selected pop-out passes: only the approved mask area of a real anatomy part is redrawn above the foreground frame.
7. Front aura accents, impact particles and highlights.

A pop-out pass uses the exact same registered anatomy layer and transform as its body pass, but applies a separately authored full-canvas mask. This produces real occlusion ordering; it is not a broad polygon or an enlarged full-image sticker.

## Manifest contract

The renderer accepts a JSON scene manifest with:
- schema_version, a stable scene_id, and title;
- registered canvas width and height;
- timeline FPS, frame count and loop policy;
- local full-canvas transparent layer assets and z indices;
- optional parent relationships (validated as an acyclic graph);
- independent animation tracks keyed by frame;
- explicit pop-out passes with a mask and z index above every foreground frame;
- optional rest-pose reconstruction reference and numeric error limits;
- optional requirements for independent body and aura movement.

All asset paths are repository-relative and restricted to local PNG, WebP, JPG or JPEG files. Path traversal, absolute paths, URL schemes, query/hash suffixes, unsupported formats, missing assets, wrong dimensions, malformed keyframes, invalid z-order and excessive motion are rejected.

## Rig authoring requirements

For each permitted master image:
- trace visible anatomy boundaries; do not cut rectangles through joints;
- export each part on the same full-canvas registered coordinate system;
- preserve original pixels and record the actual pivot in source-canvas coordinates;
- reconstruct only hidden joint pixels that are necessary for the intended motion;
- create a distinct mask for each genuine foreground crossing;
- keep a copy of the unmodified source for rest-pose reconstruction;
- inspect face, costume, silhouette and all limb connections at 100% zoom.

Do not invent hidden anatomy. Do not animate until the reconstructed rest pose passes the source comparison.

## Motion rules

- Body parts and aura are independent tracks.
- Each track has frame-based keyframes and uses linear or smoothstep interpolation.
- Motion is constrained by per-scene translation, rotation and scale limits.
- A scene may require at least one animated anatomy track and one animated aura track.
- The renderer exports deterministic PNG frames, a poster and an optional GIF preview.
- The GIF exporter has a 24-million-pixel total frame budget. Larger scenes should export PNG frames and be encoded with an external video workflow after profiling, rather than retaining an unsafe number of full-resolution frames in memory.

## QA included

The synthetic test suite creates only abstract shapes and verifies:
- same-canvas registration;
- frame-front occlusion and masked anatomy appearing above the frame;
- independent body and aura tracks;
- exact rest-pose reconstruction;
- rejection of traversal paths, parent cycles, excessive movement and invalid pop-out z-order.

The synthetic fixture is a compositor test, not character artwork and not a substitute for final human visual review.

## Accuracy and acceptance target

The project target remains very high visual resemblance to the exact Dragon Ball Legends unit selected by the owner. A numeric 98% similarity is not claimed by this code. It must be supported by a human-reviewed comparison at matched crop/scale against a reference that may lawfully be used for the intended work. Review separately:
- character identity, pose, face, hair, costume and proportions;
- aura silhouette, direction, color, lightning and timing;
- foreground/rear occlusion and contact shadows;
- body movement independent of FX;
- loop continuity, responsive crop, edge quality and readability.

## Rights and source boundary

The existing DBLegends.net Terms of Service (last updated 2026-10-27) prohibit automated access/scraping and prohibit use of its database/content to feed AI answers or build datasets. They also state that listing an asset does not grant rights to redistribute the underlying game artwork. Do not use this pipeline or an AI assistant to ingest that site's database, API, card renders or animation data. Do not publish game art extracted from any source without permission that covers the intended use.

Use the database manually only within its allowed personal-use terms; ask its administrators for additional written permission where needed. For production assets, use user-owned/licensed art, a commission with clear written rights, or an original asset with a documented provenance. Keep a visible source link where appropriate, but do not treat attribution as permission.

## Current status

- Compositor core: implemented.
- Synthetic mask / z-order / rest-pose tests: implemented and wired into CI in this branch.
- Production scene: not installed.
- Broly anatomical masks and pivots: not approved.
- Broly movement/aura choreography: not implemented in a scene.
- Vegito and eight supporting character scenes: not implemented.
- Player runtime: already merged to main; no scene.json is installed because no approved frame sequence exists.
