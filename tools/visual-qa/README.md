# Local Visual Reference QA

A browser-local visual comparison and human review utility for the Project SANG PANGERAN profile artwork.

## Open

Open `index.html` in a modern desktop browser. The tool has no external dependencies, upload endpoint, network API calls, or remote image references. Both selected images stay in the browser tab.

## Reference workflow

1. Open the specific DBLegends character page manually in your own browser.
2. Where permitted by the site terms, make or select an individual screenshot for private personal review and preserve the page URL.
3. Open the candidate render locally.
4. Compare side-by-side, overlay or difference map.
5. Align candidate scale and X/Y offsets using landmarks such as hair tips, eye line, shoulders, wrist/knuckles and the frame intersection.
6. Rate every visual dimension honestly from 0 to 5 and clear every critical veto gate.
7. Export the comparison PNG or human-review JSON to your own device. Do not publish reference screenshots/reports unless the relevant permissions allow it.

The URL field is only stored as text in the exported report. This utility does not navigate to it, fetch it, scrape the catalogue, download art, or send either image to an AI model or any server.

## Weighted human rubric

The score weights are:
- Identity and exact form: 20%.
- Face/head/hair silhouette: 15%.
- Costume and identifying details: 12%.
- Pose/anatomy/foreshortening: 15%.
- Palette, lighting and materials: 10%.
- Aura/lightning/particles: 12%.
- Frame break/depth/occlusion: 12%.
- Motion and loop continuity: 4%.

A score of 98/100 means the reviewer assigns at least 4.9/5 on the weighted average and every critical veto gate is clear. This is a human assessment rubric, not an AI score, computer-vision similarity score or objective pixel-match percentage.

## Local safety limits

- Maximum selected file size: 32 MB.
- Maximum image edge: 4096 px.
- Maximum total image area: 16 megapixels.
- Accepted formats: PNG, WebP and JPEG.

## Rights and source boundary

DBLegends.net Terms permit personal reading and linking to individual pages, but prohibit automated scraping/crawling/bulk download/mirroring and prohibit using its database/content as AI input, AI training/testing/validation material or datasets. The listing of third-party game artwork does not grant redistribution permission.

This tool is intentionally a manual, local-only comparator. Do not upload DBLegends screenshots or assets to an AI tool, do not automate requests to the DBLegends site, and do not commit proprietary screenshots/artwork to the public repository. Use only candidate artwork that you own or are authorized to process and publish.

The visual target remains very high resemblance to the exact DB Legends unit, but 98% is not claimed until the owner completes and records a human review under the rubric.
