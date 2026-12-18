(() => {
  "use strict";

  const SNAPSHOT_URL = "https://raw.githubusercontent.com/MRaihan-XXL/MRaihan-XXL/main/generated/snapshot.json";
  const $ = (id) => document.getElementById(id);
  const elements = {
    liveState: $("live-state"), statusText: $("status-text"), play: $("play-toggle"),
    playIcon: $("play-icon"), playLabel: $("play-label"), timeline: $("timeline"),
    timelineState: $("timeline-state"), snapshotTime: $("snapshot-time"),
    speed: $("speed"), loop: $("loop"), motionNote: $("motion-note"),
    contributionBars: $("contribution-bars"), languageList: $("language-list"),
    heatmap: $("heatmap"), repoList: $("repo-list")
  };

  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let snapshot = null;
  let progress = 1;
  let playing = false;
  let lastFrame = 0;
  let raf = 0;
  let daily = [];
  let languages = [];
  let days = [];
  let repos = [];

  const number = (value) => Number.isFinite(Number(value)) ? Number(value) : 0;
  const clamp = (value, min = 0, max = 1) => Math.min(max, Math.max(min, value));
  const fmt = (value) => Math.round(number(value)).toLocaleString("en-US");
  const pct = (value) => (number(value) * 100).toFixed(1) + "%";

  function setStatus(state, message) {
    elements.liveState.dataset.state = state;
    elements.statusText.textContent = message;
  }

  function create(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function prepareData(data) {
    if (!data || typeof data !== "object" || !data.light || !data.heavy) {
      throw new Error("Snapshot schema is incomplete.");
    }
    const light = data.light;
    daily = Array.isArray(light.daily_90d) ? light.daily_90d.slice(-60) : [];
    days = Array.isArray(light.days) ? light.days.slice(-90) : daily.slice(-90);
    languages = Array.isArray(data.heavy.languages) ? data.heavy.languages.slice(0, 8) : [];
    repos = Array.isArray(light.repos) ? [...light.repos]
      .sort((a, b) => Date.parse(b.pushed_at || 0) - Date.parse(a.pushed_at || 0))
      .slice(0, 6) : [];
    if (!daily.length && !days.length && !languages.length && !repos.length) {
      throw new Error("Snapshot contains no displayable public activity.");
    }
  }

  function buildCharts() {
    elements.contributionBars.replaceChildren();
    const maxDaily = Math.max(1, ...daily.map((item) => number(item.count)));
    daily.forEach((item) => {
      const bar = create("div", "contribution-bar");
      bar.title = (item.date || "Day") + ": " + fmt(item.count) + " contributions";
      bar.dataset.height = String(Math.max(2, (number(item.count) / maxDaily) * 100));
      elements.contributionBars.append(bar);
    });

    elements.languageList.replaceChildren();
    const maxShare = Math.max(0.0001, ...languages.map((item) => number(item.share)));
    languages.forEach((item) => {
      const row = create("div", "language-row");
      row.append(create("span", "language-name", item.name || "Unknown"));
      const track = create("div", "track");
      const fill = create("div", "fill");
      fill.dataset.width = String((number(item.share) / maxShare) * 100);
      track.append(fill);
      row.append(track);
      const share = create("span", "language-share", pct(item.share));
      row.append(share);
      elements.languageList.append(row);
    });

    elements.heatmap.replaceChildren();
    const maxDay = Math.max(1, ...days.map((item) => number(item.count)));
    days.forEach((item) => {
      const cell = create("div", "heat-cell");
      const value = number(item.count);
      const level = value <= 0 ? 0 : value / maxDay < 0.25 ? 1 : value / maxDay < 0.5 ? 2 : value / maxDay < 0.75 ? 3 : 4;
      cell.dataset.level = String(level);
      cell.dataset.date = item.date || "";
      cell.dataset.index = String(days.indexOf(item));
      cell.title = (item.date || "Day") + ": " + fmt(value) + " contributions";
      elements.heatmap.append(cell);
    });

    elements.repoList.replaceChildren();
    const maxStars = Math.max(1, ...repos.map((item) => number(item.stars)));
    repos.forEach((item) => {
      const row = create("div", "repo-row");
      const info = create("div");
      info.append(create("div", "repo-name", item.name || item.full_name || "Repository"));
      info.append(create("div", "repo-language", item.language || "Language not set"));
      row.append(info);
      const track = create("div", "repo-track");
      const fill = create("span");
      fill.dataset.width = String((number(item.stars) / maxStars) * 100);
      track.append(fill);
      row.append(track);
      row.append(create("span", "repo-stars", "★ " + fmt(item.stars)));
      elements.repoList.append(row);
    });
  }

  function renderFrame(value) {
    progress = clamp(value);
    if (!snapshot) return;
    const light = snapshot.light;
    $("metric-30d").textContent = fmt(number(light.contributions_30d) * progress);
    $("metric-365d").textContent = fmt(number(light.contributions_365d) * progress);
    $("metric-active").textContent = fmt(number(light.active_days_365) * progress);
    $("metric-streak").textContent = fmt(number(light.current_streak) * progress);
    $("contribution-total").textContent = fmt(number(light.contributions_90d) * progress);
    $("language-count").textContent = languages.length + " languages";
    $("active-days").textContent = fmt(number(light.active_days_365) * progress) + " days";
    $("repo-count").textContent = repos.length + " shown";

    const bars = [...elements.contributionBars.children];
    const visibleBars = Math.floor(progress * bars.length);
    bars.forEach((bar, index) => {
      const baseHeight = number(bar.dataset.height);
      const partial = index < visibleBars ? 1 : index === visibleBars ? (progress * bars.length) % 1 : 0;
      bar.style.height = Math.max(1, baseHeight * partial) + "%";
      bar.style.opacity = partial > 0 ? "1" : ".12";
    });

    const languageRows = [...elements.languageList.children];
    const visibleLanguages = Math.floor(progress * languageRows.length);
    languageRows.forEach((row, index) => {
      const partial = index < visibleLanguages ? 1 : index === visibleLanguages ? (progress * languageRows.length) % 1 : 0;
      row.style.opacity = String(.2 + .8 * partial);
      row.querySelector(".fill").style.width = number(row.querySelector(".fill").dataset.width) * partial + "%";
      const source = languages[index];
      row.querySelector(".language-share").textContent = pct(number(source.share) * partial);
    });

    const cells = [...elements.heatmap.children];
    const visibleCells = Math.floor(progress * cells.length);
    cells.forEach((cell, index) => {
      const partial = index < visibleCells ? 1 : index === visibleCells ? (progress * cells.length) % 1 : 0;
      cell.style.opacity = String(.12 + .88 * partial);
    });

    const repoRows = [...elements.repoList.children];
    const visibleRepos = Math.floor(progress * repoRows.length);
    repoRows.forEach((row, index) => {
      const partial = index < visibleRepos ? 1 : index === visibleRepos ? (progress * repoRows.length) % 1 : 0;
      row.style.opacity = String(.15 + .85 * partial);
      row.querySelector(".repo-track span").style.width = number(row.querySelector(".repo-track span").dataset.width) * partial + "%";
    });

    elements.timeline.value = String(Math.round(progress * 1000));
    elements.timelineState.textContent = progress >= .999 ? "Complete" : Math.round(progress * 100) + "% revealed";
  }

  function stop() {
    playing = false;
    cancelAnimationFrame(raf);
    elements.playIcon.textContent = "▶";
    elements.playLabel.textContent = "Play";
  }

  function tick(timestamp) {
    if (!playing) return;
    if (!lastFrame) lastFrame = timestamp;
    const elapsed = timestamp - lastFrame;
    lastFrame = timestamp;
    const speed = number(elements.speed.value) || 1;
    const duration = 5200 / speed;
    const next = progress + elapsed / duration;
    if (next >= 1) {
      renderFrame(1);
      if (elements.loop.checked) {
        progress = 0;
        renderFrame(0);
        lastFrame = timestamp;
        raf = requestAnimationFrame(tick);
      } else {
        stop();
      }
      return;
    }
    renderFrame(next);
    raf = requestAnimationFrame(tick);
  }

  function play() {
    if (prefersReducedMotion || !snapshot) return;
    if (progress >= .999) renderFrame(0);
    playing = true;
    lastFrame = 0;
    elements.playIcon.textContent = "Ⅱ";
    elements.playLabel.textContent = "Pause";
    raf = requestAnimationFrame(tick);
  }

  function toggle() {
    if (playing) stop();
    else play();
  }

  function enableControls() {
    [elements.play, elements.timeline, elements.speed, elements.loop].forEach((control) => { control.disabled = false; });
    if (prefersReducedMotion) {
      elements.play.disabled = true;
      elements.motionNote.textContent = "Reduced-motion preference is active. The complete data view is shown without autoplay.";
    }
  }

  async function init() {
    try {
      const response = await fetch(SNAPSHOT_URL, { cache: "no-store" });
      if (!response.ok) throw new Error("Snapshot request failed (" + response.status + ").");
      snapshot = await response.json();
      prepareData(snapshot);
      buildCharts();
      $("snapshot-time").textContent = "Updated " + new Date(snapshot.generated_at || snapshot.last_success_at || Date.now()).toLocaleString();
      $("timeline-state").textContent = "Ready";
      enableControls();
      renderFrame(prefersReducedMotion ? 1 : 0);
      setStatus("ready", "Snapshot connected");
      if (prefersReducedMotion) renderFrame(1);
    } catch (error) {
      setStatus("error", "Snapshot unavailable");
      elements.motionNote.textContent = error.message + " No placeholder metrics are displayed.";
      elements.play.disabled = true;
    }
  }

  elements.play.addEventListener("click", toggle);
  elements.timeline.addEventListener("input", () => {
    stop();
    renderFrame(number(elements.timeline.value) / 1000);
  });
  elements.speed.addEventListener("change", () => {
    if (playing) { stop(); play(); }
  });
  document.addEventListener("keydown", (event) => {
    if (event.code === "Space" && !["INPUT", "SELECT", "BUTTON"].includes(document.activeElement.tagName)) {
      event.preventDefault();
      toggle();
    } else if (event.code === "ArrowLeft" && snapshot) {
      stop(); renderFrame(progress - .05);
    } else if (event.code === "ArrowRight" && snapshot) {
      stop(); renderFrame(progress + .05);
    }
  });

  init();
})();
