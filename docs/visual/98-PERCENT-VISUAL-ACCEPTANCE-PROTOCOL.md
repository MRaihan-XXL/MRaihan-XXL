# 98% Visual Acceptance Protocol — Dragon Ball Legends-Inspired Profile

## Purpose

This protocol defines what the owner's aspirational 98% visual-match target means for the SSB Vegito hero, Broly 2.5D benchmark, and eight-character Showcase. It is a human review target, not an AI-generated confidence score or an automatic claim.

The GitHub profile's existing layout and visual structure remain the product. Supporting applications are local authoring and review tools only; they must not replace that architecture.

## Reference handling

The owner may personally open the requested DBLegends character filter and individual character pages in a browser:
- Main reference filter: https://dblegends.net/characters?rar=LEGEND%2CULTRA

The DBLegends.net Terms of Service last updated 2026-10-27:
- allow personal reading and linking to pages;
- allow an individual page, screenshot, or gameplay clip to be shared with a clear link back;
- prohibit automated scraping, crawling, bulk downloading, mirroring, and automated requests;
- prohibit use of the database/content to train, validate, or test AI/ML/LLM/generative AI, to build datasets/embeddings, or to feed AI answers;
- say site availability does not grant redistribution rights to third-party Dragon Ball artwork, models, or animation.

Consequently:
1. Do not fetch, scrape, crawl, mirror, download, or hotlink the DBLegends catalogue/API/assets in build scripts, CI, or AI workflows.
2. Do not upload DBLegends screenshots, data, card renders or animation to an AI assistant or AI image tool for analysis, extraction, transformation, training, testing or generation.
3. The owner can manually view an individual unit page and use an individual screenshot as a private personal-use visual reference in a local/offline comparison tool. Keep a clear source URL in local review notes.
4. Do not commit screenshots, game sprites, card art, audio, animation clips, or derivative source files into the public repository unless the applicable rights holders authorize that publication.
5. If written permission is later obtained, record its scope, permitted operations, permitted outputs, attribution requirements, and evidence before changing these restrictions.

This protocol records the owner's exact source preference without asking an AI system to ingest source content it is not permitted to process.

## Weighted human-review rubric

Each dimension is rated by a human reviewer from 0 to 5. The weighted result is:

`weighted score = Σ(weight × rating / 5)`

| Criterion | Weight | Review questions |
|---|---:|---|
| Correct character identity and form | 20% | Is it the exact selected unit/form, not another version or generic substitute? |
| Face, head and hair silhouette | 15% | Do face proportions, expression, hair volume and silhouette read correctly? |
| Costume and identifying details | 12% | Are outfit, armor, accessories, colors and signature details consistent? |
| Pose, anatomy and foreshortening | 15% | Are the half-body crop, limbs, fist, joints, proportions and perspective convincing? |
| Palette, shading and material | 10% | Do base colors, highlights, shadows, glow and material response match the reference direction? |
| Aura, lightning and particles | 12% | Does the unit have its own energy silhouette, direction, cadence and impact behavior? |
| Frame break, depth and occlusion | 12% | Does the torso stay behind the frame while only intended anatomy crosses in front, with contact shadows and no halos? |
| Motion and loop continuity | 4% | Do anatomy and FX move independently, with no jumps, detached parts or loop hitch? |

A weighted score of 98/100 requires a weighted average rating of at least 4.9/5. This is intentionally stringent. The number is only a human rubric result; it is not a pixel similarity percentage, machine-vision score, or guarantee.

## Critical veto defects

Any of these defects means the scene fails regardless of the numeric rubric:
- wrong character, rarity/form, hair form, costume, or major pose;
- missing or invented limbs, extra fingers, duplicated/ghost limbs, broken anatomy;
- visible mask halos, joint gaps, unregistered layers, flicker or torn edges;
- fake pop-out where the entire flattened character simply enlarges above the card;
- body motion that is only a whole-image drift while claiming articulated movement;
- generic aura copied across multiple characters by recoloring only;
- a fake Play button or player scene without real frame assets;
- missing attribution/permission evidence for an asset intended for public distribution.

## Review setup

For every comparison:
1. Use the same individual character/form and a manually chosen still or pose.
2. Match crop, orientation and subject scale. Record if the source and candidate differ in dimensions.
3. Align recognizable landmarks manually: hair tips, eye line, shoulder contour, wrist/knuckle position and torso/frame intersection.
4. Inspect side-by-side at fit-to-view and at 100% zoom.
5. Inspect a semi-transparent overlay for contour drift; inspect a difference view only as a navigation aid, not as a similarity score.
6. Review the frame crossing separately from the underlying anatomy.
7. For animation, inspect a contact sheet frame-by-frame and judge the body's motion separately from aura/particles.
8. Have the owner sign off on each final character and target device size.

## Acceptance gates by stage

### Broly first visual benchmark
- Half-body composition approved.
- Hair/head silhouette and forward hand/fist have real independently masked crossings above the foreground frame.
- Torso and non-crossing body regions remain behind the front frame.
- Rest pose reconstructs the source with no seams.
- Body, aura and lightning have separate tracks.
- Critical veto defects: none.

### SSB Vegito main hero
- Exact established hero identity and costume retained.
- The original profile composition remains recognizable; no wholesale page redesign.
- Individual body/FX treatment and cyan/blue aura are not copied from Broly.
- Critical veto defects: none.

### Eight-character Showcase
- Exactly eight selected slots remain visible in the existing profile structure.
- Cards are large enough to read at desktop and mobile breakpoints.
- Character-specific crop, frame crossing, aura and motion are reviewed individually.
- Do not call them "strongest" based on a rarity catalogue. Rarity eligibility and power ranking are different claims.

### Final profile release
- Desktop and mobile screenshots reviewed.
- Animated GIF and real player frame sequence are both tested.
- Player controls demonstrably control real frames.
- Performance budget and reduced-motion behavior pass.
- Public-art provenance gate passes.
- Owner approval recorded.

## No-false-completion rule

A successful render, green CI check, passing pixel test, or high self-assigned score is not proof of 98% resemblance. Only a documented human review under this protocol may record a result, and a critical veto defect always overrides a numeric score.
