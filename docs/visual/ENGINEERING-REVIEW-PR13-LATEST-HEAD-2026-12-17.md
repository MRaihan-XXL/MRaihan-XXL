# Engineering Review Addendum — PR #13 (latest-head refresh)
Date: 2026-12-17
Reviewed PR head: `dff3ae3dc4a38c2d00099b109264c61f2a60fe21`
Base: `main` at `80ca6df70d286f96bb8bcc9f76f09b0ec45b1634`
Comparison: 92 commits ahead, 0 behind; 49 changed files.
PR state: open, draft, not merged.

## Scope and change boundary
Read-only engineering review. No application code, workflow, README, configuration, image, or generated asset was changed. This addendum refreshes the prior review against the current PR head and records additional observations. The only write is this review document.

Reviewed:
- PR metadata and changed-file inventory.
- `.github/workflows/live-profile.yml`
- `.github/workflows/broly-segmentation-review.yml`
- `.github/scripts/validate_profile_assets.py`
- `.github/scripts/audit_showcase_artwork.py`
- `.github/scripts/prepare_broly_segmentation.py`
- `.github/scripts/render_broly_popout_concept.py`
- `.github/scripts/render_roster_showcase.py`
- `.github/scripts/render_ssb_hero_concept.py`
- Broly rig/template/source-inspection records.
- Existing first-pass and deep-pass engineering review notes.

This remains a targeted review of high-risk paths and representative rendering scripts, not a line-by-line audit of all 49 changed files or binary assets.

## PRD traceability
**BLOCKED.** No canonical `PRD.md` exists in either `main` or the feature branch. A repository tree scan found no PRD/product-requirements/requirements document matching those names. Roadmaps, README descriptions, stage records, and visual briefs are useful project context but are not an approved PRD. Compliance with PRD therefore cannot be asserted.

## Current CI snapshot
- Profile validator run #153: success, commit `dff3ae3dc4a38c2d00099b109264c61f2a60fe21`.
  https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50084506171
- Live profile run #311: success, same commit.
  https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50084506083
- PR #13: https://github.com/MRaihan-XXL/MRaihan-XXL/pull/13

These runs show the currently configured checks passed. They do not prove that the validators catch malformed inputs, that the PR workflow is least-privileged, that all concept outputs are persisted, or that the design has been approved on desktop/mobile.

## Findings

### [P1] Write-capable token exposed to repository code on pull_request
**Location:** `.github/workflows/live-profile.yml`.

**Evidence:** The workflow grants `contents: write` at workflow scope, includes a `pull_request` trigger targeting `main`, and passes `secrets.GITHUB_TOKEN` to repository Python scripts such as `render_live.py` and `collect_analytics.py`. The scripts are part of the PR-controlled checkout. Although commit/push steps are event-gated, the Python steps still execute with the write-capable token in their environment.

**Impact:** PR-controlled code can potentially use the token to perform repository write operations. This is the highest-priority merge blocker.

**Primary remediation:** Split PR validation from trusted publishing. For `pull_request`, grant read-only permissions and do not expose a write-capable token to PR-controlled scripts. Put write permission only on a narrowly scoped trusted job triggered from protected-branch pushes or a separately controlled dispatch. Prefer job-level permissions.

**Validation:** On a test PR, verify the PR validation job has only read permissions and no write-capable token is passed to Python. Never print token contents. Verify the trusted publishing job still updates generated files.

### [P2] Validator accepts corrupt or unreadable raster files
**Location:** `.github/scripts/validate_profile_assets.py`.

**Evidence:** The Pillow image-open exception is caught and recorded as `image_probe: not-raster`; the row is still included in the checked set and the overall pass expression does not fail on this field.

**Impact:** A referenced corrupt PNG/GIF/WebP can pass as long as the path exists and is below the size limit.

**Primary remediation:** Fail closed for unreadable raster extensions; handle SVG separately with XML parsing; enforce expected formats, dimensions, and animation constraints for GIF assets.

**Validation:** In a disposable worktree, replace a referenced raster with invalid bytes while keeping its filename. The validator must exit non-zero and identify the bad asset.

### [P2] Validator silently skips local references that escape repository root
**Location:** `.github/scripts/validate_profile_assets.py`.

**Evidence:** A resolved path outside the repository root is skipped using `continue`, not recorded as a validation failure.

