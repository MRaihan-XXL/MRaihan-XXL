(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const canvas = $("stage"), context = canvas.getContext("2d");
  const sourceInput = $("source-file"), templateInput = $("template-file"), emptyState = $("empty-state");
  const meta = $("image-meta"), modeStatus = $("mode-status");
  const partList = $("part-list"), partCount = $("part-count");
  let sourceImage = null, sourceName = "", sourceSha256 = null, parts = [], selectedId = null;
  let mode = "idle", draft = [], pivotMode = false;
  let sourceGeneration = 0;
  const palette = ["#65ddff", "#c58cff", "#8ce7a6", "#ffc875", "#ff8a9b", "#9db8ff"];
  const MAX_FILE_BYTES = 32 * 1024 * 1024;
  const MAX_CANVAS_EDGE = 4096;
  const MAX_CANVAS_PIXELS = 16_000_000;
  const MAX_POLYGON_POINTS = 1000;
  const colorFor = (index) => palette[index % palette.length];
  const selectedPart = () => parts.find((part) => part.id === selectedId) || null;
  const slug = (value) => value.trim().toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 48);

  function setStatus(message) { modeStatus.textContent = message; }
  async function sha256File(file) {
    if (!window.crypto || !window.crypto.subtle || typeof file.arrayBuffer !== "function") {
      return null;
    }
    const digest = await window.crypto.subtle.digest("SHA-256", await file.arrayBuffer());
    return Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, "0")).join("");
  }
  function updateButtons() {
    const loaded = Boolean(sourceImage);
    const current = Boolean(selectedPart());
    $("new-part").disabled = !loaded;
    const shortEdge = Math.min(canvas.width || 0, canvas.height || 0);
    const longEdge = Math.max(canvas.width || 0, canvas.height || 0);
    templateInput.disabled = !loaded || !sourceSha256 || shortEdge < 900 || longEdge < 1400;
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
    const part = selectedPart();
    if (part) {
      $("part-id").value = part.id;
      $("part-label").value = part.label;
      $("z-index").value = String(part.z_index);
    }
    renderPartList(); render();
  }

  sourceInput.addEventListener("change", () => {
    const file = sourceInput.files && sourceInput.files[0];
    if (!file) return;
    const generation = ++sourceGeneration;
    sourceSha256 = null;
    updateButtons();
    if (!["image/png", "image/webp", "image/jpeg"].includes(file.type)) {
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
    image.onload = async () => {
      if (generation !== sourceGeneration) {
        URL.revokeObjectURL(objectUrl);
        return;
      }
      const width = image.naturalWidth, height = image.naturalHeight;
      if (!width || !height || width > MAX_CANVAS_EDGE || height > MAX_CANVAS_EDGE ||
          width * height > MAX_CANVAS_PIXELS) {
        URL.revokeObjectURL(objectUrl);
        sourceInput.value = "";
        setStatus("Image dimensions exceed the 4096 px edge / 16 MP canvas limit.");
        return;
      }
      sourceImage = image; sourceName = file.name; sourceSha256 = null;
      canvas.width = width; canvas.height = height;
      canvas.hidden = false; emptyState.hidden = true;
      meta.textContent = width + " × " + height + " · " + file.name;
      parts = []; selectedId = null; draft = []; mode = "idle"; pivotMode = false;
      renderPartList(); render(); updateButtons();
      const shortEdge = Math.min(width, height), longEdge = Math.max(width, height);
      if (shortEdge < 900 || longEdge < 1400) {
        setStatus("Image loaded locally, but below the production source gate (short edge 900 px / long edge 1400 px). Use for a layout study only; do not upscale and treat it as final.");
      } else {
        setStatus("Image loaded locally. Verifying source SHA-256 before template import…");
      }
      try {
        const digest = await sha256File(file);
        if (generation !== sourceGeneration) {
          URL.revokeObjectURL(objectUrl);
          return;
        }
        sourceSha256 = digest;
      } catch {
        if (generation === sourceGeneration) sourceSha256 = null;
      }
      if (generation === sourceGeneration) {
        updateButtons();
        if (shortEdge >= 900 && longEdge >= 1400) {
          setStatus(sourceSha256
            ? "Image loaded locally · SHA-256 verified in this tab. Import the matching Broly anatomy template or create layers manually."
            : "Image loaded locally, but this browser cannot verify SHA-256. Importing a production anatomy template is disabled.");
        }
      }
      URL.revokeObjectURL(objectUrl);
    };
    image.onerror = () => {
      URL.revokeObjectURL(objectUrl);
      if (generation === sourceGeneration) {
        sourceInput.value = "";
        sourceImage = null; sourceName = ""; sourceSha256 = null;
        parts = []; selectedId = null; draft = []; mode = "idle"; pivotMode = false;
        renderPartList(); render(); updateButtons();
        setStatus("Unable to decode this image.");
      }
    };
    image.src = objectUrl;
  });

  templateInput.addEventListener("change", async () => {
    const file = templateInput.files && templateInput.files[0];
    if (!file) return;
    try {
      if (!sourceImage) throw new Error("Load the exact source master before importing its anatomy template.");
      if (file.size <= 0 || file.size > 512 * 1024) {
        throw new Error("Template must be a non-empty JSON file no larger than 512 KB.");
      }
      if (!sourceSha256) {
        throw new Error("This browser cannot verify SHA-256. Use a browser with Web Crypto to import a production template.");
      }
      const template = JSON.parse(await file.text());
      if (!template || typeof template !== "object" || Array.isArray(template) ||
          template.schema_version !== 1 || template.template_type !== "broly-anatomy-annotations") {
        throw new Error("Unsupported template. Import the Broly anatomy annotation template generated by the approved-source workflow.");
      }
      if (!template.character || template.character.character_id !== 730 || template.character.dbl_id !== "DBL95-02L") {
        throw new Error("Template character identity does not match Broly: Fury / DBL95-02L.");
      }
      if (template.status !== "annotation-required" || template.source_gate_status !== "PASS" ||
          template.production_approved !== true || template.human_rights_review_recorded !== true) {
        throw new Error("Template does not record a passed production-source gate and human rights review.");
      }
      const allowedSources = new Set([
        "assets/prototypes/broly/source/master.png",
        "assets/prototypes/broly/source/master.webp",
      ]);
      if (!allowedSources.has(template.source)) {
        throw new Error("Template source is not an approved Broly production-master path.");
      }
      if (typeof template.source_sha256 !== "string" || !/^[a-f0-9]{64}$/.test(template.source_sha256) ||
          template.source_sha256 !== sourceSha256) {
        throw new Error("Source SHA-256 mismatch. Load the exact master image used to create this template.");
      }
      if (!Array.isArray(template.canvas) || template.canvas.length !== 2 ||
          template.canvas[0] !== canvas.width || template.canvas[1] !== canvas.height) {
        throw new Error("Template canvas dimensions do not match the currently loaded master.");
      }
      const shortEdge = Math.min(canvas.width, canvas.height);
      const longEdge = Math.max(canvas.width, canvas.height);
      if (shortEdge < 900 || longEdge < 1400) {
        throw new Error("Loaded source is below the production resolution gate (short edge 900 px / long edge 1400 px).");
      }
      if (!Array.isArray(template.parts) || template.parts.length !== 9) {
        throw new Error("Broly template must contain exactly nine anatomy regions.");
      }
      const expectedParts = new Set([
        "hair_foreground", "head_face", "forward_hand_fist", "near_forearm",
        "far_arm", "torso", "waist_fur", "lower_body", "legs",
      ]);
      const nextParts = [];
      const seen = new Set();
      for (const part of template.parts) {
        if (!part || typeof part !== "object" ||
            typeof part.name !== "string" || !/^[a-z][a-z0-9_]{1,47}$/.test(part.name) ||
            !expectedParts.has(part.name) || seen.has(part.name)) {
          throw new Error("Template contains a missing, duplicate or unsupported anatomy layer ID.");
        }
        if (typeof part.description !== "string" || !part.description.trim() || part.description.length > 200) {
          throw new Error("Every anatomy layer must include a description of at most 200 characters.");
        }
        if (!Number.isInteger(part.z_index) || part.z_index < -1000 || part.z_index > 1000) {
          throw new Error("Every anatomy layer must include a valid integer z-index.");
        }
        if (!Array.isArray(part.polygon) || (part.polygon.length > 0 && part.polygon.length < 3) ||
            part.polygon.length > MAX_POLYGON_POINTS) {
          throw new Error("An anatomy polygon must be empty or contain 3–1000 points.");
        }
        for (const point of part.polygon) {
          if (!point || !Number.isFinite(point.x) || !Number.isFinite(point.y) ||
              point.x < 0 || point.x > canvas.width || point.y < 0 || point.y > canvas.height) {
            throw new Error("Template polygon points must be finite and inside the registered canvas.");
          }
        }
        if (part.polygon.length >= 3) {
          const uniquePoints = new Set(part.polygon.map((point) => point.x.toFixed(2) + "," + point.y.toFixed(2)));
          if (uniquePoints.size < 3 || polygonArea(part.polygon) < 4) {
            throw new Error("Template contains a degenerate anatomy polygon.");
          }
        }
        const pivot = part.pivot || null;
        if (pivot && (!Number.isFinite(pivot.x) || !Number.isFinite(pivot.y) ||
            pivot.x < 0 || pivot.x > canvas.width || pivot.y < 0 || pivot.y > canvas.height ||
            (part.polygon.length >= 3 && !pointInsidePolygon(pivot, part.polygon)))) {
          throw new Error("Template pivot must be inside the registered canvas and its anatomy contour.");
        }
        nextParts.push({
          id: part.name,
          label: part.name,
          description: part.description,
          z_index: part.z_index,
          polygon: part.polygon.map((point) => ({x: point.x, y: point.y})),
          pivot: pivot ? {x: pivot.x, y: pivot.y} : null,
          popout_polygon: [],
        });
        seen.add(part.name);
      }
      if (seen.size !== expectedParts.size) throw new Error("Template is missing one or more required Broly anatomy regions.");
      parts = nextParts;
      selectedId = parts[0].id;
      draft = []; mode = "idle"; pivotMode = false;
      $("part-id").value = parts[0].id;
      $("part-label").value = parts[0].label;
      $("z-index").value = String(parts[0].z_index);
      renderPartList(); render(); updateButtons();
      setStatus("Imported nine Broly anatomy layers. Source SHA-256 and canvas match. Trace each contour, set pivots and add only the frame-crossing masks.");
    } catch (error) {
      setStatus("Template import blocked: " + error.message);
    } finally {
      templateInput.value = "";
    }
  });

  $("new-part").addEventListener("click", () => {
    if (!sourceImage) return;
    const id = slug($("part-id").value);
    if (!id) {
      setStatus("Layer ID must use lowercase letters, numbers or underscores.");
      return;
    }
    const existing = parts.find((part) => part.id === id);
    if (existing) {
      if (existing.id !== selectedId) {
        setStatus("Layer ID already exists. Select the existing layer to trace or edit it.");
        return;
      }
      draft = []; mode = "part"; pivotMode = false;
      setStatus("Trace the visible contour for " + id + ". Finishing the polygon replaces its current contour.");
      render(); updateButtons();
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
      source_sha256: sourceSha256,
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
