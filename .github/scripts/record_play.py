#!/usr/bin/env python3
"""Deprecated remote capture entry point.

This script intentionally performs no browser navigation, network requests,
site capture, or asset download. The repository's current source policy requires
offline intake of locally supplied, rights-cleared frame sequences.
"""
from __future__ import annotations

import sys


def main() -> int:
    print(
        "REMOTE CHARACTER CAPTURE DISABLED.\n"
        "Do not automate capture from DBLegends or other third-party game sites.\n"
        "For a rights-cleared local sequence, use .github/scripts/import_approved_scene.py "
        "with assets/approved-scenes/<scene-id>/source and a reviewed provenance.json.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
