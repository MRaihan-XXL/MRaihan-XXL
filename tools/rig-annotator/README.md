# Local Rig Annotator

A zero-dependency, browser-local annotation utility for preparing registered 2.5D character layers.

## Open

Open `index.html` in a modern desktop browser. Choose a local PNG, WebP, or JPEG master image. The image stays in the tab; the tool makes no network requests and has no upload endpoint.

## Source limits

- Maximum file size: 32 MB.
- Maximum canvas edge: 4096 px.
- Maximum total canvas size: 16 megapixels.
- Production master target: at least 900 px on the short edge and 1400 px on the long edge.
- Images below the production dimensions are allowed for layout studies, but must not be enlarged and treated as final production artwork.

## Workflow

1. Create an anatomy layer and trace its visible contour with polygon points.
2. Use the Finish polygon button to close the contour. Double-click is intentionally not used, avoiding accidental duplicate points.
3. Select Set pivot and click the actual visible joint center. The pivot must be inside the selected anatomy contour.
4. Select Draw pop-out mask and trace only the part of that anatomy region that should appear above the card's foreground frame. The mask's vertices and edge midpoints must remain inside the anatomy contour.
5. Export the annotation JSON, selected anatomy PNG, and selected pop-out mask PNG.
6. Repeat for other parts. Keep every PNG at the original full-canvas dimensions.
7. The exported JSON includes `compositor_mapping.layers` and `compositor_mapping.popout_passes` entries using the field names expected by `.github/scripts/character_scene_pipeline.py`. It also records recommended frame and pop-out z-indices, missing pivots, and required background/frame/aura layers.
8. Move the exported anatomy/mask PNGs into the paths shown in the JSON. Add actual background, foreground frame, and aura layers to a separate scene manifest. Keep the foreground frame z-index below the pop-out z-index and above the body layers.

## Important limitation

The tool extracts visible pixels only. It does not reconstruct hidden pixels under elbows, shoulders, wrists or other joints, and it does not create an animation rig automatically. The JSON mapping is a compositor integration scaffold, not a ready-to-render scene. Manually repair hidden joint pixels in an image editor, assemble the rest pose, and pass the reconstruction check in the compositor before animating.

This utility is an authoring aid, not a finished character scene or an official Dragon Ball Legends asset tool. Use only source images you own or are explicitly authorized to process and publish. Do not use it to process or redistribute DBLegends.net database content unless the administrators and relevant rights holders have expressly permitted the intended use.
