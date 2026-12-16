#!/usr/bin/env python3
"""Entry point for the Developer Intelligence snapshot collector.

Usage:
    python .github/scripts/collect_analytics.py            # light refresh; heavy if stale
    python .github/scripts/collect_analytics.py --heavy    # force daily metrics
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from analytics.collector import main  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--heavy", action="store_true", help="refresh daily metrics now")
    args = parser.parse_args()
    main(force_heavy=args.heavy)
