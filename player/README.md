# Legends Motion Player

A standalone, accessible browser player for locally generated animation frames. This is infrastructure only; it intentionally contains no character art and is not a claim that a Dragon Ball Legends character scene is complete.

## Add an approved scene

Create `scene.json` beside `index.html` only after a real, approved frame sequence exists:

```json
{
  "title": "Approved character scene",
  "fps": 24,
  "frames": [
    "frames/frame-0000.webp",
    "frames/frame-0001.webp"
  ]
}
```

Place frame files under `player/frames/`. The runtime accepts only unique, same-origin WebP, PNG, or JPEG paths within that directory. It rejects traversal, remote/data URLs, query strings, unsupported fields, invalid frame counts, and invalid FPS. The manifest is limited to 64 KB and 600 frames.

## Runtime and resource safeguards

- Loads the first frame before enabling playback.
- Uses a small eight-image least-recently-used cache instead of decoding and retaining every frame.
- Validates title, integer FPS (1–60), frame count (2–600), unique paths, and local path policy at runtime.
- Reports missing or invalid scenes without pretending a static placeholder is an animation.
- Uses asynchronous image decoding where supported.

## Controls and accessibility

- Play/Pause button; no autoplay.
- Timeline seek, loop toggle, and 0.5×–2× playback speed.
- Space toggles playback; Left/Right steps one frame.
- Honors `prefers-reduced-motion` by keeping a static preview.
- Keyboard focus indicators and semantic labels.
- Mobile layout and no audio.

## Integration contract

The renderer should export one deterministic frame sequence per canonical scene timeline. Character pose, aura, particles, occlusion, and frame layers must be composited into those frames from the same timeline. The player displays the actual rendered sequence; it does not synthesize character motion.

Do not add `scene.json` until a real approved frame sequence exists. A static placeholder must not be represented as completed animation. Rights/provenance approval is a release gate for any third-party character artwork.


## Offline approved-scene intake

A local frame sequence can be installed with the offline importer:

1. Create `assets/approved-scenes/<scene-id>/source/`.
2. Add consecutively numbered frames: `frame_0000.png`, `frame_0001.png`, and so on.
3. Add `assets/approved-scenes/<scene-id>/provenance.json` beside the `source/` directory.
4. Record the SHA-256 of every frame in `frame_sha256`.
5. Record the source origin, rights holder, permission evidence, permitted operations, underlying-IP permission status, and a human rights-review attestation.
6. Run:

```bash
python .github/scripts/import_approved_scene.py \
  --input-dir assets/approved-scenes/<scene-id>/source \
  --scene-id <scene-id> \
  --title "Approved scene title" \
  --fps 24
```

The importer validates local files only. It rejects remote URLs, symlinks, missing/gapped frames, inconsistent canvas dimensions, invalid images, unapproved rights, incomplete SHA-256 inventories, and oversized inputs. It creates `player/frames/<scene-id>/` and `player/scene.json` only when all gates pass. It refuses to overwrite an existing player scene.

The importer does not grant rights. For a derivative of third-party characters or game assets, the underlying intellectual-property permission must also be documented as approved. Attribution, public availability, or a fan-art label alone is not sufficient.

The legacy `.github/scripts/record_play.py` entry point is now a fail-closed deprecation stub. It performs no browser navigation, remote capture, or download.
