#!/usr/bin/env python3
"""Deprecated third-party artwork fetcher.

Remote image retrieval and automatic cutout generation are intentionally disabled.
The production profile workflow must use reviewed local assets only. A missing
asset is a blocking input error, not permission to download a replacement.
"""
from __future__ import annotations

import sys


def main() -> int:
    print(
        "REMOTE CHARACTER ART FETCH DISABLED.\n"
        "This script no longer downloads artwork from X or any third-party host.\n"
        "Restore a locally reviewed asset only after its provenance and permission "
        "evidence have been checked.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
