# Senior Engineering Review — PR #13 at f688ba9

Date: 2026-12-17
Reviewed branch head: `f688ba98f32c55e086a7a06937876cf3f9664927`
Base commit: `80ca6df70d286f96bb8bcc9f76f09b0ec45b1634`
PR: https://github.com/MRaihan-XXL/MRaihan-XXL/pull/13
PR state at review: OPEN / DRAFT / NOT MERGED
Scope: read-only review; no application code, workflow, README, configuration, or generated asset changed.

## Executive decision

**Do not merge yet.** CI success confirms only that the current configured commands completed. It does not prove visual fidelity, articulated character animation, reduced-motion accessibility, PRD compliance, or that validators reject invalid assets.

No canonical `PRD.md` exists at repository root on `main` or this feature branch. No equivalent approved product-requirements document was identified in the branch tree. Therefore PRD compliance is **UNVERIFIABLE**, not PASS.

The feature branch contains 96 commits and 53 changed files in PR #13. The review below targets the new renderers, validators, workflows, status records, README integration, and the known animation/asset contracts. It is not a line-by-line audit of every historical commit or every binary asset.

## What is actually implemented

- Broly: Fury / DBL95-02L / character ID 730 has a native-scale web showcase concept and a separate enlarged concept study.
- Broly's current source cutout is 320 × 400 px. It is explicitly blocked as a large production master.
- The Broly pop-out is a broad hand-authored silhouette mask, not anatomical segmentation. No reviewed body rig or pivots exist.
- SSB Vegito / DBL61-01U / ID 554 has a cyan-energy concept renderer and a persisted poster/report. The concept uses broad silhouette masking and 2 px whole-cutout drift, not an articulated rig.
- The eight-card roster is generated from hard-coded IDs [508, 495, 586, 680, 730, 748, 754, 717]. Its animation moves aura/particles; the character cutouts themselves remain static. Pop-out is a top-56%-of-alpha mask, not hand/arm/hair anatomy masks.
- Developer Intelligence already has an animated dashboard GIF; README GIFs autoplay and do not provide native Play/Pause controls.
- The PR adds automated asset/roster checks and persistent concept reports.
- SSB Vegito concept GIF is generated under a temporary `generated/` directory but the Broly workflow copies only the SSB poster and JSON report into the durable preview directory. The persisted preview folder therefore does not contain the GIF.
- No source-verified original DB Legends animation package or reviewed skeletal rig is present in the repository.

## Findings

### [P1] Pull-request workflow executes PR-controlled code with a write-capable token
**File:** `.github/workflows/live-profile.yml`

The workflow grants `contents: write` at workflow scope, triggers on `pull_request`, and exposes `secrets.GITHUB_TOKEN` to Python scripts checked out from the PR branch. The final push step is event-gated, but earlier Python steps still execute with the token in their environment. This risk is inherited from `main` and is preserved by this PR; it is not newly introduced by the path-filter change.

**Impact:** A same-repository PR that modifies an executed Python script can potentially use the write-capable token to modify repository contents.

**Fix:** Split untrusted PR validation from trusted publishing. PR jobs get read-only permissions and no write token in script environments. Restrict write permission to a separate trusted push/dispatch job, with job-level least privilege.

**Proof:** Inspect workflow permissions and job environment; use a test PR to verify no write-capable token is available to PR-controlled scripts. Never print the token value.

### [P2] Profile validator passes corrupt raster assets
**File:** `.github/scripts/validate_profile_assets.py`

When Pillow cannot open a referenced raster, the exception is converted into `image_probe: not-raster`. That field is not included in the overall pass condition. A corrupt or mislabeled raster can therefore pass if it exists and is below the size limit.

**Impact:** CI may approve a broken README image/GIF.

**Fix:** Fail closed for unreadable raster formats. Parse SVG separately as XML. Enforce expected format, dimensions, frame count and duration for every required animation.

**Proof:** In a disposable worktree, replace a referenced PNG/GIF/WebP with invalid bytes under the same filename; validator must exit non-zero.

### [P2] README local paths escaping the repository are silently skipped
**File:** `.github/scripts/validate_profile_assets.py`

