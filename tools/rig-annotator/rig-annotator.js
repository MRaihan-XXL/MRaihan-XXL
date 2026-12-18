(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const canvas = $("stage"), context = canvas.getContext("2d");
  const sourceInput = $("source-file"), emptyState = $("empty-state");
  const meta = $("image-meta"), modeStatus = $("mode-status");
  const partList = $("part-list"), partCount = $("part-count");
  let sourceImage = null, sourceName = "", parts = [], selectedId = null;
  let mode = "idle", draft = [], pivotMode = false;
  const palette = ["#65ddff", "#c58cff", "#8ce7a6", "#ffc875", "#ff8a9b", "#9db8ff"];
  const MAX_FILE_BYTES = 32 * 1024 * 1024;
  const MAX_CANVAS_EDGE = 4096;
  const MAX_CANVAS_PIXELS = 16_000_000;
  const MAX_POLYGON_POINTS = 1000;
  const colorFor = (index) => palette[index % palette.length];
  const selectedPart = () => parts.find((part) => part.id === selectedId) || null;
  const slug = (value) => value.trim().toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 48);

  function setStatus(message) { modeStatus.textContent = message; }
  function updateButtons() {
    const loaded = Boolean(sourceImage);
    const current = Boolean(selectedPart());
    $("new-part").disabled = !loaded;
    $("undo-point").disabled = !loaded || draft.length === 0;
    $("finish-polygon").disabled = !loaded || draft.length < 3;
    $("pivot-mode").disabled = !current || !selectedPart().polygon.length;
    $("popout-mode").disabled = !current || !selectedPart().polygon.length;
    $("export-json").disabled = !loaded || parts.length === 0;
    $("export-layer").disabled = !current || !selectedPart().polygon.length;
    $("export-mask").disabled = !current || !selectedPart().popout_polygon.length;
    partCount.textContent = String(parts.length);
  }

  function drawPolygon(points, color, fillAlpha, dashed = false) {
    if (!points || points.length < 2) return;
    context.save();
    context.beginPath();
    context.moveTo(points[0].x, points[0].y);
    for (let i = 1; i < points.length; i++) context.lineTo(points[i].x, points[i].y);
    if (!dashed && points.length >= 3) context.closePath();
    context.setLineDash(dashed ? [9, 6] : []);
    context.lineWidth = Math.max(2, canvas.width / 600);
    context.strokeStyle = color;
    context.fillStyle = color;
    if (!dashed && points.length >= 3) { context.globalAlpha = fillAlpha; context.fill(); context.globalAlpha = 1; }
    context.stroke();
    for (const point of points) {
      context.beginPath();
      context.arc(point.x, point.y, Math.max(3, canvas.width / 180), 0, Math.PI * 2);
      context.fillStyle = color;
      context.fill();
    }
    context.restore();
  }

  function drawPivot(point, color) {
    if (!point) return;
    const radius = Math.max(7, canvas.width / 100);
    context.save();
    context.strokeStyle = color;
    context.lineWidth = Math.max(2, canvas.width / 500);
    context.beginPath(); context.arc(point.x, point.y, radius, 0, Math.PI * 2); context.stroke();
    context.beginPath(); context.moveTo(point.x - radius * 1.5, point.y); context.lineTo(point.x + radius * 1.5, point.y); context.stroke();
    context.beginPath(); context.moveTo(point.x, point.y - radius * 1.5); context.lineTo(point.x, point.y + radius * 1.5); context.stroke();
    context.restore();
  }

  function render() {
    if (!sourceImage) return;
    context.clearRect(0, 0, canvas.width, canvas.height);
    context.drawImage(sourceImage, 0, 0, canvas.width, canvas.height);
    parts.forEach((part, index) => {
      const color = colorFor(index);
      if (part.polygon.length) drawPolygon(part.polygon, color, part.id === selectedId ? 0.13 : 0.045);
      if (part.popout_polygon.length) drawPolygon(part.popout_polygon, "#c58cff", 0.18, true);
      drawPivot(part.pivot, color);
      if (part.id === selectedId) {
        const active = mode === "popout" ? part.popout_polygon : part.polygon;
        if (active.length) drawPolygon(active, mode === "popout" ? "#c58cff" : "#ffffff", 0.08, true);
      }
    });
    if (draft.length) drawPolygon(draft, mode === "popout" ? "#c58cff" : "#ffffff", 0.14, true);
  }

  function renderPartList() {
    partList.replaceChildren();
    if (!parts.length) {
      const empty = document.createElement("p");
      empty.className = "empty-list";
      empty.textContent = "No anatomy layers yet.";
      partList.append(empty);
    }
    parts.forEach((part, index) => {
      const row = document.createElement("div");
      row.className = "part-item" + (part.id === selectedId ? " selected" : "");
      const swatch = document.createElement("span");
      swatch.className = "swatch";
      swatch.style.background = colorFor(index);
      const main = document.createElement("div");
      main.className = "part-main";
      main.title = "Select this layer";
      const name = document.createElement("strong");
      name.textContent = part.id;
      const detail = document.createElement("span");
      detail.textContent = "z " + part.z_index + " · " + part.polygon.length + " points · pivot " + (part.pivot ? "set" : "missing") + " · pop-out " + (part.popout_polygon.length ? "set" : "none");
      main.append(name, detail);
      main.addEventListener("click", () => selectPart(part.id));
      const remove = document.createElement("button");
      remove.type = "button"; remove.textContent = "×"; remove.setAttribute("aria-label", "Remove " + part.id);
      remove.addEventListener("click", () => {
        parts = parts.filter((item) => item.id !== part.id);
        if (selectedId === part.id) selectedId = parts[0]?.id || null;
        draft = []; mode = "idle"; pivotMode = false; renderPartList(); render(); updateButtons();
      });
      row.append(swatch, main, remove);
      partList.append(row);
    });
    updateButtons();
  }

  function selectPart(id) {
    selectedId = id; draft = []; mode = "idle"; pivotMode = false;
    renderPartList(); render();
  }

  sourceInput.addEventListener("change", () => {
    const file = sourceInput.files && sourceInput.files[0];
    if (!file) return;
    if (!/^image\/(png|webp|jpeg)$/.test(file.type)) {
      setStatus("Unsupported file type. Choose PNG, WebP or JPEG.");
      sourceInput.value = "";
      return;
    }
    if (file.size > MAX_FILE_BYTES) {
      setStatus("Image exceeds the 32 MB file-size limit. Use a smaller lossless master.");
      sourceInput.value = "";
      return;
    }
    const objectUrl = URL.createObjectURL(file);
    const image = new Image();
    image.onload = () => {
      const width = image.naturalWidth, height = image.naturalHeight;
      if (!width || !height || width > MAX_CANVAS_EDGE || height > MAX_CANVAS_EDGE ||
          width * height > MAX_CANVAS_PIXELS) {
        URL.revokeObjectURL(objectUrl);
        sourceInput.value = "";
        setStatus("Image dimensions exceed the 4096 px edge / 16 MP canvas limit.");
        return;
      }
      sourceImage = image; sourceName = file.name;
      canvas.width = width; canvas.height = height;
      canvas.hidden = false; emptyState.hidden = true;
      meta.textContent = width + " × " + height + " · " + file.name;
      parts = []; selectedId = null; draft = []; mode = "idle"; pivotMode = false;
      renderPartList(); render(); updateButtons();
      const shortEdge = Math.min(width, height), longEdge = Math.max(width, height);
      if (shortEdge < 900 || longEdge < 1400) {
        setStatus("Image loaded locally, but below the production source gate (short edge 900 px / long edge 1400 px). Use for a layout study only; do not upscale and treat it as final.");
      } else {
        setStatus("Image loaded locally. Create an anatomy layer to start tracing.");
      }
      URL.revokeObjectURL(objectUrl);
    };
    image.onerror = () => {
      URL.revokeObjectURL(objectUrl);
      sourceInput.value = "";
      setStatus("Unable to decode this image.");
    };
    image.src = objectUrl;
  });

  $("new-part").addEventListener("click", () => {
    if (!sourceImage) return;
    const id = slug($("part-id").value);
    if (!id || parts.some((part) => part.id === id)) {
      setStatus("Layer ID must be unique and use lowercase letters, numbers or underscores.");
      return;
    }
    const zIndex = Number($("z-index").value);
    if (!Number.isInteger(zIndex) || zIndex < -1000 || zIndex > 1000) {
      setStatus("Z-index must be a whole number from -1000 to 1000.");
      return;
    }
    const part = {
      id,
      label: $("part-label").value,
      z_index: zIndex,
      polygon: [],
      pivot: null,
      popout_polygon: [],
    };
    parts.push(part); selectedId = id; draft = []; mode = "part"; pivotMode = false;
    renderPartList(); render(); setStatus("Trace the visible contour for " + id + ". Finish using the Finish polygon button.");
  });

  $("pivot-mode").addEventListener("click", () => {
    if (!selectedPart()) return;
    draft = []; mode = "pivot"; pivotMode = true;
    setStatus("Pivot mode: click the visible joint center for " + selectedId + ".");
  });

  $("popout-mode").addEventListener("click", () => {
    if (!selectedPart()) return;
    draft = []; mode = "popout"; pivotMode = false;
    setStatus("Pop-out mask mode: trace only the anatomy area that must pass above the foreground frame.");
  });

  $("finish-polygon").addEventListener("click", finishPolygon);
  $("undo-point").addEventListener("click", () => { draft.pop(); render(); updateButtons(); });

  function canvasPoint(event) {
    const rect = canvas.getBoundingClientRect();
    return {
      x: Math.max(0, Math.min(canvas.width, (event.clientX - rect.left) * canvas.width / rect.width)),
      y: Math.max(0, Math.min(canvas.height, (event.clientY - rect.top) * canvas.height / rect.height)),
    };
  }

  canvas.addEventListener("click", (event) => {
    if (!sourceImage || !selectedPart()) return;
    const point = canvasPoint(event);
    if (mode === "pivot") {
      if (!pointInsidePolygon(point, selectedPart().polygon)) {
        setStatus("Pivot must be placed inside the selected anatomy contour.");
        return;
      }
      selectedPart().pivot = point;
      pivotMode = false; mode = "idle";
      setStatus("Pivot recorded. Review the crosshair before exporting.");
      renderPartList(); render(); return;
    }
    if (mode !== "part" && mode !== "popout") {
      setStatus("Select Create anatomy layer or Draw pop-out mask first.");
      return;
    }
    if (draft.length >= MAX_POLYGON_POINTS) {
      setStatus("A polygon is limited to 1000 points. Finish it or simplify the contour.");
      return;
    }
    draft.push(point);
    render(); updateButtons();
  });

  function polygonArea(points) {
    let area = 0;
    for (let i = 0; i < points.length; i++) {
      const a = points[i], b = points[(i + 1) % points.length];
      area += a.x * b.y - b.x * a.y;
    }
    return Math.abs(area) / 2;
  }

  function pointOnSegment(point, a, b) {
    const cross = (point.y - a.y) * (b.x - a.x) - (point.x - a.x) * (b.y - a.y);
    if (Math.abs(cross) > 0.01) return false;
    const dot = (point.x - a.x) * (b.x - a.x) + (point.y - a.y) * (b.y - a.y);
    if (dot < -0.01) return false;
    const lengthSquared = (b.x - a.x) ** 2 + (b.y - a.y) ** 2;
    return dot <= lengthSquared + 0.01;
  }

  function pointInsidePolygon(point, polygon) {
    let inside = false;
    for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
      const a = polygon[i], b = polygon[j];
      if (pointOnSegment(point, a, b)) return true;
      const crosses = ((a.y > point.y) !== (b.y > point.y)) &&
        (point.x < (b.x - a.x) * (point.y - a.y) / ((b.y - a.y) || Number.EPSILON) + a.x);
      if (crosses) inside = !inside;
    }
    return inside;
  }

  function polygonInsidePolygon(inner, outer) {
    if (!inner.every((point) => pointInsidePolygon(point, outer))) return false;
    for (let i = 0; i < inner.length; i++) {
      const a = inner[i], b = inner[(i + 1) % inner.length];
      const midpoint = {x: (a.x + b.x) / 2, y: (a.y + b.y) / 2};
      if (!pointInsidePolygon(midpoint, outer)) return false;
    }
    return true;
  }

  function finishPolygon() {
    const part = selectedPart();
    if (draft.length < 3 || !part) return;
    const unique = new Set(draft.map((point) => point.x.toFixed(2) + "," + point.y.toFixed(2)));
    if (unique.size < 3 || polygonArea(draft) < 4) {
      setStatus("Polygon is degenerate. Add at least three distinct points enclosing a visible area.");
      return;
    }
    if (mode === "popout") {
      if (!part.polygon.length) {
        setStatus("Create and finish the anatomy contour before drawing its pop-out mask.");
        return;
      }
      if (!polygonInsidePolygon(draft, part.polygon)) {
        setStatus("Pop-out mask must remain inside the selected anatomy contour.");
        return;
      }
      part.popout_polygon = draft.map((point) => ({...point}));
      setStatus("Pop-out mask saved for " + selectedId + ".");
    } else if (mode === "part") {
      part.polygon = draft.map((point) => ({...point}));
      part.popout_polygon = [];
      part.pivot = null;
      setStatus("Anatomy contour saved for " + selectedId + ". Set the pivot, then draw its optional pop-out mask.");
    }
    draft = []; mode = "idle"; pivotMode = false;
    renderPartList(); render();
  }

  function polygonPath(ctx, points) {
    ctx.beginPath();
    ctx.moveTo(points[0].x, points[0].y);
    for (let i = 1; i < points.length; i++) ctx.lineTo(points[i].x, points[i].y);
    ctx.closePath();
  }

  function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url; anchor.download = filename;
    document.body.append(anchor); anchor.click(); anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function exportPng(points, filename, whiteMask = false) {
    if (!sourceImage || points.length < 3) return;
    const output = document.createElement("canvas");
    output.width = canvas.width; output.height = canvas.height;
    const ctx = output.getContext("2d");
    if (whiteMask) {
      ctx.fillStyle = "white";
      polygonPath(ctx, points);
      ctx.fill();
    } else {
      ctx.save(); polygonPath(ctx, points); ctx.clip();
      ctx.drawImage(sourceImage, 0, 0, canvas.width, canvas.height);
      ctx.restore();
    }
    output.toBlob((blob) => {
      if (blob) downloadBlob(blob, filename);
      else setStatus("PNG export failed.");
    }, "image/png");
  }

  $("export-layer").addEventListener("click", () => {
    const part = selectedPart();
    if (part) exportPng(part.polygon, part.id + ".png");
  });
  $("export-mask").addEventListener("click", () => {
    const part = selectedPart();
    if (part) exportPng(part.popout_polygon, part.id + "-popout-mask.png", true);
  });

  $("export-json").addEventListener("click", () => {
    const sceneBase = slug(sourceName.replace(/\.[^.]+$/, "")) || "source-character";
    const sceneId = ("character-" + sceneBase).slice(0, 64);
    const assetRoot = "assets/prototypes/" + sceneId;
    const maxBodyZ = Math.max(0, ...parts.map((part) => part.z_index));
    const recommendedFrameZ = maxBodyZ + 50;
    const recommendedPopoutZ = maxBodyZ + 100;
    const compositorLayers = parts.filter((part) => part.polygon.length >= 3).map((part) => {
      const layer = {
        id: part.id,
        kind: "anatomy",
        part: part.label,
        asset: assetRoot + "/layers/" + part.id + ".png",
        z: part.z_index,
        opacity: 1,
      };
      if (part.pivot) layer.pivot = [part.pivot.x, part.pivot.y];
      return layer;
    });
    const compositorPopouts = parts.filter((part) => part.popout_polygon.length >= 3).map((part) => ({
      id: part.id + "_popout",
      part_id: part.id,
      mask: assetRoot + "/masks/" + part.id + "-popout-mask.png",
      z: recommendedPopoutZ,
    }));
    const missingPivots = parts.filter((part) => part.polygon.length >= 3 && !part.pivot).map((part) => part.id);
    const missingContours = parts.filter((part) => part.polygon.length < 3).map((part) => part.id);
    const payload = {
      schema_version: 1,
      status: "annotation-export-not-yet-rig-approved",
      source_file_name: sourceName,
      canvas: {width: canvas.width, height: canvas.height},
      coordinate_system: "source-master-pixels; origin top-left; registered full-canvas layers",
      parts: parts.map((part) => ({
        id: part.id,
        label: part.label,
        asset: assetRoot + "/layers/" + part.id + ".png",
        z_index: part.z_index,
        polygon: part.polygon,
        pivot: part.pivot,
        popout_mask_asset: part.popout_polygon.length ? assetRoot + "/masks/" + part.id + "-popout-mask.png" : null,
        popout_polygon: part.popout_polygon,
        hidden_pixel_reconstruction_required: true,
      })),
      compositor_mapping: {
        scene_id: sceneId,
        canvas: {width: canvas.width, height: canvas.height},
        layers: compositorLayers,
        popout_passes: compositorPopouts,
        recommended_frame_front_z: recommendedFrameZ,
        recommended_popout_z: recommendedPopoutZ,
        missing_pivots: missingPivots,
        missing_anatomy_contours: missingContours,
        missing_required_visual_layers: ["background", "frame_front", "aura_back"],
        ready_to_render: false,
        integration_note: "Copy these layer and popout entries into a scene manifest only after exporting PNGs into the indicated paths, repairing hidden joint pixels, setting all pivots, and adding real background/frame/aura layers. Keep frame_front z below popout z and above the body layers.",
      },
      review: {
        mask_reviewed: false,
        pivots_reviewed: missingPivots.length === 0,
        rest_pose_reconstruction_passed: false,
        animation_approved: false,
      },
      warning: "This annotation export is not a production rig or a ready-to-render scene. Rebuild hidden joint pixels and verify rest-pose reconstruction before animation.",
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], {type: "application/json"});
    downloadBlob(blob, sceneId + "-rig-annotations.json");
    setStatus("Annotation JSON exported with compositor mapping. Export every anatomy PNG and pop-out mask PNG separately, then complete the missing integration steps.");
  });

  updateButtons();
})();
