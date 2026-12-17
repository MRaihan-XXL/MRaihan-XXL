#!/usr/bin/env python3
"""Render a reference-guided Broly pop-out concept from the verified repo cutout.

This is a visual proof only. It does not upscale the source into a production master,
does not invent anatomy, and does not claim official in-game animation.
"""
from __future__ import annotations
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "assets/characters/cut_730.webp"
OUT = ROOT / "generated/broly-segmentation"
W, H = 1280, 960
FRAMES = 20
FRAME_MS = 100
CHAR_X, CHAR_Y = 365, 35
CHAR_W, CHAR_H = 650, 812
CARD = (300, 190, 980, 815)
GREEN = (115, 255, 105)
PURPLE = (174, 104, 255)
WHITE = (230, 250, 255)

def font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def make_background() -> Image.Image:
    im = Image.new("RGBA", (W, H), (5, 8, 17, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((300, 70, 1080, 850), fill=(18, 82, 54, 95))
    gd.ellipse((440, 170, 970, 740), fill=(26, 34, 84, 80))
    gd.ellipse((520, 250, 850, 660), fill=(55, 96, 42, 55))
    glow = glow.filter(ImageFilter.GaussianBlur(125))
    im.alpha_composite(glow)
    return im

def make_pop_mask(size: tuple[int, int]) -> Image.Image:
    # Source-space contour intentionally covers only the recognizable upper
    # silhouette (hair/head and forward fist), not a fabricated body cut.
    source_mask = Image.new("L", (320, 400), 0)
    d = ImageDraw.Draw(source_mask)
    d.polygon([
        (5, 212), (10, 142), (24, 92), (49, 65), (82, 52),
        (122, 56), (160, 75), (193, 103), (215, 77),
        (240, 56), (276, 64), (303, 92), (318, 130),
        (319, 197), (306, 229), (286, 241), (267, 218),
        (244, 196), (224, 182), (206, 191), (190, 224),
        (168, 245), (135, 255), (97, 251), (61, 239),
        (29, 226)
    ], fill=255)
    return source_mask.resize(size, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(0.35))

def draw_energy(frame: Image.Image, phase: float, cx: int, cy: int) -> None:
    # Soft aura rings
    aura = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aura)
    pulse = 1.0 + .035 * math.sin(phase * math.tau)
    for i in range(7):
        rx = int((265 + i * 21) * pulse)
        ry = int((340 + i * 20) * pulse)
        alpha = max(8, 48 - i * 5)
        color = GREEN if i % 2 == 0 else PURPLE
        ad.ellipse((cx-rx, cy-ry, cx+rx, cy+ry), outline=(*color, alpha), width=8 if i < 2 else 4)
    aura = aura.filter(ImageFilter.GaussianBlur(15))
    frame.alpha_composite(aura)

    # Controlled lightning arcs stay outside face and fist safe areas.
    bolts = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bolts)
    for side in (-1, 1):
        base_x = cx + side * (330 + int(12 * math.sin(phase * math.tau)))
        points = []
        y = 150 + int(25 * math.sin(phase * math.tau + side))
        for k in range(9):
            x = base_x + side * int(26 * math.sin(phase * math.tau * 1.7 + k * 1.3))
            points.append((x, y + k * 72))
        bd.line(points, fill=(*GREEN, 190), width=4, joint="curve")
        bd.line(points, fill=(220, 255, 230, 100), width=11, joint="curve")
    bolts = bolts.filter(ImageFilter.GaussianBlur(3))
    frame.alpha_composite(bolts)

def draw_frame_plate(frame: Image.Image) -> None:
    plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(plate)
    d.rounded_rectangle(CARD, radius=34, fill=(8, 15, 26, 185), outline=(115, 255, 105, 105), width=3)
    # Corner brackets and a fine inner rule
    d.rounded_rectangle((CARD[0]+13, CARD[1]+13, CARD[2]-13, CARD[3]-13),
                        radius=25, outline=(206, 232, 244, 45), width=2)
    d.line((CARD[0]+42, CARD[1]+44, CARD[0]+170, CARD[1]+44), fill=(*GREEN, 210), width=4)
    d.line((CARD[2]-165, CARD[3]-42, CARD[2]-42, CARD[3]-42), fill=(*PURPLE, 200), width=4)
    frame.alpha_composite(plate)

def draw_typography(frame: Image.Image) -> None:
    d = ImageDraw.Draw(frame)
    d.text((72, 70), "LEGENDS SHOWCASE  /  CHARACTER STUDY", font=font(19, True), fill=(175, 203, 220, 220))
    d.text((72, 105), "BROLY: FURY", font=font(42, True), fill=(239, 248, 255, 255), stroke_width=1, stroke_fill=(14, 23, 33, 255))
    d.text((76, 155), "DBL95-02L   •   LEGEND   •   GRN", font=font(16, True), fill=(*GREEN, 245))
    d.text((72, 875), "FURY UNLEASHED", font=font(18, True), fill=(225, 238, 246, 225))
    d.text((900, 875), "2.5D POP-OUT STUDY", font=font(13, True), fill=(160, 183, 202, 205))
    d.text((72, 910), "REFERENCE-GUIDED CONCEPT  /  NOT OFFICIAL GAME ANIMATION", font=font(12, True), fill=(122, 145, 164, 180))

