# Visual pipeline execution log — 2026-12-17

## Current checkpoint
- Working branch: `feat/broly-visual-quality-gate-v1`
- Parent checkpoint: `125bd4ba0cd16009c0c3ffabf67dc927d2ac15e2`
- Baseline: `main` at `20897d9f9fb9a1e667ff006c5b3248a2d98b3bf4`
- Scope: Broly prototype first; then SSB Vegito; eight-card Legends Showcase; Developer Intelligence animation; integration QA.
- Production assets and README have not been replaced. Nothing is merged to `main`.

## Confirmed progress
- Stage 0 audit/specification: complete.
- Broly identity/pose: verified as Broly: Fury, LEGEND, DBL95-02L, character ID 730. The forward-fist pose matches the user's supplied reference.
- Source inspection: successful; source alpha is valid.
- Preparation workflow: completed successfully in GitHub Actions run [50070205033](https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50070205033).
- Review artifact: `broly-segmentation-review-1`, artifact ID `17122693769`, expires 2026-12-31.
- Persistent records: `PROFILE-VISUAL-ROADMAP.md`, `BROLY-PROTOTYPE-QUALITY-GATE.md`, `BROLY-SEGMENTATION-STAGE.md`, `BROLY-STAGE-2-MOTION-BRIEF.md`, `asset-manifest.json`, `source-inspection.json`, `segmentation-annotations.template.json`, and `rig.json`.

## Evidence and blockers
- Source master currently in repo: `assets/characters/cut_730.webp`, 320 × 400 px.
- Alpha extrema: 0–255; visible bbox: [5, 52, 311, 346]; visible occupancy: 0.419836; semi-transparent visible fraction: 0.092372.
- The source is acceptable for pose proof / preview only, not a large hero master.
- Anatomical masks: not created.
- Pivots: not measured.
- Rig: unrigged schema template only.
- Frame-crossing composition: not built.
- Body animation and character-specific aura: not built.
- Repository metadata references candidate animation files under `assets/animatedarts/730`, but those paths are absent from the checked-in repository tree. Do not treat them as acquired source files.
- A third-party download lead exists at DBLegendsHub, but package contents and reuse terms have not been verified. It is not an approved pipeline dependency.
- Official Bandai Namco Broly character page and character spotlight are verified as factual/visual references, not reusable extracted art assets.

## Next actions — ordered, with exit gates
1. **Acquire a usable source master**: locate an exact-pose, higher-resolution transparent Broly: Fury DBL95-02L asset with source provenance and usage review. Preserve original bytes and checksum. Do not upscale the 320 × 400 preview as a replacement.
2. **Segment and register**: create full-canvas masks for hair/head, forward fist/hand, near forearm, far arm, torso, waist fur, lower body, and legs. Record pivots from visible anatomy, z-order, occlusion, and any hidden-pixel reconstruction separately.
3. **Rest-pose reconstruction gate**: recomposite all masks at rest and compare against the untouched master. Fail if there are seams, missing pixels, halos, incorrect silhouette, or guessed anatomy.
4. **2.5D still gate**: build rear frame, character body, and foreground frame occluders. Require at least two measurable silhouette crossings (hair and forward fist/forearm), contact shadows, and controlled rim light. Review desktop and mobile crops.
5. **Aura reference study**: document flame silhouette, direction, color, lightning cadence, intensity, and timing from lawful references. Keep body and aura animation tracks independent. Label any recreation as reference-guided unless original animation data and permissions are verified.
6. **Motion gate**: animate only reviewed layers and pivots; render at least 24 meaningful frames; inspect contact sheet and loop seam; verify character motion and aura motion independently; retain static fallback.
7. **Only after Broly approval**: port the proven pipeline to SSB Vegito DBL61-01U / ID 554; then redesign eight supporting cards; then animate verified developer metrics.
8. **Release gate**: run automated checks plus human visual review at actual GitHub README desktop/mobile widths. Do not promote to `main` until all gates pass and the user approves the visual proof.

## Mandatory problem-solving record
Every new issue must include: root cause, impact, primary solution, files/architecture to change, fallback if blocked, and objective validation. No problem-only reports.

