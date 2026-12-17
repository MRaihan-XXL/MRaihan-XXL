# Engineering Review Addendum — PR #13 (deep pass)
Date: 2026-12-17
Reviewed PR head before this documentation commit: `7272c2a56b80e84cb241f7261710b63c305315db`
Base: `80ca6df70d286f96bb8bcc9f76f09b0ec45b1634`

## Scope and change boundary
This is a second-pass, read-only review. No application code, workflow, README, image, configuration, or asset was changed. This addendum records additional findings and updates the current verification snapshot. The only repository write is this review document.

The canonical `PRD.md` is still absent from both `main` and `feat/broly-visual-quality-gate-v1`; PRD traceability remains BLOCKED.

## Additional findings

### [P2] SSB Vegito concept GIF is generated but not persisted by the review workflow
**Locations:** `.github/scripts/render_ssb_hero_concept.py`; `.github/workflows/broly-segmentation-review.yml`.

**Evidence:** The renderer creates `generated/ssb-hero/ssb-vegito-hero-concept.gif`. The workflow copies only `ssb-vegito-hero-poster.png` and `ssb-vegito-hero-report.json` into `assets/prototypes/ssb-hero/preview/`; it does not copy the GIF. The current branch tree contains only those poster and report files in that preview directory, not `ssb-vegito-hero-concept.gif`.

**Impact:** The stage record or future handoff may refer to a GIF preview that is not persisted in the branch. A workflow artifact may contain the generated GIF, but the durable branch preview is incomplete.

**Primary remediation:** Either persist the GIF alongside the poster/report (if it is an approved deliverable) or remove/update any status references that imply the GIF is a durable repository asset. Keep artifact retention and README integration decisions explicit.

**Validation:** After a workflow run, inspect the branch tree and assert that every output listed as a persisted preview exists. Also download the workflow artifact and distinguish artifact-only outputs from committed outputs.

### [P2] Broly review workflow has write permission at workflow scope
**Location:** `.github/workflows/broly-segmentation-review.yml`.

**Evidence:** Workflow-level permissions grant `contents: write`. The workflow executes repository-controlled Python scripts and later commits QA evidence back to the branch. The workflow has `push` on the named feature branch and `workflow_dispatch`; it does not currently declare `pull_request`.

**Impact:** This is less directly exposed than the live-profile PR-trigger issue, but any untrusted code path or manually dispatched untrusted ref would run with write capability. A workflow_dispatch caller can select a ref; the checkout uses `github.ref_name`.

**Primary remediation:** Restrict dispatch permissions and accepted refs to trusted maintainers/approved branches; use job-level least privilege; separate render-only jobs from the one narrow persistence job; avoid executing arbitrary contributor-controlled code with write token access.

**Validation:** Confirm who can dispatch workflows and whether branch protection prevents untrusted pushes. Test a read-only render job and a separate trusted persistence job.

### [P3] README/CI acceptance does not persist or validate the SSB concept animation
**Location:** `.github/scripts/validate_profile_assets.py`; `.github/workflows/broly-segmentation-review.yml`.

**Evidence:** The profile validator scans README image references and roster invariants, not all expected preview deliverables. The SSB concept GIF is neither in the committed preview tree nor part of the validator's required-file checks.

**Impact:** A generated concept can exist only transiently in an Actions artifact, while branch-level documentation may be interpreted as if the stage output is preserved.

**Primary remediation:** Define which preview artifacts are required to be durable. Validate existence, file format, dimensions, frame count and size for each required artifact. Do not require concept GIF persistence if the poster alone is the intended record.

**Validation:** A required-artifact manifest should fail if a listed file is missing and pass only when the exact expected set is present.

## Reconfirmed findings from the first pass
1. **P1 token boundary:** `live-profile.yml` grants `contents: write` at workflow scope and executes repository Python on `pull_request`; `GITHUB_TOKEN` is explicitly passed to `render_live.py` and `collect_analytics.py`. The commit/push steps are gated away from PR events, but the scripts themselves still receive the write-capable token. This remains the highest-priority security issue.
2. **P2 corrupt image acceptance:** `validate_profile_assets.py` catches Pillow image-open failures and does not add a failure condition for non-SVG unreadable files.
3. **P2 root escape silently ignored:** resolved local README paths outside repository root are skipped instead of rejected.
4. **P2 incomplete acceptance gate:** Broly showcase presence, animation frame/duration constraints, and reduced-motion behavior are not fully enforced by the profile validator.
5. **P2 stale status data:** `STAGE-STATUS.json` contains historical checkpoints and contradictory pending/pass indicators; a canonical latest state is needed.
6. **P3 Markdown table mismatch:** `audit_showcase_artwork.py` has six header cells but emits seven row values.
7. **P3 mutable action references:** workflows use major tags (for example `actions/checkout@v5`, `actions/setup-python@v5`, `actions/upload-artifact@v4`) rather than full immutable SHAs.

## Updated live GitHub snapshot
- PR #13: open, draft, not merged.
- PR head at start of this addendum: `7272c2a56b80e84cb241f7261710b63c305315db`.
- PR comparison: 91 commits ahead, 0 behind `main`; 48 changed files.
- Latest observed profile validator: run #152, success, commit `7272c2a56b80e84cb241f7261710b63c305315db`.
- Latest observed Live profile: run #310, success, same commit.
- Run #152: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50083861384
- Run #310: https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50083861444
- PR: https://github.com/MRaihan-XXL/MRaihan-XXL/pull/13

A successful validator run does not negate the code-level false-pass paths described above. It only shows that the current README/assets satisfy the checks currently implemented.

## Updated read-only verification commands

### Cross-platform basic checks
```bash
git fetch origin
git switch feat/broly-visual-quality-gate-v1
git pull --ff-only
git diff --check origin/main...HEAD
python -m pip install Pillow==11.1.0
python -m py_compile .github/scripts/prepare_broly_segmentation.py .github/scripts/render_broly_popout_concept.py .github/scripts/render_broly_web_showcase.py .github/scripts/render_roster_showcase.py .github/scripts/render_ssb_hero_concept.py .github/scripts/audit_showcase_artwork.py .github/scripts/validate_profile_assets.py
python .github/scripts/validate_profile_assets.py
```

### Inspect whether every declared SSB preview exists
```bash
git ls-tree -r --name-only HEAD assets/prototypes/ssb-hero/preview/
```
Expected current tree (observed): poster PNG and report JSON only. There is no committed SSB concept GIF in this directory.

### Check latest hosted validation
- https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50083861384
- https://github.com/MRaihan-XXL/MRaihan-XXL/actions/runs/50083861444

## Disposition
**Do not merge yet.** The live-profile token exposure remains P1. PRD traceability remains blocked. The validator has false-pass cases. The SSB concept GIF persistence mismatch and Broly workflow write boundary should be resolved or explicitly documented before acceptance.

No code changes were made in this second pass. The next permitted implementation stage should begin only after the review-only boundary is lifted; it should start with the P1 token boundary, then validator hardening, then status/artifact consistency.