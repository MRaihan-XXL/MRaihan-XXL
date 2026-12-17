# Senior Engineering Review — PR #13
Date: 2026-12-17
Branch: `feat/broly-visual-quality-gate-v1`
Reviewed head: `4fb9229b157656a86d3aa1a0e7282686af02a7b3`
Base: `main` at `80ca6df70d286f96bb8bcc9f76f09b0ec45b1634`

## Review boundary
- Read-only review of application/workflow code; no code, workflow, README, asset, or configuration changes were made as part of this review.
- This document records findings and reproducible verification steps only.
- Scope inspected: PR metadata and changed-file inventory; README; `.github/workflows/live-profile.yml`; `.github/workflows/broly-segmentation-review.yml`; `.github/scripts/validate_profile_assets.py`; `.github/scripts/audit_showcase_artwork.py`; `.github/scripts/render_broly_web_showcase.py`; Broly asset manifest and stage status; visual roadmap and native showcase note.
- The PR contains 47 changed files and 90 commits. This was a targeted risk review of the high-impact paths, not a line-by-line security audit of every generated binary and all 47 files.

## PRD traceability
**BLOCKED — no `PRD.md` exists in either the feature branch tree or `main`.** No file matching PRD/product-requirements/requirements naming was found in either tree. Consequently, this review cannot honestly declare the implementation compliant or non-compliant with a PRD that is not present. The roadmap, README, manifests and stage-status file are project notes, not a substitute for an approved PRD.

Before acceptance, add or identify the canonical PRD and map each requirement to implementation path, test, and evidence. Until then, use the documented project brief only as provisional intent.

## Findings

### [P1] Write-capable token is exposed to code executed for pull requests
**Location:** `.github/workflows/live-profile.yml` — workflow-level `permissions: contents: write`, `pull_request` trigger, and Python steps that receive `GITHUB_TOKEN`.

**Evidence:** The workflow runs for `pull_request` targeting `main`, grants `contents: write` at workflow scope, then passes `secrets.GITHUB_TOKEN` to repository Python scripts (including `render_live.py` and `collect_analytics.py`). PR code can modify those scripts. A malicious or compromised PR could therefore execute code with a write-capable token, even though the final commit/push steps are gated away from the PR event.

**Impact:** A malicious PR could abuse the token to modify repository contents or otherwise perform permitted write actions.

**Primary remediation:** Split validation and publishing into separate trust boundaries. For `pull_request`, set `contents: read`, do not expose write tokens to scripts, and run only unprivileged validation. Keep write-enabled rendering/publishing on trusted `push` to protected branches or `workflow_dispatch` with appropriate controls. Set least-privilege permissions per job, not globally.

**Validation:** Create a test PR that prints only whether `GITHUB_TOKEN` is set (never print the token), verify PR jobs have no write permission and no write-capable token in the environment; confirm trusted push workflow still publishes generated assets.

### [P2] Profile asset validator can pass corrupt raster files
**Location:** `.github/scripts/validate_profile_assets.py`, image-probe exception handler.

**Evidence:** If `Image.open(target)` raises for a referenced raster, the exception is converted to `image_probe: not-raster`; the path is not added to `missing` or `oversized`, and the overall pass condition does not inspect `image_probe`.

**Impact:** A truncated, corrupt, or mislabeled PNG/GIF/WebP can pass the profile asset gate as long as the path exists and is under 12 MB.

**Primary remediation:** Fail validation for unreadable raster formats; explicitly allow and parse SVG separately; validate expected formats, dimensions, and GIF frame count for animation references.

**Validation:** Replace a disposable test image in a temporary worktree with invalid bytes while retaining its filename; validator must exit non-zero and identify the corrupt path. Restore the file afterward.

### [P2] Local README references escaping the repository root are silently skipped
**Location:** `.github/scripts/validate_profile_assets.py`, resolved-path containment check.

**Evidence:** A path whose resolved target is outside the repository is ignored with `continue`, rather than reported as invalid.

**Impact:** The validator can report PASS without checking a malformed or unintended local reference. This weakens the stated invariant that local README assets are validated.

**Primary remediation:** Treat non-URL local references that resolve outside the repository as validation failures, and report the offending reference.

**Validation:** Add a temporary README reference such as `../../outside.png`; validator must fail with a path-escape diagnostic. Revert the temporary change.

### [P2] QA gate does not enforce every acceptance statement recorded in status/docs
**Location:** `.github/scripts/validate_profile_assets.py` and `.github/workflows/broly-segmentation-review.yml`.

**Evidence:** The validator checks that the roster GIF appears exactly once, but does not assert that the Broly showcase GIF is referenced, despite the stage notes describing Broly reference validation. The new workflow validates local references and roster counts, but does not enforce GIF frame count/duration or a reduced-motion alternative for the new Broly/roster animations.

**Impact:** A required showcase can silently disappear from README while CI remains green; malformed/empty/one-frame animation output may pass the current profile-specific gate. Accessibility claims can outpace implementation.

**Primary remediation:** Make the validator reflect the complete acceptance contract: assert the Broly GIF reference, open and validate each expected animation, enforce minimum frames/dimensions/size, and provide a static image alternative or clearly document that README GIFs cannot honor reduced-motion preferences.

**Validation:** In temporary test copies, remove the Broly reference and substitute a one-frame GIF; both cases must fail. Check the static poster fallback and the actual README rendering.

### [P2] Persisted stage-status record contains stale or contradictory checkpoints
**Location:** `assets/prototypes/broly/STAGE-STATUS.json`.

**Evidence:** The record contains older values such as an old `latest_branch_head`, old workflow run references, and a nested `web_showcase.workflow_validation: pending` alongside later fields saying profile validation and final QA passed. Other nested status blocks refer to earlier workflow runs while `final_profile_qa` records later runs.

