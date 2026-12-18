(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const frame = $("frame"), playButton = $("play"), seek = $("seek"), speed = $("speed");
  const loop = $("loop"), time = $("time"), status = $("status"), empty = $("empty");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const MAX_FRAMES = 600, CACHE_LIMIT = 8, SCENE_LIMIT = 64 * 1024;
  let frames = [], index = 0, fps = 24, playing = false, raf = 0, last = 0, accumulator = 0;
  const cache = new Map();
  const setStatus = (message, error = false) => {
    status.textContent = message;
    status.classList.toggle("error", error);
  };
  const setPlaying = (next) => {
    playing = Boolean(next) && !reducedMotion.matches && frames.length > 1;
    playButton.textContent = playing ? "Pause" : "Play";
    playButton.setAttribute("aria-label", playing ? "Pause animation" : "Play animation");
    if (playing) { last = 0; accumulator = 0; raf = requestAnimationFrame(tick); }
    else cancelAnimationFrame(raf);
  };
  const safeFrameUrl = (value) => {
    if (typeof value !== "string" || value.length > 180 || value.includes("\\") || value.includes("?") || value.includes("#")) {
      throw new Error("Frame path is invalid.");
    }
    if (!/^frames\/[A-Za-z0-9][A-Za-z0-9._/-]*\.(?:webp|png|jpe?g)$/i.test(value)) {
      throw new Error("Frames must use local files inside player/frames/.");
    }
    const segments = value.split("/");
    if (segments.some((part) => !part || part === "." || part === "..")) throw new Error("Frame path traversal is not allowed.");
    const base = new URL("./", location.href);
    const url = new URL(value, base);
    if (url.origin !== location.origin || !url.pathname.startsWith(base.pathname + "frames/")) {
      throw new Error("Only player-local frame assets are allowed.");
    }
    return url.href;
  };
  const loadImage = (src) => {
    if (cache.has(src)) {
      const image = cache.get(src);
      cache.delete(src); cache.set(src, image);
      return Promise.resolve(image);
    }
    return new Promise((resolve, reject) => {
      const image = new Image();
      image.decoding = "async";
      image.onload = async () => {
        try { if (image.decode) await image.decode(); } catch (_) { /* onload already confirms a usable image */ }
        cache.set(src, image);
        while (cache.size > CACHE_LIMIT) cache.delete(cache.keys().next().value);
        resolve(image);
      };
      image.onerror = () => reject(new Error("Unable to load a frame asset."));
      image.src = src;
    });
  };
  const showFrame = async (next) => {
    if (!frames.length) return;
    index = Math.max(0, Math.min(frames.length - 1, Math.round(next)));
    const selected = index;
    seek.value = String(index);
    time.value = selected + " / " + (frames.length - 1);
    time.textContent = time.value;
    try {
      const image = await loadImage(frames[selected]);
      if (selected === index) frame.src = image.src;
    } catch (error) {
      setPlaying(false);
      setStatus(error.message, true);
    }
  };
  const tick = (now) => {
    if (!playing) return;
    if (!last) last = now;
    accumulator += Math.min(100, now - last) * Number(speed.value);
    last = now;
    const interval = 1000 / fps;
    while (accumulator >= interval) {
      accumulator -= interval;
      if (index + 1 >= frames.length) {
        if (loop.checked) { index = -1; }
        else { setPlaying(false); return; }
      }
      void showFrame(index + 1);
    }
    raf = requestAnimationFrame(tick);
  };
  async function loadScene() {
    try {
      const response = await fetch("./scene.json", { cache: "no-store" });
      if (!response.ok) throw new Error("No approved scene is installed yet (" + response.status + ").");
      const length = Number(response.headers.get("content-length") || 0);
      if (length > SCENE_LIMIT) throw new Error("Scene manifest exceeds the 64 KB safety limit.");
      const raw = await response.text();
      if (raw.length > SCENE_LIMIT) throw new Error("Scene manifest exceeds the 64 KB safety limit.");
      const scene = JSON.parse(raw);
      if (!scene || typeof scene !== "object" || Array.isArray(scene) ||
          Object.keys(scene).some((key) => !["title", "fps", "frames"].includes(key))) {
        throw new Error("Scene manifest contains unsupported fields.");
      }
      if (typeof scene.title !== "string" || !scene.title.trim() || scene.title.length > 120) {
        throw new Error("Scene title must contain 1–120 characters.");
      }
      if (!Number.isInteger(scene.fps) || scene.fps < 1 || scene.fps > 60) {
        throw new Error("fps must be an integer between 1 and 60.");
      }
      if (!Array.isArray(scene.frames) || scene.frames.length < 2 || scene.frames.length > MAX_FRAMES) {
        throw new Error("Scene must contain between 2 and 600 frames.");
      }
      fps = scene.fps;
      frames = scene.frames.map(safeFrameUrl);
      if (new Set(frames).size !== frames.length) throw new Error("Scene frame paths must be unique.");
      await loadImage(frames[0]);
      if (frames.length > 1) void loadImage(frames[1]).catch(() => {});
      seek.max = String(frames.length - 1);
      seek.disabled = false;
      playButton.disabled = false;
      empty.hidden = true;
      await showFrame(0);
      setStatus(scene.title + " · " + frames.length + " frames");
      if (reducedMotion.matches) setStatus("Static preview · reduced motion enabled");
    } catch (error) {
      setPlaying(false);
      frames = []; cache.clear();
      empty.hidden = false;
      setStatus(error.message || "Unable to load the scene.", true);
    }
  }
  playButton.addEventListener("click", () => {
    if (reducedMotion.matches) { setStatus("Playback disabled by reduced-motion preference."); return; }
    if (!playing && index === frames.length - 1) {
      if (!loop.checked) return;
      void showFrame(0);
    }
    setPlaying(!playing);
  });
  seek.addEventListener("input", () => { setPlaying(false); void showFrame(Number(seek.value)); });
  speed.addEventListener("change", () => { accumulator = 0; });
  document.addEventListener("keydown", (event) => {
    if (["INPUT", "SELECT", "TEXTAREA", "BUTTON"].includes(document.activeElement?.tagName)) return;
    if (event.code === "Space") { event.preventDefault(); playButton.click(); }
    if (event.code === "ArrowLeft" && frames.length) { setPlaying(false); void showFrame(index - 1); }
    if (event.code === "ArrowRight" && frames.length) { setPlaying(false); void showFrame(index + 1); }
  });
  reducedMotion.addEventListener?.("change", (event) => {
    if (event.matches) { setPlaying(false); setStatus("Static preview · reduced motion enabled"); }
    else if (frames.length) setStatus("Scene ready · " + frames.length + " frames");
  });
  loadScene();
})();