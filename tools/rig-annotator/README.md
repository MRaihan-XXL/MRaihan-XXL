# Local Rig Annotator

A zero-dependency, browser-local annotation utility for preparing registered 2.5D character layers.

## Open

Open the utility through a local HTTP server (for example `python -m http.server 8000` and visit `http://127.0.0.1:8000/tools/rig-annotator/`) or another secure context. Choose a local PNG, WebP, or JPEG image. The image stays in the tab; the tool makes no network requests and has no upload endpoint. SHA-256 template import requires browser Web Crypto, which is available in secure contexts such as localhost and HTTPS.

## Source limits

- Maximum file size: 32 MB.
- Maximum canvas edge: 4096 px.
- Maximum total canvas size: 16 megapixels.
- Production master target: at least 900 px on the short edge and 1400 px on the long edge.
- Broly production-template import accepts PNG or WebP only, matching the source-intake gate and preserving alpha; JPEG can be opened for a visual/layout study but cannot be used for the checksum-bound Broly production import.
- Images below the production dimensions are allowed for layout studies, but must not be enlarged and treated as final production artwork.

## Workflow

1. Load the exact permitted production master image locally.
2. For Broly, select **Import Broly anatomy template JSON** and load the annotation template from the approved-source GitHub Actions review artifact.
3. The importer checks the template type, Broly character ID, approved source path, exact source SHA-256, canvas dimensions, all nine required part IDs and z-index values. A checksum or dimension mismatch leaves the current annotations unchanged.
4. Select a preset layer and use **Create anatomy layer** to trace or replace its visible contour. The nine preset layers are hair/head foreground, head/face, forward fist, near forearm, far arm, torso, waist fur, lower body and legs.
5. Use the Finish polygon button to close each contour. Double-click is intentionally not used, avoiding accidental duplicate points.
6. Select Set pivot and click the actual visible joint center. The pivot must be inside the selected anatomy contour.
7. Select Draw pop-out mask and trace only the part of that anatomy region that should appear above the card's foreground frame. The mask's vertices and edge midpoints must remain inside the anatomy contour.
8. Export the annotation JSON, selected anatomy PNG, and selected pop-out mask PNG.
9. Repeat for other parts. Keep every PNG at the original full-canvas dimensions.
10. The exported JSON includes `source_sha256`, `compositor_mapping.layers` and `compositor_mapping.popout_passes` entries using the field names expected by `.github/scripts/character_scene_pipeline.py`. It also records recommended frame and pop-out z-indices, missing pivots, and required background/frame/aura layers.
11. Move the exported anatomy/mask PNGs into the paths shown in the JSON. Add actual background, foreground frame, and aura layers to a separate scene manifest. Keep the foreground frame z-index below the pop-out z-index and above the body layers.

The import uses browser Web Crypto to verify the exact source-file bytes. A browser without `crypto.subtle` may still open and annotate images manually, but production-template import is disabled because the source checksum cannot be verified.

## Important limitation

The tool extracts visible pixels only. It does not reconstruct hidden pixels under elbows, shoulders, wrists or other joints, and it does not create an animation rig automatically. The JSON mapping is a compositor integration scaffold, not a ready-to-render scene. Manually repair hidden joint pixels in an image editor, assemble the rest pose, and pass the reconstruction check in the compositor before animating.

This utility is an authoring aid, not a finished character scene or an official Dragon Ball Legends asset tool. Use only source images you own or are explicitly authorized to process and publish. Do not use it to process or redistribute DBLegends.net database content unless the administrators and relevant rights holders have expressly permitted the intended use.