A resolved path outside the repository root is ignored with `continue`, not reported as an error.

**Impact:** The validator can report PASS without validating malformed or path-traversing local references.

**Fix:** Fail with a path-escape diagnostic for every non-URL local reference outside the repository root.

**Proof:** Add `../../outside.png` to a temporary README in a disposable worktree; validator must fail.

### [P2] Validator does not enforce the complete animation contract
**File:** `.github/scripts/validate_profile_assets.py`

The validator checks the roster count and one roster GIF reference, but does not enforce all required Broly/SSB deliverables, GIF frame count/duration, actual image decoding, loop continuity, or static/reduced-motion alternatives. README GIFs cannot respond to `prefers-reduced-motion`.

**Impact:** Required character motion can be missing or broken while CI remains green; users who need reduced motion cannot disable autoplay in the README.

**Fix:** Add a canonical required-artifact manifest. Validate exact output paths, format, dimensions, frames, per-frame differences, loop seam, file budget, static poster and a companion accessible page for interactive controls. Do not claim a README GIF honors reduced motion.

**Proof:** Remove a required GIF reference and replace it with a one-frame/corrupt GIF in a disposable worktree; both must fail.

### [P2] Broly and roster pop-out are silhouette shortcuts, not true anatomical 2.5D rigs
**Files:** `.github/scripts/render_broly_popout_concept.py`, `.github/scripts/render_broly_web_showcase.py`, `.github/scripts/render_roster_showcase.py`

Broly uses a manually authored broad polygon. The roster restores the top 56% of each alpha silhouette above the frame. Vegito uses a broad upper silhouette polygon. None of these operations separates hair, head, hand, forearm, elbow, shoulder, torso, or their occlusion masks. The renderers disclose this limitation.

**Impact:** A frame-crossing illusion may be visible, but it is not the requested precise per-part pop-out and cannot produce credible independent limb/body motion. It risks looking like a flat sticker with a mask overlay.

**Fix:** Obtain exact-pose high-quality sources; create manually reviewed, registered anatomical masks and pivots; reconstruct occluded pixels from defensible source evidence; validate rest-pose reconstruction; then use rear frame + character body + foreground occluders with measured crossings.

**Fallback:** Keep current images explicitly labelled concept-only and do not claim an articulated rig.

**Proof:** Rest-pose composite must pixel-match the approved master within a documented tolerance; at least two named parts (e.g. hair and forward fist) must cross the frame using separate masks. Contact sheets must show no seams, halos or detached joints.

### [P2] Character body animation is not implemented in the concepts
**Files:** Broly, Vegito and roster renderers/reports.

Broly and Vegito reports describe only 1–2 px whole-cutout drift; the roster keeps character cutouts static while aura/ribbons/particles animate. This does not meet the requested moving hair/head/hand/elbow/body parts.

**Impact:** Aura animation can create the impression of motion while the character remains a static sticker.

**Fix:** After segmentation, animate independently pivoted body parts with conservative authored motion; preserve original pose at rest. Keep aura, lightning and particles on independent tracks.

**Proof:** Frame-difference analysis must show meaningful motion inside each approved character-part mask, separately from FX masks. Human review must confirm no joint gaps or distortion.

### [P2] SSB concept report may be invalid JSON due to escaped newline literal
**File:** `.github/scripts/render_ssb_hero_concept.py`

The report writer appends a literal escaped backslash-n sequence rather than a normal newline (the source expression uses a double-escaped newline literal). The workflow copies the report but does not parse it, so current CI can miss this.

**Impact:** Downstream JSON parsers may reject the persisted report.

**Fix:** Write a normal newline or use `json.dump`; add a JSON parse step for every generated report.

**Proof:** Run `python -m json.tool generated/ssb-hero/ssb-vegito-hero-report.json`; it must exit 0.

### [P2] Source selection stops at first existing file, even if it is corrupt
**File:** `.github/scripts/prepare_broly_segmentation.py`

The first existing candidate is selected before checking whether it can be opened or meets alpha/dimension/provenance gates. A corrupt `master.png` prevents a valid `master.webp` or TIFF fallback from being considered.