**Impact:** Malformed local references can evade the stated README asset check.

**Primary remediation:** Fail with a path-escape diagnostic for non-URL references that resolve outside the repository.

**Validation:** Add a temporary `../../outside.png` README reference in a disposable worktree; validator must fail. Revert the test change.

### [P2] Acceptance checks do not fully enforce animation/showcase contract
**Location:** `.github/scripts/validate_profile_assets.py` and visual workflow.

**Evidence:** The validator checks roster count and one roster GIF reference but does not enforce the Broly GIF reference, minimum frame count/duration, or the expected preview set. It does not check reduced-motion behavior. README GIF animation cannot be assumed to respect a viewer's reduced-motion setting.

**Impact:** A required animation can disappear or become malformed while CI still passes. Accessibility behavior may be assumed but is not proven.

**Primary remediation:** Define an explicit required-artifact manifest. Validate file existence, format, dimensions, frame count, duration, and maximum size. Provide a static poster link or alternative and document the limitations of animated Markdown images.

**Validation:** Remove the Broly reference and replace a test GIF with a one-frame GIF in a disposable worktree; both should fail the validator. Verify static poster visibility.

### [P2] Stage status contains stale and contradictory checkpoint values
**Location:** `assets/prototypes/broly/STAGE-STATUS.json`.

**Evidence:** Historical nested blocks retain old branch heads, run IDs and a `workflow_validation: pending` field alongside newer successful final QA entries.

**Impact:** The next stage may resume from an outdated or contradictory status.

**Primary remediation:** Keep one canonical latest checkpoint with timestamp, branch head, and current run IDs. Move old records into an explicit history list. Add JSON schema and consistency validation.

**Validation:** A consistency test should compare the checkpoint head with the actual PR head and reject conflicting status for the same gate.

### [P2] SSB Vegito concept GIF is generated but not persisted in the branch preview
**Location:** `.github/scripts/render_ssb_hero_concept.py`; `.github/workflows/broly-segmentation-review.yml`.

**Evidence:** Renderer writes `generated/ssb-hero/ssb-vegito-hero-concept.gif`. The workflow copies only poster PNG and report JSON into `assets/prototypes/ssb-hero/preview/`. The current branch preview directory has no committed SSB concept GIF.

**Impact:** Stage documentation/artifact handoff can imply a persistent output when the GIF exists only in the temporary workflow artifact.

**Primary remediation:** Either persist the GIF as an approved durable preview or clearly label it artifact-only and remove claims that it is committed. Define durable outputs explicitly.

**Validation:** After a workflow run, inspect `git ls-tree -r --name-only HEAD assets/prototypes/ssb-hero/preview/` and compare it with the declared output list.

### [P2] Broly review workflow grants write permission to the entire job
**Location:** `.github/workflows/broly-segmentation-review.yml`.

**Evidence:** Workflow-level `contents: write` is granted while the job executes repository-controlled Python renderers and later commits QA files. The workflow has `workflow_dispatch`, which can run against a selected ref, as well as a feature-branch push trigger.

**Impact:** Any untrusted or compromised ref that an authorized dispatcher can select is executed in a write-capable job. The risk is lower than the PR-triggered workflow because dispatch generally requires repository write access, but the trust boundary is still unnecessarily broad.

**Primary remediation:** Restrict dispatch to trusted maintainers/approved refs; split read-only rendering from a minimal trusted persistence job; grant write permission only to the commit job.

**Validation:** Confirm repository dispatch permissions and branch protections; verify render job is read-only and only the persistence job can write.

### [P2] Source selection does not recover from a corrupt first-existing master candidate
**Location:** `.github/scripts/prepare_broly_segmentation.py`.

**Evidence:** `SOURCE` selects the first candidate for which `is_file()` is true. If `master.png` exists but is corrupt or unreadable, Pillow raises during open; the script does not try `master.webp`, `master.tif`, or the documented pose-proof fallback.

**Impact:** A partial/failed asset upload can block the review pipeline even when a valid fallback candidate exists.

**Primary remediation:** Validate candidates in order (readability, alpha, dimensions, checksum/provenance); select the first candidate that passes the relevant gate and record rejected-candidate reasons. Do not silently downgrade a production gate to a low-resolution fallback.

