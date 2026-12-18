#!/usr/bin/env python3
"""Ensure dashboard-only rendering never rewrites character media."""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / ".github" / "scripts" / "render_animated_assets.py"
CHARACTER_MEDIA = (
    ROOT / "assets" / "cover-animated.gif",
    ROOT / "assets" / "character-showcase-animated.gif",
)
DASHBOARD = ROOT / "assets" / "intel-dashboard-animated.gif"


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def main() -> None:
    missing = [path.relative_to(ROOT).as_posix() for path in (*CHARACTER_MEDIA, DASHBOARD) if not path.is_file()]
    if missing:
        raise SystemExit(f"DASHBOARD-ONLY TEST: missing generated inputs: {missing}")

    before = {path: digest(path) for path in CHARACTER_MEDIA}
    subprocess.run([sys.executable, str(SCRIPT), "--dashboard-only"], cwd=ROOT, check=True)
    after = {path: digest(path) for path in CHARACTER_MEDIA}
    if before != after:
        raise SystemExit("DASHBOARD-ONLY TEST: character media changed during dashboard-only rendering")

    with Image.open(DASHBOARD) as image:
        if image.format != "GIF" or getattr(image, "n_frames", 1) < 8:
            raise SystemExit("DASHBOARD-ONLY TEST: snapshot dashboard is not an animated GIF with at least 8 frames")
        if image.width < 1000 or image.height < 500:
            raise SystemExit("DASHBOARD-ONLY TEST: dashboard canvas is unexpectedly small")

    print("DASHBOARD-ONLY TEST: PASS — data dashboard refreshed; character media unchanged")


if __name__ == "__main__":
    main()