**Impact:** An incomplete upload can break the pipeline, and source selection is not robust.

**Fix:** Validate each candidate in priority order; record rejection reasons; select only a candidate that passes its declared role. Never silently downgrade a production source to the low-resolution pose-proof fallback.

**Proof:** In a disposable worktree, create a corrupt first candidate and a valid second candidate; verify deterministic selection and explicit rejection logging.

### [P2] SSB hero animation is not persisted as a durable preview
**Files:** `.github/workflows/broly-segmentation-review.yml`, `.github/scripts/render_ssb_hero_concept.py`

The renderer creates an animated GIF, but the workflow stages only the poster and JSON report into `assets/prototypes/ssb-hero/preview/`. The GIF is present only in a temporary generated output/artifact unless separately persisted.

**Impact:** Stage status can say the hero concept was rendered while the branch does not retain the actual animation.

**Fix:** Either persist the GIF in the preview folder and list it in the artifact manifest, or explicitly mark it as artifact-only and do not describe it as a durable profile deliverable.

**Proof:** Compare the renderer's declared outputs with `git ls-tree -r --name-only HEAD assets/prototypes/ssb-hero/preview/`.

### [P2] Stage status is stale and internally contradictory
**File:** `assets/prototypes/broly/STAGE-STATUS.json`

The status contains a `latest_branch_head` of `778a5ac...`, while the reviewed PR head is `f688ba9...`. Nested workflow run references and older `pending` values coexist with later PASS entries. Some entries label SSB animation as persisted while its preview GIF is not in the durable folder. The file mixes current state, historical snapshots and repeated status copies.

**Impact:** The next agent/operator may resume from the wrong commit or mistake concept QA for final production approval.

**Fix:** Maintain one canonical current checkpoint with timestamp, exact branch head, latest workflow IDs and explicit phase gates. Move old run data into append-only history. Validate the JSON schema and cross-file consistency in CI.

**Proof:** A consistency check must assert recorded head equals actual branch head, referenced run heads match, and each gate has one unambiguous current state.

### [P3] Artwork audit Markdown table has seven cells but six headers
**File:** `.github/scripts/audit_showcase_artwork.py`

The generated table header/separator has six columns, while each data row formats seven cells.

**Impact:** Audit table renders misaligned.

**Fix:** Make header, separator and row widths consistent.

**Proof:** Generate the Markdown report and assert each table row has the same cell count.

### [P3] Third-party GitHub Actions are not pinned to immutable commit SHAs
**Files:** Both visual workflows.

Actions are referenced by mutable major tags such as `actions/checkout@v5`, `actions/setup-python@v5`, and `actions/upload-artifact@v4`.

**Impact:** A tag move or compromised upstream release can change the code executed in CI.

**Fix:** Pin actions to reviewed full commit SHAs and automate controlled update PRs.

**Proof:** Add a workflow policy check rejecting unpinned third-party `uses:` references.

## PRD traceability

**BLOCKED — no canonical `PRD.md` was found in either `main` or the reviewed feature branch.** The roadmap, README, asset manifests and stage briefs are not an approved PRD. Do not mark requirements compliant until the owner supplies or approves a canonical requirements document.

## Assumptions not proven by an approved PRD

