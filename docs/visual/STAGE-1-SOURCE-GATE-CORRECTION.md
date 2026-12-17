# Stage 1 execution — source quality gate correction

Date: 2026-12-17
Branch: `feat/broly-visual-quality-gate-v1`

## New finding
The earlier preparation script accepted any source at least 300 × 400 px, even though the quality assessment correctly said the existing 320 × 400 Broly cutout was not suitable for a large hero. This was a logic mismatch: the prep script could report PASS while the production source was still too small.

## Correction implemented
- Added SHA-256 provenance measurement for the exact source bytes.
- Added an explicit production-resolution gate: minimum short edge 900 px and long edge 1400 px.
- Kept review-pack preparation successful even when production source quality is blocked. This separates `review pack generated` from `production artwork approved`.
- Added explicit fields for resolution gate, blocking reasons, mask status, pivot status, and production master approval.
- Increased review artifact retention from 14 to 30 days. Durable source-of-truth remains the committed manifest and stage status, not the temporary artifact.

## Current expected result
The current 320 × 400 image remains valid for pose review and coordinate annotation preparation, but the production source gate must report BLOCKED. No upscaling or generated anatomy is accepted as a substitute.

## Root cause / impact / solution / fallback / validation
| Problem | Root cause | Impact | Primary solution | Fallback | Validation |
|---|---|---|---|---|---|
| Prep script can pass a tiny image | Old minimum was only 300 × 400 px | False confidence that source is production-ready | Explicit short/long-edge resolution gate | Keep low-res source as pose reference only | Report must show BLOCKED for 320 × 400 |
| Source provenance is weak | No file checksum in generated report | Cannot prove reviewed source bytes stayed unchanged | SHA-256 source fingerprint | Recompute from immutable repo blob | Checksum is emitted in report and annotation template |
| Review artifact expires quickly | 14-day artifact retention | Review pack may disappear | Extend to 30 days | Keep measurements and template committed | Workflow YAML contains retention-days: 30 |

## Exit criteria still outstanding
- Acquire a higher-resolution exact-pose source with documented provenance and permitted use.
- Complete anatomical masks and pivots.
- Pass rest-pose reconstruction.
- Approve at least two true frame crossings.
- Build and inspect character-specific aura and body animation separately.
