#!/usr/bin/env python3
"""Offline importer for the nine official Dragon Ball Legends source bundles.

The owner downloads the character pages from https://dblegends.net/character/<id>
and keeps the matching ``*_files`` folders locally. The raw bundles are large and
contain unrelated site assets, so they are never committed. This script reads
them from a local directory, derives one compact WebP per unit, records the
source file names and SHA-256 hashes in ``data/legends-roster-v2.json`` and
rebuilds the animated roster SVGs in ``assets/legends/`` from that artwork.

Rights status is NOT changed by this tool. Every unit stays
``blocked_pending_rights_review`` until real permission evidence is recorded.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data" / "legends-roster-v2.json"
OUT_DIR = ROOT / "assets" / "legends"
ART_DIR = OUT_DIR / "characters"

# id -> (DBL code, sources, asset_kind, aura primary, aura secondary, pose hint)
# asset_kind: "cutout" keeps transparent artwork, "card" keeps the official
# HopeCard composition (used where the bundle has no transparent master).
PLAN = {
    554: ("DBL61-01U", ["0554_VegitoSSGSS_554_Character.png"], "cutout", "#31c8ff", "#8a70ff", None),
    508: ("DBL54-05U", ["0508_GogetaSSGSS_508_Character.png"], "cutout", "#48a7ff", "#d7f0ff", None),
    495: ("DBL51-03U", ["0495_BrolySS1_495_Character.png"], "cutout", "#b6ff3c", "#8a70ff", None),
    735: ("DBL97-01U", ["0735_GokuSS3_735_Chara1_KuwaDesigns.png", "0735_GokuSS3_735_Chara2_KuwaDesigns.png"],
          "cutout-duo", "#ffd34e", "#65caff", None),
    680: ("DBL85-01U", ["0680_GokuSS1_680__by_KuwaDesigns.png"], "cutout", "#ffd34e", "#ff8a3d", None),
    730: ("DBL95-02L", ["0730_BrolyB_730_HopeCard.png"], "card", "#7dff6b", "#e8dcff", None),
    751: ("DBL101-01L", ["0751_GokuSS4_751_HopeCard.webp"], "card", "#ff5a5a", "#ffd34e", None),
    726: ("DBL94-04L", ["0726_GokuBlackXV2_726_HopeCard.png"], "card", "#ff5ac8", "#a35cff", None),
    717: ("DBL92-01L", ["0717_VegitoSV_717_Chara_00.png"], "cutout", "#ffd34e", "#39c5ff", None),
}

GIF_TO_SVG = {
    554: "554-ssgss-vegito.svg",
    508: "508-gogeta.svg",
    495: "495-lss-broly.svg",
    735: "735-ssj3-goku-ssj2-vegeta.svg",
    680: "680-ssj-goku.svg",
    730: "730-broly-fury.svg",
    751: "751-ssj4-goku-vegeta.svg",
    726: "726-goku-black-rose.svg",
    717: "717-super-vegito.svg",
}

MAX_EDGE = 440


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def find_bundle_dir(source_dir: Path, code: str) -> Path:
    matches = [p for p in source_dir.iterdir() if p.is_dir() and p.name.endswith("_files") and code in p.name]
    if len(matches) != 1:
        raise SystemExit(f"expected exactly one *_files folder containing {code} in {source_dir}, found {len(matches)}")
    return matches[0]


def crop_alpha(image: Image.Image) -> Image.Image:
    rgba = image.convert("RGBA")
    bbox = rgba.getchannel("A").getbbox()
    return rgba.crop(bbox) if bbox else rgba


def fit(image: Image.Image, max_w: int, max_h: int) -> Image.Image:
    ratio = min(max_w / image.width, max_h / image.height, 1.0)
    if ratio < 1.0:
        image = image.resize((max(1, round(image.width * ratio)), max(1, round(image.height * ratio))), Image.Resampling.LANCZOS)
    return image


def build_asset(bundle: Path, cid: int, cfg) -> tuple[Image.Image, list[dict]]:
    code, sources, kind, *_ = cfg
    inputs = []
    loaded = []
    for name in sources:
        path = bundle / name
        if not path.is_file():
            raise SystemExit(f"{cid}: source file missing: {path}")
        raw = path.read_bytes()
        img = Image.open(io.BytesIO(raw))
        inputs.append({
            "file": name,
            "sha256": sha256_bytes(raw),
            "bytes": len(raw),
            "width": img.width,
            "height": img.height,
        })
        loaded.append(img)

    if kind == "cutout":
        out = fit(crop_alpha(loaded[0]), MAX_EDGE, MAX_EDGE)
    elif kind == "cutout-duo":
        halves = [fit(crop_alpha(img), 240, MAX_EDGE) for img in loaded]
        gap = -18
        width = sum(h.width for h in halves) + gap * (len(halves) - 1)
        height = max(h.height for h in halves)
        out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        x = 0
        for h in halves:
            out.alpha_composite(h, (x, height - h.height))
            x += h.width + gap
        out = fit(out, 420, MAX_EDGE)
    else:  # card: opaque official composition
        out = fit(loaded[0].convert("RGB"), 240, MAX_EDGE)
    return out, inputs


def save_webp(image: Image.Image) -> tuple[bytes, str]:
    buf = io.BytesIO()
    if image.mode == "RGBA":
        image.save(buf, format="WEBP", quality=82, method=6)
    else:
        image.save(buf, format="WEBP", quality=82, method=6)
    data = buf.getvalue()
    return data, base64.b64encode(data).decode("ascii")


def esc(value) -> str:
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def render_svg(item: dict, svg_name: str, data_uri: str, asset_type: str) -> str:
    cid = item["id"]
    _, _, kind, primary, secondary, _ = PLAN[cid]
    title = f'{item["name"]} ({item["code"]})'
    dual = "duo" in kind or cid == 751
    desc = (
        f'{item["name"]} — Dragon Ball Legends character artwork from the owner-supplied '
        f'dblegends.net/character/{cid} page bundle. Fan-profile use with attribution; '
        f'aura, frame and motion are original. Source status: rights review pending.'
    )
    w, h = (400, 440) if dual and kind == "cutout-duo" else None, None
    # Geometry per asset kind
    if kind == "card":
        img_w, img_h = 200, 400
        ix, iy = (480 - img_w) / 2, 54
        clip = f'<clipPath id="card-clip"><rect x="{ix}" y="{iy}" width="{img_w}" height="{img_h}" rx="14"/></clipPath>'
        image_markup = (
            f'<g clip-path="url(#card-clip)">'
            f'<rect x="{ix}" y="{iy}" width="{img_w}" height="{img_h}" fill="#0b1020"/>'
            f'<image href="{data_uri}" x="{ix}" y="{iy}" width="{img_w}" height="{img_h}" preserveAspectRatio="xMidYMid meet"/>'
            f'</g>'
            f'<rect x="{ix}" y="{iy}" width="{img_w}" height="{img_h}" rx="14" fill="none" stroke="{primary}" stroke-width="3" opacity=".85"/>'
        )
        annual = ""
    else:
        # aspect from the embedded asset is read by the receiver; keep a fixed box
        img_w, img_h = (380, 410) if dual else (300, 410)
        ix, iy = (480 - img_w) / 2, 76
        clip = ""
        image_markup = (
            f'<image href="{data_uri}" x="{ix}" y="{iy}" width="{img_w}" height="{img_h}" '
            f'preserveAspectRatio="xMidYMax meet"/>'
        )
        annual = ""

    meta = (
        f'<metadata id="legends-source" data-roster-id="{cid}" data-dbl-code="{esc(item["code"])}" '
        f'data-source="{esc(item["page"])}" data-asset="{esc(item["public_asset"]["path"])}" '
        f'data-asset-type="{esc(asset_type)}"/>'
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 540" role="img" aria-labelledby="title desc">',
        f' <title id="title">{esc(title)} — animated roster card</title>',
        f' <desc id="desc">{esc(desc)}</desc>',
        f" {meta}",
        " <defs>",
        f'  <linearGradient id="aura" x1="0" y1="1" x2="1" y2="0"><stop stop-color="{primary}" stop-opacity=".05"/>'
        f'<stop offset=".5" stop-color="{primary}" stop-opacity=".9"/><stop offset="1" stop-color="{secondary}" stop-opacity=".2"/></linearGradient>',
        f'  <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#eaf5ff"/>'
        f'<stop offset=".45" stop-color="{primary}"/><stop offset="1" stop-color="#26334e"/></linearGradient>',
        '  <filter id="glow"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
        '  <filter id="soft"><feGaussianBlur stdDeviation="17"/></filter>',
        f"  {clip}" if clip else "",
        " </defs>",
        ' <g fill="none" stroke-linecap="round" stroke-linejoin="round">',
        f'  <ellipse cx="240" cy="272" rx="156" ry="205" stroke="url(#aura)" stroke-width="27" opacity=".45" filter="url(#soft)">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 240 272" to="360 240 272" dur="9s" repeatCount="indefinite"/></ellipse>',
        f'  <ellipse cx="240" cy="272" rx="148" ry="191" stroke="{primary}" stroke-width="4" stroke-dasharray="44 28 9 36" opacity=".85" filter="url(#glow)">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 240 272" to="-360 240 272" dur="13s" repeatCount="indefinite"/></ellipse>',
        '  <path d="M54 168 L54 84 L150 84 M330 84 L426 84 L426 170 M54 373 L54 456 L150 456 M330 456 L426 456 L426 373" stroke="url(#metal)" stroke-width="7" opacity=".95"/>',
        f'  <path d="M66 174 L66 96 L146 96 M334 96 L414 96 L414 173" stroke="{primary}" stroke-width="2" opacity=".7"/>',
        " </g>",
        ' <g class="energy" filter="url(#glow)" fill="none" stroke-linecap="round">',
        f'  <path d="M34 310 Q108 206 166 246 T300 211 T444 176" stroke="{primary}" stroke-width="6" stroke-dasharray="24 18">'
        f'<animate attributeName="stroke-dashoffset" values="0;-84" dur="1.8s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values=".35;1;.35" dur="2.4s" repeatCount="indefinite"/></path>',
        f'  <path d="M42 360 Q128 440 202 365 T430 310" stroke="{secondary}" stroke-width="4" stroke-dasharray="12 22">'
        f'<animate attributeName="stroke-dashoffset" values="0;68" dur="2.1s" repeatCount="indefinite"/></path>',
        " </g>",
        f' <g class="character">',
        f'  <g transform="translate(0 0)">',
        f"   {image_markup}",
        f'   <animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="3.4s" repeatCount="indefinite"/>',
        "  </g>",
        " </g>",
        f' <g fill="{secondary}" filter="url(#glow)">',
        f'  <circle cx="84" cy="238" r="4"><animate attributeName="cy" values="238;208;238" dur="2s" repeatCount="indefinite"/></circle>',
        f'  <circle cx="395" cy="350" r="5"><animate attributeName="cy" values="350;315;350" dur="2.7s" repeatCount="indefinite"/></circle>',
        f'  <circle cx="355" cy="115" r="3"><animate attributeName="r" values="2;6;2" dur="1.9s" repeatCount="indefinite"/></circle>',
        " </g>",
        ' <style><![CDATA[@media(prefers-reduced-motion:reduce){animate,animateTransform{display:none}}]]></style>',
        "</svg>",
        "",
    ]
    return "\n".join(part for part in parts if part != "")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", required=True, type=Path, help="directory that contains the dblegends *_files folders")
    parser.add_argument("--write", action="store_true", help="write assets, manifest and SVGs (default: dry run report)")
    args = parser.parse_args()

    if not args.source_dir.is_dir():
        raise SystemExit(f"source directory not found: {args.source_dir}")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in manifest["characters"]}
    if set(by_id) != set(PLAN):
        raise SystemExit("manifest roster does not match the importer plan")

    ART_DIR.mkdir(parents=True, exist_ok=True)
    for cid, cfg in PLAN.items():
        code, sources, kind, *_ = cfg
        bundle = find_bundle_dir(args.source_dir, code)
        image, inputs = build_asset(bundle, cid, cfg)
        data, b64 = save_webp(image)
        asset_rel = f"assets/legends/characters/{cid}.webp"
        item = by_id[cid]
        item["local_inputs"] = inputs
        item["public_asset"] = {
            "path": asset_rel,
            "type": kind,
            "width": image.width,
            "height": image.height,
            "bytes": len(data),
            "sha256": sha256_bytes(data),
            "derived_from": [i["file"] for i in inputs],
        }
        svg_name = GIF_TO_SVG[cid]
        svg = render_svg(item, svg_name, f"data:image/webp;base64,{b64}", kind)
        print(f"{cid} {code}: {asset_rel} {image.width}x{image.height} {len(data)//1024} KiB from {', '.join(sources)}")
        if args.write:
            (ROOT / asset_rel).write_bytes(data)
            (OUT_DIR / svg_name).write_text(svg, encoding="utf-8")

    manifest["updated_on"] = date.today().isoformat()
    manifest["input_ingestion"] = {
        "tool": ".github/scripts/import_legends_inputs.py",
        "note": "Derived from the owner-supplied dblegends.net page bundles. Raw bundles are not committed. Rights review remains required.",
    }
    if args.write:
        MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("wrote assets, SVGs and data/legends-roster-v2.json")
    else:
        print("dry run: no files written (add --write)")


if __name__ == "__main__":
    main()
