# Same-Day Visual Delivery Contract — 2026-12-18

Repository: `MRaihan-XXL/MRaihan-XXL`
Target deadline: **2026-12-18, 23:59 WIB (Asia/Jakarta)**
Execution target: `main` (direct commits; no new pull request or merge step)

## 1. Deadline correction

The owner's requirement is same-day completion, not an open-ended roadmap. All work in this delivery window must be prioritized toward a reviewable result by 23:59 WIB today. Progress must be reported with verifiable repository evidence (commit, PR, workflow run, generated artifact, or explicit blocker). Do not silently move the deadline.

A deadline is a delivery target, not permission to fabricate assets, bypass source rights, claim unverified visual similarity, or publish a broken build.

## 2. Locked product outcome

- Preserve the existing SSB Developer Universe identity, layout, palette, and live-data architecture.
- SSB Vegito (ULTRA DBL61-01U / character 554) remains the main hero.
- Broly: Fury (LEGEND DBL95-02L / character 730) remains the first anatomy/pop-out benchmark.
- Use a half-body portrait: torso remains behind/inside the frame; only source-supported hair/head/hand/fist/forearm/elbow/shoulder regions cross the foreground frame.
- Keep character anatomy, rear/front frame, aura, lightning, impact and particles as independently controlled layers.
- Preserve eight ULTRA/LEGEND supporting slots and improve each character's own crop, aura and motion.
- Animate actual Developer Intelligence values. README media may autoplay; player controls must control actual available frames.
- Target human visual acceptance: 98/100 under the existing rubric, never an invented automated similarity claim.

## 3. Same-day execution order and deliverables

### Gate A — repository/QA correctness
- Reconcile README media references, asset validators and CI.
- Run the artwork workflow and record its URL, commit, conclusion and failed step (if any).
- Preserve a green last-known-good build; do not overwrite valid artifacts with failed output.

### Gate B — source and anatomy readiness
- Verify each asset's source, checksum, resolution, alpha channel and documented publication rights.
- For Broly, require a production master meeting the repository source gate, then annotate real hair/head/torso/arm/hand regions, pivots and occlusion order.
- Do not upscale a low-resolution flattened cutout and describe it as a production rig.
- If no eligible master/permission evidence is available by the deadline, deliver the renderer/player and a clearly labelled original test scene or aura-only fallback; keep unapproved DB-derived assets out of public production output.

### Gate C — Broly frame-break benchmark
- Approve a still contact sheet before animation.
- Render background/rear frame/body/front frame/anatomical pop-out/aura-front/particles in correct depth order.
- Require at least two source-supported anatomical crossings, clear torso occlusion, clean alpha edges and no doubled contours.
- Animate body parts independently only when their masks and pivots are reviewed. Otherwise label the result aura-only.

### Gate D — Vegito hero
- Preserve the established SSB Vegito identity and composition.
- Correct crop, mask and depth order; author a Vegito-specific cyan/blue aura and timing.
- Do not reuse Broly's aura by recoloring it.
- Keep body static if no validated anatomical rig is ready; never claim articulated motion without it.

### Gate E — eight-character Showcase
- Preserve eight slots and verified ULTRA/LEGEND eligibility.
- Give each character a distinct aura origin, silhouette, direction, cadence, particles and safe zones.
- Apply real pop-out only where source anatomy supports it.
- Keep cards readable on desktop and mobile; use honest static/aura-only fallbacks where a rig is unavailable.

### Gate F — player and Developer Intelligence
- Keep live metrics bound to the existing verified snapshot; never animate invented values.
- Ensure Play/Pause/Loop/seek/speed controls operate on real frame data.
- If no production scene exists, keep controls disabled and explain the missing asset; do not ship a decorative Play button.
- Retain autoplay GIF fallback and reduced-motion support.

### Gate G — final acceptance and publication
- Run code, asset, browser, responsive, animation-loop, file-size and provenance checks.
- Capture final desktop/mobile previews and contact sheets.
- Record a human review for each character. A 98/100 score requires the documented rubric and owner sign-off; any critical veto defect fails the scene.
- Commit validated changes directly to `main` as requested; do not create a new pull request or add a merge step.
- Direct pushes do not waive CI, provenance, source-resolution, browser, or human visual-acceptance gates.
- If a gate remains blocked, publish only the verified safe improvements and record the exact unfinished deliverables; never label the profile 100% complete.

## 4. Status ledger at direct-main execution

- Repository audit and root-cause documentation: completed and present in `docs/visual/`.
- Profile asset QA alignment is already wired into `.github/workflows/validate-profile-artwork.yml` on `main`; the workflow explicitly runs `.github/scripts/validate_profile_assets.py`.
- DBLegends roster source-lock: PR #18 remains a separate open draft at last inspection.
- Broly production master/anatomical rig: blocked by missing approved high-resolution source and unresolved permission evidence.
- Vegito production anatomical rig: not yet accepted; existing concept is not proof of articulated animation.
- Eight-card Showcase: existing animated asset exists, but character-specific 98% visual acceptance is not established.
- Interactive player: scaffold exists; production `player/scene.json` and approved frame sequence are not yet present.
- 98% final acceptance: not achieved or claimed.

## 5. Reporting format

Every progress update must state:
1. Completed work and exact commit/PR/artifact.
2. Current running or completed validation and its result.
3. Remaining work, named blocker and its cause/impact.
4. Primary fix and fallback.
5. Whether the 23:59 WIB delivery target remains achievable.

No progress claim without repository evidence. No "complete" label for an unreviewed concept render.
