"""Record a character's Play animation at NORMAL speed via CDP screencast.

Screenshots are far too slow under swiftshader (~7 s/frame); Page.startScreencast
streams compositor frames in real time. Real timestamps are kept for true GIF speed.
"""
import base64
import json
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

OUT_ROOT = Path(r"C:\Users\WORKPLUS\AppData\Local\Temp\opencode")
CAPTURE_MS = 9500  # covers a full play-through with margin

# Ad/tracker domains starve the CPU under software rendering (page rAF ~4 fps
# with them, materially faster without). The card art itself never comes from these.
AD_PATTERNS = [
    "doubleclick.net", "googlesyndication", "googleadservices", "google-analytics",
    "googletagmanager", "criteo", "liadm", "rlcdn", "adsrvr", "rubiconproject",
    "pubmatic", "adnxs", "3lift", "gumgum", "casalemedia", "venatus", "affec.tv",
    "id5-sync", "openx", "sharethrough", "triplelift", "vidazoo", "sonobi",
    "medianet", "magnite", "indexexchange", "thetradesk", "carbon-cdn", "ccgateway",
    "bids.ws", "ozone-project", "fastlane", "fundingchoices", "imasdk", "clean.gg",
    "amazon-adsystem", "adform", "taboola", "outbrain", "onetrust", "cookiebot",
    "privacy-location", "onetrust", "scorecardresearch", "quantserve", "zedo",
]


def block_ads(route):
    url = route.request.url.lower()
    if any(p in url for p in AD_PATTERNS):
        route.abort()
    else:
        route.continue_()


def record(char_id: int, illust: int | None = None) -> Path:
    out = OUT_ROOT / f"play_{char_id}_{illust if illust is not None else 'd'}"
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*"):
        f.unlink()

    with sync_playwright() as p:
        # Default launch uses the machine GPU (AMD D3D11, ~47 fps here).
        # Never force swiftshader: it caps the page's WebGL play animation at ~4 fps.
        b = p.chromium.launch(
            executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            headless=True,
        )
        pg = b.new_page(viewport={"width": 1400, "height": 1200}, device_scale_factor=1)
        pg.route("**/*", block_ads)
        pg.goto(f"https://dblegends.net/character/{char_id}", wait_until="domcontentloaded", timeout=90000)
        pg.wait_for_timeout(4000)
        if illust is not None:
            pg.evaluate(
                "(i) => { const b = document.querySelectorAll('#ca-ill button')[i]; if (b) b.click(); }",
                illust,
            )
            pg.wait_for_timeout(3500)

        cv = pg.locator("#ca-cv")
        cv.scroll_into_view_if_needed()
        box = cv.bounding_box()
        w, h = int(box["width"]), int(box["height"])
        pg.set_viewport_size({"width": w, "height": h})
        pg.evaluate(
            """(b) => {
              const c = document.getElementById('ca-cv');
              c.style.position='fixed'; c.style.left='0px'; c.style.top='0px';
              c.style.width=b.w+'px'; c.style.height=b.h+'px';
              c.style.background='#080b12'; c.style.zIndex='999999';
              document.documentElement.style.overflow='hidden';
            }""",
            {"w": w, "h": h},
        )
        pg.wait_for_timeout(300)
        print(char_id, "canvas:", w, "x", h, flush=True)

        play = pg.locator("#ca-play")
        has_play = play.count() > 0
        label = play.first.inner_text() if has_play else "-"
        if has_play and "play" in label.lower():
            pg.evaluate("document.getElementById('ca-play').click()")
        print(char_id, "play:", label, flush=True)

        cdp = pg.context.new_cdp_session(pg)
        cdp.send("Page.enable")
        captured: list[tuple[float, bytes]] = []

        def on_frame(params):
            captured.append(
                (params["metadata"]["timestamp"], base64.b64decode(params["data"]))
            )
            try:
                cdp.send("Page.screencastFrameAck", {"sessionId": params["sessionId"]})
            except Exception:
                pass

        cdp.on("Page.screencastFrame", on_frame)
        cdp.send(
            "Page.startScreencast",
            {
                "format": "jpeg",
                "quality": 92,
                "maxWidth": w,
                "maxHeight": h,
                "everyNthFrame": 1,
            },
        )
        pg.wait_for_timeout(CAPTURE_MS)
        try:
            cdp.send("Page.stopScreencast")
        except Exception:
            pass
        pg.wait_for_timeout(300)
        fps = len(captured) / (CAPTURE_MS / 1000)
        print(char_id, f"screencast fps: {fps:.1f} ({len(captured)} frames)", flush=True)
        b.close()

    if not captured:
        raise SystemExit(f"{char_id}: no screencast frames captured")

    stamps = [ts for ts, _ in captured]
    for i, (_, data) in enumerate(captured):
        im = Image.open(BytesIO(data)).convert("RGB")
        if im.size != (w, h):
            im = im.resize((w, h), Image.Resampling.LANCZOS)
        im.save(out / f"frame_{i:03d}.png")

    durs = [stamps[i + 1] - stamps[i] for i in range(len(stamps) - 1)]
    if durs:
        med = sorted(durs)[len(durs) // 2]
        durs.append(med)
    durations_ms = [max(15, int(round(d * 1000))) for d in durs]
    (out / "timing.json").write_text(json.dumps({"durations_ms": durations_ms}), encoding="utf-8")
    print(
        f"frames: {len(durations_ms)}, span: {sum(durations_ms) / 1000:.1f}s, "
        f"median step: {sorted(durations_ms)[len(durations_ms) // 2]}ms",
        flush=True,
    )
    return out


if __name__ == "__main__":
    cid = int(sys.argv[1])
    ill = int(sys.argv[2]) if len(sys.argv) > 2 else None
    print("recorded:", record(cid, ill))
