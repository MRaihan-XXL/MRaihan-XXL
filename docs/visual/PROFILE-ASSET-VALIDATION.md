# Profile asset validation gate

The profile now has an automated validator for local README image references and the eight-card ULTRA/LEGEND roster invariants. It checks that local images exist, stay under 12 MB, the roster contains exactly four ULTRA and four LEGEND units, and SSB Vegito remains a separate main hero.

The workflow stages generated previews, runs validation, and only then commits the visual QA evidence. A failed validation blocks the workflow before the evidence commit.
