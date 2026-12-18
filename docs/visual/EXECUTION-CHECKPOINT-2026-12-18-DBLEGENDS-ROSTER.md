# Execution Checkpoint — DBLegends Roster Source
Date: 2026-12-18
Repository: MRaihan-XXL/MRaihan-XXL
Branch: `feat/dblegends-roster-source-2026-12-18`

## Locked creative direction
- Keep Super Saiyan God SS Vegito (DBL61-01U) as the main hero.
- Keep Broly as the first high-detail 2.5D anatomy / frame-crossing benchmark.
- Keep eight support slots, with four ULTRA and four LEGEND units.
- Do not replace existing profile work or change the approved visual direction.
- The only source for LEGEND/ULTRA roster eligibility is the user's DBLegends filtered character page:
  `https://dblegends.net/characters?rar=LEGEND%2CULTRA`
- Do not use external tier lists, rankings, inferred strength scores, or a different game roster source to choose eligible characters.

## Source snapshot
DBLegends search-indexed catalogue evidence observed 2026-12-18:
- ULTRA: 32 units.
- LEGEND: 17 units.
- Total: 49 units.

The snapshot also records the site's separate rarity pages:
- ULTRA: `https://dblegends.net/trait.php?id=12003`
- LEGEND: `https://www.dblegends.net/trait/12004`

Counts are time-sensitive. The source catalogue can change when units are added or rarity data is updated. The exact user-provided filter URL remains canonical.

## Current selected profile roster
The existing nine-character configuration is retained, not silently replaced:
- Hero: Super Saiyan God SS Vegito — DBL61-01U — ULTRA.
- ULTRA support: Super Saiyan God SS Gogeta (DBL54-05U), Legendary Super Saiyan Broly (DBL51-03U), Ultra Instinct -Sign- Goku (DBL66-04U), Super Saiyan Goku (DBL85-01U).
- LEGEND support: Broly: Fury (DBL95-02L), Super Saiyan God SS Vegeta (DBL100-01L), Majin Vegeta (DBL102-02L), Super Vegito (DBL92-01L).

The source manifest preserves IDs, card codes, names, rarity, role and detail URLs. It explicitly makes no "strongest eight" claim: the user-specified source is a rarity roster, not a usage tier ranking.

## Implementation in this branch
1. `data/characters.json`
   - Dataset version advanced to 7; exact user-provided filtered URL is now the source-site value.
   - Rarity terminology is fixed to ULTRA / LEGEND, with no LR shorthand.
   - The license note now explicitly says attribution is not permission and public release requires rights evidence or replacement assets.
2. `data/dblegends-roster-source-2026-12-18.json`
   - Pins the exact user-provided filter URL.
   - Records observed rarity counts and source scope.
   - Records the retained hero + eight support roster.
   - Separates roster eligibility from artwork rights.
3. `.github/scripts/validate_dblegends_roster.py`
   - Checks the exact canonical source URL and count arithmetic.
   - Checks 1 hero + 8 supports and 4 ULTRA + 4 LEGEND distribution.
   - Checks IDs, codes, names, rarity, roles and detail URLs against `data/characters.json`.
   - Verifies rarity suffix in card codes and locks the Vegito hero.
4. `data/roster-ranking-snapshot-2026-12-18.json`
   - Preserved for historical audit only and explicitly marked superseded for roster selection; it must not drive character eligibility or ranking.
5. `.github/workflows/validate-profile-artwork.yml`
   - Compiles and runs the new roster validator before artwork generation.

## Latest branch state
The previous tier-ranking snapshot is explicitly archival and excluded from roster selection. The `characters.json` metadata points to the exact user-provided filter URL and no longer implies that attribution alone grants artwork rights. PR #18 is open as a draft. The roster/artwork validation workflow passed on the latest source-metadata commit (`50192714142`). The Live Profile Cards workflow also completed successfully (`50192694434`): hero/showcase generation, SVG/Python validation, artifact upload, live SVG rendering, Developer Intelligence collection, and generated-assets push all passed. The generated-assets bot commit is `f4d365ab52840ab23b5ae126c5fdd8a75b50ebe3`; it modified `assets/cover-editorial.svg` and `assets/intel-dashboard-animated.gif`. Preview artifact `legends-showcase-preview` (about 10.3 MB) is retained until 2026-12-25. The canonical roster source remains the exact DBLegends filter URL above.

## Existing player hardening result
PR #17 head `3a0733daeb28ffb9ef3ec28766c7524b89589f63` completed GitHub Actions successfully on 2026-12-18. JavaScript syntax, Python compilation, asset provenance inventory, player contract, artwork generation and SVG/showcase validation all passed.
PR #17 remains a draft and has not been merged.

## Release blockers and next steps
1. Inspect the uploaded preview artifact visually; automated SVG validation does not establish likeness, anatomy, frame-crossing quality or animation smoothness.
2. Build Broly's approved high-resolution still compositor, then anatomy layers and motion.
4. Apply the validated visual pipeline to SSB Vegito and the eight support units.
5. Connect the player to real rendered frame sequences; no fake scene manifest.
6. Perform browser tests and desktop/mobile visual QA.
7. Resolve permission evidence for every bundled game artwork asset before public release. The current provenance audit reports 0 of 9 rights-cleared assets; a roster listing is not a license.
8. Update README only after the final visual and responsive review.

## No-false-completion rule
A passing roster validator confirms metadata consistency, not artwork rights, character likeness, animation quality, or final profile completion. Keep the PR open until the complete CI workflow passes. Do not merge the artwork into public release while the provenance gate remains blocked.