**Impact:** Future work can resume from a stale checkpoint or misread a completed gate as pending (or vice versa). This undermines the user's requirement that stage data remain reliable.

**Primary remediation:** Add a generated-at timestamp and a single canonical latest-checkpoint block; mark historical run data as history; validate JSON schema and consistency in CI. Never hand-edit duplicated current-status fields without reconciling all copies.

**Validation:** Run a status consistency check that confirms the canonical head equals the PR head, latest workflow run IDs match the recorded latest run, and no contradictory status exists for the same gate.

### [P3] Artwork audit Markdown table has a column-count mismatch
**Location:** `.github/scripts/audit_showcase_artwork.py`, Markdown row formatting.

**Evidence:** The header declares six columns, while the row formatter emits seven values (including both web-display and production-resolution results).

**Impact:** The generated audit Markdown table can render misaligned, making the source audit harder to read.

**Primary remediation:** Add the missing header or reduce the row values so the number of cells matches.

**Validation:** Generate the audit report and confirm every row has the same number of pipe-delimited cells as the header.

### [P3] GitHub Actions dependencies are referenced by mutable major tags
**Location:** Both workflows.

**Evidence:** Actions are referenced as `actions/checkout@v5`, `actions/setup-python@v5`, and `actions/upload-artifact@v4`, rather than immutable commit SHAs.

**Impact:** A tag change or compromised upstream release increases supply-chain exposure.

**Primary remediation:** Pin third-party actions to reviewed full commit SHAs and use Dependabot/Renovate to propose controlled updates with verified release provenance.

**Validation:** Add an action-pin check (for example, actionlint plus a policy check) and ensure all external `uses:` references are immutable SHA pins.

## Positive evidence
- PR #13 is open, draft, unmerged, and GitHub reports it mergeable.
- Feature branch is 90 commits ahead and 0 behind `main` at the reviewed comparison.
- Latest observed Broly visual pipeline run #37 succeeded.
- Latest observed profile artwork validator run #151 succeeded; latest Live profile run #309 succeeded.
- Broly native web showcase uses the 320×400 source at 1.0× scale. The record correctly keeps large-hero master and anatomical body rig blocked/not created.
- README local asset validator reports 8 local images, zero missing paths, zero oversized paths on the latest successful run.
- The SSB Vegito primary identity and eight-character supporting roster are represented in the current README.

These successful workflows prove the configured checks passed; they do not prove visual acceptance on real desktop/mobile GitHub clients, legal asset reuse rights, a true anatomical rig, or compliance with a missing PRD.

## Reproducible local verification

Run from a fresh clone or worktree. These commands do not require changing tracked files except that renderer scripts write generated outputs under `generated/`.

```bash
git fetch origin
git switch feat/broly-visual-quality-gate-v1
git pull --ff-only
git diff --check origin/main...HEAD

python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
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
```

Then inspect outputs:
- `generated/broly-web-showcase/broly-web-showcase.gif`
- `generated/broly-web-showcase/broly-web-showcase-poster.png`
- `generated/roster-showcase/roster-showcase.gif`
- `generated/roster-showcase/roster-showcase-poster.png`
- `generated/ssb-hero/ssb-vegito-hero-poster.png`
- `generated/profile-qa/profile-asset-validation.json`

For hosted CI evidence:
- Broly pipeline #37: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50082288666
- Profile validator #151: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50082667911
- Live profile #309: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50082668131
- PR #13: https://github.com/MRaihan-XXL/MRaihan-XXL/pull/13

## Assumptions and scope decisions observed (not established by an available PRD)
1. SSB Vegito (DBL61-01U) is the main identity and must remain visually dominant.
2. The roster must contain exactly eight supporting units, split into four ULTRA and four LEGEND.
3. Broly: Fury (DBL95-02L / character 730) is the chosen Broly pose/source.
4. A compact native-scale web showcase is an acceptable interim deliverable even though a large hero master and body rig are not ready.
5. A 960×720 canvas, 24 frames, 100 ms per frame, looping GIF, green/purple aura, lightning, particles, and a broad upper-silhouette overlay are acceptable visual decisions.
6. The broad silhouette overlay is acceptable as a 2.5D cue without anatomical segmentation.
7. README GIF autoplay is acceptable; a reduced-motion static fallback is not currently demonstrated.
8. The 900 px short-edge / 1400 px long-edge threshold is an appropriate production-master gate.
9. Public GitHub API data and third-party widgets (including GitShine) are acceptable profile dependencies.
10. A five-minute scheduled telemetry refresh is desirable and does not create unwanted rate-limit or repository-noise costs.
11. The chosen DBL metadata, rarity, element labels, and character order are acceptable; no PRD source was available to confirm them.
12. Fan-art use with attribution is acceptable for the intended public profile; attribution alone does not establish copyright permission or redistribution rights.
13. Generated images/reports should be committed to the feature branch and retained as workflow artifacts for 30 days.
14. The current README structure, developer-status claims, public profile metrics, and external badges are within the intended scope.

## Recommended next-stage order
1. Fix the P1 token-exposure boundary before merging.
2. Tighten validator failure behavior and complete its acceptance assertions.
3. Add a canonical PRD or approved acceptance checklist, then map each requirement to CI evidence.
4. Normalize stage-status data and make it machine-validated.
5. Fix audit report formatting and pin Actions.
6. Perform actual GitHub desktop/mobile visual review and obtain explicit visual approval.
7. Only then decide whether to pursue a high-resolution Broly source/body rig; do not present those blocked goals as completed.

## Review disposition
**Do not merge yet.** The main blocker is the write-capable token exposure on the pull-request execution path. PRD traceability is also blocked because the canonical PRD is absent. No code fixes were applied in this review.
