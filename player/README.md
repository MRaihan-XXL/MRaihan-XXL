# Legends Motion Player

A standalone, accessible browser player for locally generated animation frames. This is infrastructure only; it intentionally contains no character art.

## Add a scene

Create `scene.json` beside `index.html`:

```json
{
  "title": "ULTRA SSGSS Vegito",
  "fps": 24,
  "frames": [
    "../generated/vegito/frame-0000.webp",
    "../generated/vegito/frame-0001.webp"
  ]
}
```

Use at least two same-origin frame paths. Keep frames in a generated asset directory and do not hotlink third-party art. The player preloads all frames and rejects cross-origin frame URLs.

## Controls and accessibility

- Play/Pause button; no autoplay.
- Timeline seek, loop toggle, and 0.5×–2× playback speed.
- Space toggles playback; Left/Right steps one frame.
- Honors `prefers-reduced-motion` by keeping a static poster.
- Keyboard focus indicators and semantic labels.
- Mobile layout and no audio.

## Integration contract

The renderer should export one deterministic frame sequence per canonical scene timeline. Character pose, aura, particles, occlusion, and frame layers must be composited into those frames from the same timeline. The player does not fake character motion; it displays the actual rendered sequence.

Do not add `scene.json` until a real approved frame sequence exists. A static placeholder must not be represented as completed animation.
