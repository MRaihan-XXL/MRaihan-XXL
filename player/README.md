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