**Validation:** In a disposable worktree, place an invalid file at the first candidate path while keeping a valid fallback. Confirm selection is deterministic and the report explicitly records the rejected source and selected fallback. Also test a valid high-resolution source.

### [P3] Artwork audit Markdown table column mismatch
**Location:** `.github/scripts/audit_showcase_artwork.py`.

**Evidence:** Header has six columns but generated rows emit seven values.

**Impact:** Markdown audit output may be misaligned.

**Primary remediation:** Align header and row cell counts.

**Validation:** Generate report and count cells in header/separator/data rows.

### [P3] External GitHub Actions are not pinned to immutable commit SHAs
**Location:** Both workflows.

**Evidence:** Actions use mutable major tags such as `actions/checkout@v5`, `actions/setup-python@v5`, and `actions/upload-artifact@v4`.

**Impact:** Increases dependency supply-chain risk compared with immutable pinning.

**Primary remediation:** Pin to reviewed full commit SHAs and automate controlled version updates.

**Validation:** Add a policy check that rejects unpinned third-party `uses:` references.

## Additional implementation observations (not necessarily defects)
- `render_broly_popout_concept.py` intentionally enlarges the 320×400 cutout to 650×812 for a concept composition. The report explicitly labels this as concept-only upscaling and keeps production approval blocked. This is not a hidden production upscaling bug, but the concept must not be mistaken for the native-scale README showcase.
- `render_roster_showcase.py` uses a top-56%-of-image alpha mask to create the pop-out effect. It is a visual shortcut, not anatomical segmentation. The source code and reports disclose this limitation.
- `assets/prototypes/broly/rig.json` is correctly marked as an unrigged template with no parts/pivots. It is not a working body rig.
- The source preparation script exports annotation scaffolding and coordinate evidence; it does not create reviewed anatomical masks. This distinction is documented.

## Assumptions and decisions not proven by an approved PRD
1. SSB Vegito DBL61-01U must remain the main visual identity.
2. The supporting roster must contain exactly eight units.
3. The eight units must be split into four ULTRA and four LEGEND.
4. Broly: Fury DBL95-02L / character 730 is the desired Broly source/pose.
5. A compact native-scale Broly web card is an acceptable interim deliverable.
6. A 960×720 output canvas is suitable for the Broly web showcase.
7. A 24-frame, 100ms-per-frame looping animation is acceptable.
8. Green/purple aura, lightning, particles, and an upper-silhouette pop-out are desired visual choices.
9. A broad silhouette overlay is acceptable as a temporary 2.5D effect without anatomical masks.
10. A 900px short-edge / 1400px long-edge threshold is appropriate for a production master.
11. README GIF autoplay is acceptable; no native reduced-motion control is currently demonstrated.
12. GitHub public APIs and external widgets such as GitShine are acceptable dependencies.
13. A five-minute telemetry refresh cadence is desirable and acceptable for rate-limit and repository-noise costs.
14. Current roster order, DBL IDs, rarity, and element metadata are correct.
15. Fan-art usage with attribution is sufficient for the intended profile use; attribution alone does not prove reuse permission.
16. Generated previews and QA evidence should be committed to the feature branch.
17. Workflow artifacts should be retained for 7 or 30 days according to the current workflow configuration.
18. The current README information architecture, developer-status claims, public metrics and badges are within scope.
19. The SSB concept GIF is expected to be a durable branch deliverable (this is not currently fulfilled; decide whether this was actually intended).
20. Broly manual workflow dispatch should be allowed on refs selected by authorized dispatchers (the trust policy is not yet explicit).

## Reproducible commands for the user
From Git Bash:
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

git ls-tree -r --name-only HEAD assets/prototypes/ssb-hero/preview/
```

PowerShell activation:
```powershell
.venv\Scripts\Activate.ps1
```

## Disposition
**Do not merge PR #13 yet.** The P1 pull-request token boundary is unresolved. PRD traceability is blocked because no canonical PRD is present. Validator false-pass paths and preview persistence inconsistencies remain. CI is green for its currently configured checks, but those checks are incomplete.

No code, workflow, README, configuration, or visual asset changes were made in this review. Next implementation stage, when authorized, should start with P1 token isolation, then validator hardening, workflow privilege separation, artifact/status consistency, and finally desktop/mobile visual acceptance.
