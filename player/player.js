(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const frame = $("frame"), playButton = $("play"), seek = $("seek"), speed = $("speed");
  const loop = $("loop"), time = $("time"), status = $("status"), empty = $("empty");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let frames = [], index = 0, fps = 24, playing = false, raf = 0, last = 0, accumulator = 0;
  const setStatus = (message, error = false) => { status.textContent = message; status.classList.toggle("error", error); };
  const setPlaying = (next) => {
    playing = Boolean(next) && !reducedMotion.matches && frames.length > 1;
    playButton.textContent = playing ? "Pause" : "Play";
    playButton.setAttribute("aria-label", playing ? "Pause animation" : "Play animation");
    if (playing) { last = 0; accumulator = 0; raf = requestAnimationFrame(tick); }
    else cancelAnimationFrame(raf);
  };
  const showFrame = (next) => {
    if (!frames.length) return;
    index = Math.max(0, Math.min(frames.length - 1, Math.round(next)));
    frame.src = frames[index];
    seek.value = String(index);
    time.value = index + " / " + (frames.length - 1);
    time.textContent = time.value;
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
        if (loop.checked) showFrame(0);
        else { showFrame(frames.length - 1); setPlaying(false); return; }
      } else showFrame(index + 1);
    }
    raf = requestAnimationFrame(tick);
  };
  const safeFrameUrl = (value) => {
    if (typeof value !== "string" || !value.trim()) throw new Error("Frame path must be a non-empty string.");
    const url = new URL(value, document.baseURI);
    if (url.origin !== location.origin) throw new Error("Only same-origin local frame assets are allowed.");
    return url.href;
  };
  async function loadScene() {
    try {
      const response = await fetch("./scene.json", { cache: "no-store" });
      if (!response.ok) throw new Error("scene.json not found (" + response.status + ").");
      const scene = await response.json();
      if (!Array.isArray(scene.frames) || scene.frames.length < 2) throw new Error("Scene must define at least two frame paths.");
      fps = Number(scene.fps || 24);
      if (!Number.isFinite(fps) || fps < 1 || fps > 60) throw new Error("fps must be between 1 and 60.");
      frames = scene.frames.map(safeFrameUrl);
      const checks = await Promise.all(frames.map(src => new Promise((resolve, reject) => {
        const image = new Image(); image.onload = () => resolve(true); image.onerror = () => reject(new Error("Unable to load frame: " + src)); image.src = src;
      })));
      if (checks.length !== frames.length) throw new Error("Frame preload incomplete.");
      seek.max = String(frames.length - 1); seek.disabled = false; playButton.disabled = false;
      empty.hidden = true; showFrame(0);
      setStatus((scene.title || "Scene ready") + " · " + frames.length + " frames");
      if (reducedMotion.matches) setStatus("Static preview · reduced motion enabled");
    } catch (error) {
      frames = []; frame.removeAttribute("src"); empty.hidden = false;
      setStatus(error.message, true);
    }
  }
  playButton.addEventListener("click", () => {
    if (reducedMotion.matches) { setStatus("Playback disabled by reduced-motion preference."); return; }
    if (!playing && index === frames.length - 1 && loop.checked) showFrame(0);
    setPlaying(!playing);
  });
  seek.addEventListener("input", () => { setPlaying(false); showFrame(Number(seek.value)); });
  speed.addEventListener("change", () => { accumulator = 0; });
  loop.addEventListener("change", () => {});
  document.addEventListener("keydown", (event) => {
    if (["INPUT","SELECT","TEXTAREA","BUTTON"].includes(document.activeElement?.tagName)) return;
    if (event.code === "Space") { event.preventDefault(); playButton.click(); }
    if (event.code === "ArrowLeft" && frames.length) { setPlaying(false); showFrame(index - 1); }
    if (event.code === "ArrowRight" && frames.length) { setPlaying(false); showFrame(index + 1); }
  });
  reducedMotion.addEventListener?.("change", (event) => {
    if (event.matches) { setPlaying(false); setStatus("Static preview · reduced motion enabled"); }
    else if (frames.length) setStatus("Scene ready · " + frames.length + " frames");
  });
  loadScene();
})();