def render() -> dict:
    if not SOURCE.is_file():
        raise SystemExit(f"Missing verified pose source: {SOURCE}")
    OUT.mkdir(parents=True, exist_ok=True)
    source = Image.open(SOURCE).convert("RGBA")
    if source.size != (320, 400):
        raise SystemExit(f"Unexpected source dimensions: {source.size}")
    char = source.resize((CHAR_W, CHAR_H), Image.Resampling.LANCZOS)
    pop_mask = make_pop_mask(char.size)
    frames = []
    poster_image = None
    for i in range(FRAMES):
        phase = i / FRAMES
        canvas = make_background()
        draw_energy(canvas, phase, 690, 465)
        draw_frame_plate(canvas)

        # A restrained 2 px idle drift gives life without implying a body rig.
        dx = round(2 * math.sin(phase * math.tau))
        dy = round(2 * math.cos(phase * math.tau))
        base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        base.alpha_composite(char, (CHAR_X + dx, CHAR_Y + dy))
        canvas.alpha_composite(base)

        # The frame is drawn above the full character; selected silhouette
        # regions are then restored above the frame to create the pop-out read.
        border = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(border)
        bd.rounded_rectangle(CARD, radius=34, outline=(196, 222, 238, 215), width=5)
        bd.line((CARD[0]+8, CARD[1]+5, CARD[2]-8, CARD[1]+5), fill=(*GREEN, 230), width=3)
        bd.line((CARD[2]-5, CARD[1]+20, CARD[2]-5, CARD[3]-20), fill=(*PURPLE, 210), width=3)
        canvas.alpha_composite(border)

        top = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pop = Image.new("RGBA", char.size, (0, 0, 0, 0))
        pop.paste(char, (0, 0), pop_mask)
        top.alpha_composite(pop, (CHAR_X + dx, CHAR_Y + dy))
        canvas.alpha_composite(top)

        # Sparse moving sparks, deliberately kept away from the face.
        sparks = ImageDraw.Draw(canvas)
        for k in range(18):
            angle = (k / 18) * math.tau + phase * math.tau
            radius_x = 340 + 25 * math.sin(phase * math.tau + k)
            radius_y = 365 + 18 * math.cos(phase * math.tau + k)
            x = int(690 + math.cos(angle) * radius_x)
            y = int(465 + math.sin(angle) * radius_y)
            r = 2 + (k % 3)
            color = (* (GREEN if k % 2 == 0 else PURPLE), 170)
            sparks.ellipse((x-r, y-r, x+r, y+r), fill=color)
        draw_typography(canvas)
        if i == 0:
            poster_image = canvas.convert("RGB")
        gif_frame = canvas.convert("RGB").resize((960, 720), Image.Resampling.LANCZOS)
        frames.append(gif_frame.quantize(colors=192, method=Image.Quantize.MEDIANCUT))

    gif_path = OUT / "broly-popout-concept.gif"
    frames[0].save(gif_path, save_all=True, append_images=frames[1:], duration=FRAME_MS,
                   loop=0, optimize=True, disposal=2)
    png_path = OUT / "broly-popout-concept-poster.png"
    poster_image.save(png_path, optimize=True)

    report = {
        "schema_version": 1,
        "status": "CONCEPT_RENDERED_NOT_PRODUCTION_APPROVED",
        "source": str(SOURCE.relative_to(ROOT)),
        "source_dimensions": list(source.size),
        "render_dimensions": [W, H],
        "gif_dimensions": [960, 720],
        "poster_dimensions": [W, H],
        "frame_count": FRAMES,
        "frame_duration_ms": FRAME_MS,
        "loop": True,
        "body_motion": "none; only 2px whole-cutout drift",
        "motion_type": ["aura pulse", "perimeter lightning", "moving particles", "2.5D silhouette overlay"],
        "popout_regions": ["hair/head silhouette", "forward fist/upper silhouette"],
        "source_art_upscaled_for_concept_only": True,
        "production_source_gate": "BLOCKED",
        "limitations": [
            "The source is 320x400 and remains too small for a final large hero master.",
            "Pop-out mask is a hand-authored broad silhouette region, not anatomical segmentation.",
            "No hidden anatomy was fabricated and no independent body rig was created.",
            "This is an original motion/layout treatment around the existing reference cutout, not official game animation."
        ],
        "outputs": [str(gif_path.relative_to(ROOT)), str(png_path.relative_to(ROOT))]
    }
    (OUT / "broly-popout-concept-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report

if __name__ == "__main__":
    render()