## Accuracy and integrity
- 100% fidelity is the user's desired acceptance target, not a promise that can be made before source comparison and approval.
- Never claim exact in-game animation reproduction without verified original animation source and frame-by-frame comparison.
- Do not use generated substitute anatomy or guessed joints to imitate exact character artwork.
- Keep all phase data, source provenance, checksums, masks, rig, rendered previews, QA results, and approvals in the repository.


## Stage 1 source gate and intake verification
- Commit: `dd7b34f9f15cbc3603c5f430054e6bd9a891c22b`.
- GitHub Actions run #13: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50072785546 — completed successfully.
- Artifact: `broly-segmentation-review-13`, ID `17124629612`, retained until 2027-01-16.
- Verified report: source `assets/characters/cut_730.webp`, role `pose_proof_fallback`, dimensions 320 × 400, SHA-256 `50ece63b9da51b1290a4259178caa195192eceeb7692995a08459e5ed4240de0`.
- Production resolution gate: BLOCKED (short edge 320 < 900; long edge 400 < 1400). This is the expected correct outcome, not a workflow failure.
- Source intake path is now prepared: `assets/prototypes/broly/source/master.png`, `master.webp`, or `master.tif`; the workflow prefers these exact-pose candidates and falls back to the old low-resolution preview only for annotation preparation.
- Added candidate eight-character roster document: `docs/visual/SHOWCASE-ROSTER-CANDIDATES.md`. It preserves four ULTRA + four LEGEND entries from the repository dataset; the final roster still requires live database revalidation and art QA.


## Final visual pipeline QA — run #28 (2026-12-17)
- GitHub Actions run: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50080493430 — SUCCESS.
- Artifact: `broly-segmentation-review-28` (ID `17130385911`), retained through 2027-01-16.
- Broly native web card: 960 × 720, 24 frames, 100 ms/frame, 2.75 MB; source cutout remains 320 × 400 at 1.0x scale. Native web display gate PASS; large hero master remains BLOCKED.
- SSB Vegito hero concept rendered: 1280 × 960, 24 frames.
- Eight-character editorial roster rendered: 1280 × 850, 20 frames. Cards now trim transparent margins and restore the upper alpha silhouette over the frame to create visible pop-out. Main hero remains separate.
- Artwork audit: all 9 character assets have valid alpha and pass the native web-display gate; all 9 remain below the 900 × 1400 large-master threshold.
- Profile QA: PASS; 9 README-local images checked, no missing paths and no oversized files. README now references the native-scale Broly GIF.
- Workflow persistence issue fixed by branch-level concurrency, rebase-before-push and uploading artifacts before the commit step. Run #28 completed successfully and persisted generated preview files.
- Visual inspection of Broly, SSB Vegito and roster posters completed. Broly pop-out composition is readable at native scale; roster cards now show upper-silhouette frame crossings. Body rig and hidden anatomy remain uncreated, by design.


## Aura refinement and final visual QA — run #35 (2026-12-17)
- Removed closed concentric aura rings because they read like radar overlays and contradicted the profile's no-radar visual direction.
- Broly, roster cards and SSB hero now use irregular open energy arcs. Broly keeps green/purple arcs, the roster uses character-specific palette pairs, and SSB Vegito uses cyan/ice-blue arcs.
- GitHub Actions run #35: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50081681743 — SUCCESS. All rendering, audit, README asset validation, artifact upload and evidence commit steps passed.
- Artifact: `broly-segmentation-review-35` (ID `17129713024`), retained until 2027-01-16.
- Visual inspection of the generated Broly, roster and SSB Vegito posters completed. The character art remains static; only aura/particles/lightning and subtle whole-cutout drift animate. No skeletal body motion is claimed.
- Profile QA remains PASS: 9 local README images checked, no missing paths and no oversized files.


## Final README structure and regression validation
- Consolidated the eight-character roster and DBL metadata into one canonical `Legends Roster` section.
- Removed the older duplicate `Legends Showcase` block and its redundant GIF reference so the profile does not present two competing roster treatments.
- Updated the profile validator to require exactly one canonical roster GIF reference and to reject the legacy duplicate GIF reference.
- Latest visual pipeline run #37 passed: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50082288666.
- Latest profile artwork validator run #148 passed: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50082295356.
- The README's local image references were validated with no missing or oversized files; the duplicate-section invariants also passed.
- Branch remains an open draft PR (#13); it has not been merged into `main`.