1. SSB Vegito DBL61-01U is the permanent main visual identity.
2. Broly: Fury DBL95-02L / ID 730 is the first prototype character.
3. The supporting roster must contain exactly eight units.
4. The roster must be exactly four ULTRA plus four LEGEND.
5. The user's "LR" wording may be interpreted as the database's "LEGEND" rarity. This equivalence needs explicit confirmation; the terms are not interchangeable by default.
6. The current eight hard-coded character IDs are the "best" candidates. No live ranking, scoring rubric, tier list, or selection algorithm proves that.
7. The current candidate order is the desired display order.
8. The 900 px short-edge / 1400 px long-edge threshold is the right production-master threshold.
9. A native-scale 320 × 400 Broly card is an acceptable interim public display.
10. A broad silhouette mask is acceptable as a temporary pop-out approximation.
11. A 20/24-frame, 100 ms-per-frame loop is the right motion cadence.
12. Green/purple Broly energy and cyan Vegito energy are sufficient matches to the in-game aura.
13. README GIF autoplay is acceptable despite the requested Play button.
14. A separate HTML player is acceptable for actual Play/Pause controls.
15. A 960 × 720 Broly web card and 1280 × 960 hero concept are appropriate dimensions.
16. All current repository artwork is permitted for the intended profile use. Attribution does not itself establish redistribution/derivative-use permission.
17. The third-party DB Legends Hub asset package can be used if downloadable; its contents and terms remain unverified.
18. Generated previews and QA reports should be committed to the feature branch.
19. Workflow artifacts with finite retention are sufficient for long-term reproducibility.
20. The current README structure and existing live telemetry refresh cadence are within the redesign scope.
21. Aura, lightning, particles and body movement may be independently reconstructed when original game animation source is unavailable.
22. A visual concept pass can be treated as a stage milestone even when anatomical segmentation, rigging and exact game-motion fidelity remain blocked.
23. The current database snapshot is authoritative for the eight-character selection without a live recheck.
24. Desktop/mobile GitHub rendering can be accepted from local preview alone. It cannot; actual GitHub rendering must be reviewed.

## Reproducible local verification

Run from Git Bash at the repository root:

```bash
git fetch origin
git switch feat/broly-visual-quality-gate-v1
git pull --ff-only
git diff --check origin/main...HEAD

python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install Pillow==11.1.0

python -m py_compile \
  .github/scripts/prepare_broly_segmentation.py \
  .github/scripts/render_broly_popout_concept.py \
  .github/scripts/render_broly_web_showcase.py \
  .github/scripts/render_roster_showcase.py \
  .github/scripts/render_ssb_hero_concept.py \
  .github/scripts/audit_showcase_artwork.py \
  .github/scripts/validate_profile_assets.py

python .github/scripts/prepare_broly_segmentation.py
python .github/scripts/render_broly_popout_concept.py
python .github/scripts/render_broly_web_showcase.py
python .github/scripts/audit_showcase_artwork.py
python .github/scripts/render_ssb_hero_concept.py
python .github/scripts/render_roster_showcase.py
python .github/scripts/validate_profile_assets.py

python -m json.tool generated/ssb-hero/ssb-vegito-hero-report.json
git ls-tree -r --name-only HEAD assets/prototypes/ssb-hero/preview/
```

PowerShell activation: `.venv\\Scripts\\Activate.ps1`.

GitHub Actions checks for the reviewed PR head:
- Artwork validator: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50092129584
- Live profile workflow: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50092129603
- PR: https://github.com/MRaihan-XXL/MRaihan-XXL/pull/13

Both recorded workflow runs completed successfully for `f688ba98...`. This means the configured jobs passed; it does not invalidate the findings above.

## Acceptance progress and remaining work

- Stage 0 audit/specification: complete.
- Broly: concept GIF/poster and native-scale web concept exist; no reviewed anatomical masks, pivots, rest-pose reconstruction, body rig, production master or official animation source.
- Vegito: hero concept/poster/report exist; no articulated body rig; durable GIF persistence needs reconciliation.
- Eight-character roster: generated and embedded; character bodies are static; pop-out is top-silhouette mask; selection is a persisted candidate, not proven "best".
- Developer Intelligence: animated dashboard exists; actual README Play/Pause control is not implemented.
- Final GitHub desktop/mobile review and user visual approval: pending.
- PRD compliance: blocked until canonical PRD is supplied/approved.
- Security and validator findings: unresolved.

**Next safe sequence:** resolve PRD and the P1 token boundary; repair validator false-pass paths and status consistency; secure asset provenance; then build and visually approve real Broly masks/rig before claiming Stage 1 complete. Port the proven rig to Vegito and the eight roster units only after the prototype passes. Add an accessible companion player for Play/Pause and verify the README at actual desktop/mobile GitHub widths. Do not merge until P1/P2 findings and visual acceptance gates are closed.
