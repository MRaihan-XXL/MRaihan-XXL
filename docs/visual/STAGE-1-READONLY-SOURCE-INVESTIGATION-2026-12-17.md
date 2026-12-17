# Stage 1 Read-only Source Investigation Addendum
Date: 2026-12-17
Branch: feat/broly-visual-quality-gate-v1
Scope: read-only inspection of committed metadata and documentation. No application code, workflow, README, or visual assets changed.

## PRD availability
- Exact path PRD.md was checked on the feature branch and returned 404.
- GitHub repository file search for PRD.md returned no results (search indexes the default branch).
- Therefore PRD compliance cannot be asserted. Obtain or approve a canonical PRD and acceptance matrix before final release.

## Broly source evidence
- Character: Broly: Fury, DBL95-02L, character ID 730, canonical repository rarity LEGEND.
- Current repository cutout: assets/characters/cut_730.webp, 320x400.
- Source inspection records valid alpha but insufficient resolution for large hero; anatomical masks false, pivots not measured, frame occlusion not built.
- SHA-256 recorded in stage status: 50ece63b9da51b1290a4259178caa195192eceeb7692995a08459e5ed4240de0.
- Asset manifest says exact pose matches user reference, but source provenance review is false and animation scene was not inspected.
- Referenced assets/animatedarts/730/base/scene.json and sprite-layer paths are not present in the repository tree according to committed manifest notes.
- DB Legends Hub download endpoint is a research lead only; archive contents and terms remain unverified. Do not ingest into production without checking provenance, contents, and usage terms.
- Current 320x400 art is acceptable only for pose proof/compact preview. Do not upscale and present as original high-resolution art.

## Segmentation / rig evidence
- assets/prototypes/broly/rig.json is an unrigged schema shell with parts=[] and no occlusion groups.
- segmentation-annotations.template.json contains nine proposed regions, but polygons are empty, pivots null, assets null, and review flags false.
- The 3D pop-out concept exists, but its current source uses broad silhouette treatment rather than reviewed anatomical masks. It is not a completed anatomical rig.
- Production resolution gate is 900px short edge and 1400px long edge; current Broly source fails.

## Roster source evidence
- Current candidate list has four ULTRA and four LEGEND units; it is not validated as the objectively strongest eight by current meta.
- Repository audit recorded nine artworks (eight supporting cards plus SSB hero); zero passed the 900px short-edge / 1400px long-edge large-hero threshold.
- Recorded dimensions: seven 320x400, one 505x1053, one 629x1353. The largest is SSB Vegito ID554 at 629x1353.
- Candidate roster must be refreshed against dated live ranking/usage data before calling it "best eight". Keep canonical rarity values from the source; do not infer ULTRA/LEGEND LIMITED labels from promotional shorthand.

## Stage-status consistency defects
- STAGE-STATUS.json mixes different checkpoint dates/commits and uses contradictory stage labels.
- It describes anatomical rig and large hero as both stretch goals and blocked production gates.
- It records multiple preview/QA states without a single authoritative current gate summary.
- It records stale branch synchronization numbers (53 ahead) while the current compare at audit time reports 94 ahead, 0 behind.
- It labels stage-2 concept as rendered/persisted while the rig remains empty; these are distinct deliverables and must not be conflated.
- It records visual QA PASS for native web display, but this is not equivalent to anatomy, source fidelity, body animation, or final profile acceptance.

## New/confirmed root cause and action matrix
| Issue | Cause | Impact | Primary action | Fallback | Acceptance evidence |
|---|---|---|---|---|---|
| No canonical PRD | PRD.md absent from inspected branch; repository search empty | No reliable requirements traceability | Approve canonical PRD and requirement-to-test matrix | Label all compliance as unverified | Every requirement maps to evidence and test |
| Broly hero source too small | Exact-pose art is 320x400 | Upscaling softens art; anatomy detail unavailable | Locate lawful high-resolution exact-pose master and verify provenance | Keep current art as pose proof only | >=900px short edge, >=1400px long edge, alpha, checksum, rights record |
| Broly has no anatomical rig | Empty parts/pivots/masks | No independent body motion or authentic frame crossing | Annotate nine regions, pivots, z-order and occlusion; review rest pose | Static body + separately animated FX, labelled aura-only | Reviewed masks; exact rest-pose reconstruction; two or more true crossings |
| Animation source unavailable | Scene/sprite paths missing; external archive unverified | Cannot claim official game animation | Verify lawful source package and formats | Clearly labelled reference-guided motion | Provenance and frame-by-frame reference comparison |
| Roster source quality insufficient | No artwork passes large-hero resolution gate | Enlarged cards will look soft | Find approved higher-resolution art per unit | Keep individual cards at native scale | Per-card source gate and visual QA |
| "Best eight" not proven | Existing list is a candidate snapshot | Misleading ranking claim | Refresh current tier/usage data and define ranking formula | Editorial picks label | Dated evidence, transparent score, rationale |
| Stage status unreliable | Multiple stale/conflicting checkpoint fields | Work may resume from wrong point | Replace with one generated authoritative status model in a future implementation stage | Maintain append-only dated checkpoint notes | Branch SHA, source hashes, stage gates and artifacts agree |

## Current stage assessment
- Stage 0 engineering/design review: complete as documented.
- Stage 0B root-cause analysis: complete.
- Stage 1 source investigation: PARTIAL. Repository metadata and source gates inspected; no verified production master or licensed animation archive located.
- Stage 2 anatomical rig / approved pop-out still: BLOCKED.
- Stage 3 source-matched Broly body/aura animation: BLOCKED.
- Stage 4 SSB Vegito production rebuild: NOT READY; existing output is concept-level.
- Stage 5 eight-card showcase rebuild: BLOCKED on source quality and roster ranking evidence.
- Stage 6 data animation/playback: partial animated assets; true interactive Play/Pause remains separate work.
- Stage 7 responsive/accessibility/performance QA: incomplete.
- Stage 8 final PRD/security/visual review and merge: blocked.

## Next actions (read-only until user authorizes implementation)
1. Continue lawful source research for Broly exact-pose high-resolution art and animation data; verify terms before acquisition.
2. Inspect current eight units' source dimensions, alpha, source IDs and dated ranking evidence.
3. Produce a source-readiness matrix for Broly, SSB Vegito and eight roster units.
4. Draft canonical PRD/acceptance matrix from explicit user requirements; mark unresolved assumptions for approval.
5. Only after source and requirements gates pass, propose mask/rig tools and implementation sequence.
6. Do not change code/assets or merge until separately authorized and all relevant gates pass.

## Scope assurance
This addendum records findings only. No application code, workflow, README, configuration, or visual asset was modified.
