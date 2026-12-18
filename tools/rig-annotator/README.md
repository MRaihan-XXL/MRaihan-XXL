# Local Rig Annotator

A zero-dependency, browser-local annotation utility for preparing registered 2.5D character layers.

## Open

Open index.html in a modern desktop browser. Choose a local PNG, WebP, or JPEG master image. The image stays in the tab; the tool makes no network requests and has no upload endpoint.

## Workflow

1. Create an anatomy layer and trace its visible contour with polygon points.
2. Finish the polygon.
3. Select Set pivot and click the actual visible joint center.
4. Select Draw pop-out mask and trace only the part of that anatomy region that should appear above the card's foreground frame.
5. Export the annotation JSON, selected anatomy PNG, and selected pop-out mask PNG.
6. Repeat for other parts. Keep every PNG at the original full-canvas dimensions.

## Important limitation

The tool extracts visible pixels only. It does not reconstruct hidden pixels under elbows, shoulders, wrists or other joints, and it does not create an animation rig automatically. Use a licensed/owned source image; manually repair hidden joint regions in an image editor, assemble the rest pose, and pass the reconstruction check in the compositor before animating.

This utility is an authoring aid, not a finished character scene or an official Dragon Ball Legends asset tool. Do not use it to process or redistribute DBLegends.net database content unless the site's administrators and relevant rights holders have expressly permitted that use.
