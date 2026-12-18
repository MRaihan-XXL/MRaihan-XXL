#!/usr/bin/env node
"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const {spawn} = require("node:child_process");

const ROOT = path.resolve(__dirname, "../..");
const PORT = 8765;
const PLAYWRIGHT_PATH = process.env.PLAYWRIGHT_MODULE_PATH;
const SOURCE_IMAGE = process.env.RIG_SOURCE_IMAGE;

if (!PLAYWRIGHT_PATH || !SOURCE_IMAGE || !fs.existsSync(SOURCE_IMAGE)) {
  throw new Error("PLAYWRIGHT_MODULE_PATH and a generated RIG_SOURCE_IMAGE are required.");
}
const {chromium} = require(PLAYWRIGHT_PATH);

function wait(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function clickCanvasPoint(page, x, y) {
  const box = await page.locator("#stage").boundingBox();
  assert.ok(box, "annotation canvas must be visible");
  await page.mouse.click(box.x + (x / 512) * box.width, box.y + (y / 512) * box.height);
}

async function saveDownload(page, buttonSelector, filename) {
  const downloadPromise = page.waitForEvent("download");
  await page.locator(buttonSelector).click();
  const download = await downloadPromise;
  const target = path.join(os.tmpdir(), filename);
  await download.saveAs(target);
  assert.ok(fs.statSync(target).size > 64, filename + " must not be empty");
  return target;
}

(async () => {
  const server = spawn("python", ["-m", "http.server", String(PORT), "--bind", "127.0.0.1"], {
    cwd: ROOT,
    stdio: "ignore",
  });
  let browser;
  try {
    await wait(500);
    browser = await chromium.launch({headless: true});
    const page = await browser.newPage({viewport: {width: 1440, height: 1100}, acceptDownloads: true});
    const errors = [];
    const externalRequests = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("request", (request) => {
      const requestUrl = new URL(request.url());
      const localOrigin = "http://127.0.0.1:" + PORT;
      if ((requestUrl.protocol === "http:" || requestUrl.protocol === "https:") &&
          requestUrl.origin !== localOrigin) {
        externalRequests.push(request.url());
      }
    });
    await page.goto("http://127.0.0.1:" + PORT + "/tools/rig-annotator/index.html", {waitUntil: "domcontentloaded"});
    await page.setInputFiles("#source-file", SOURCE_IMAGE);
    await page.waitForFunction(() => document.querySelector("#image-meta").textContent.includes("512 × 512"));
    assert.match(await page.locator("#mode-status").textContent(), /layout study only/i);

    // Invalid z-index must not create a layer.
    await page.locator("#z-index").fill("1001");
    await page.locator("#new-part").click();
    assert.match(await page.locator("#mode-status").textContent(), /z-index must be a whole number/i);
    assert.equal(await page.locator("#part-count").textContent(), "0");

    // Draw one complete anatomy contour.
    await page.locator("#z-index").fill("20");
    await page.locator("#part-id").fill("near_forearm");
    await page.locator("#part-label").selectOption("near_forearm");
    await page.locator("#new-part").click();
    for (const [x, y] of [[40, 40], [180, 40], [180, 180], [40, 180]]) {
      await clickCanvasPoint(page, x, y);
    }
    await page.locator("#finish-polygon").click();
    assert.match(await page.locator(".part-item").textContent(), /4 points/);

    // Pivot outside the contour must be rejected, then a valid pivot accepted.
    await page.locator("#pivot-mode").click();
    await clickCanvasPoint(page, 260, 260);
    assert.match(await page.locator("#mode-status").textContent(), /inside the selected anatomy contour/i);
    await clickCanvasPoint(page, 100, 100);
    assert.match(await page.locator(".part-item").textContent(), /pivot set/);

    // Pop-out polygon with an outside point is rejected.
    await page.locator("#popout-mode").click();
    for (const [x, y] of [[80, 80], [220, 80], [280, 120], [80, 220]]) {
      await clickCanvasPoint(page, x, y);
    }
    await page.locator("#finish-polygon").click();
    assert.match(await page.locator("#mode-status").textContent(), /must remain inside/i);

    // A valid mask inside the anatomy contour is accepted.
    await page.locator("#popout-mode").click();
    for (const [x, y] of [[70, 70], [150, 70], [150, 150], [70, 150]]) {
      await clickCanvasPoint(page, x, y);
    }
    await page.locator("#finish-polygon").click();
    assert.match(await page.locator(".part-item").textContent(), /pop-out set/);

    const jsonPath = await saveDownload(page, "#export-json", "rig-annotations-browser-test.json");
    const payload = JSON.parse(fs.readFileSync(jsonPath, "utf8"));
    const mapping = payload.compositor_mapping;
    assert.equal(mapping.layers.length, 1);
    assert.equal(mapping.layers[0].id, "near_forearm");
    assert.equal(mapping.layers[0].kind, "anatomy");
    assert.ok(Math.abs(mapping.layers[0].pivot[0] - 100) < 0.5, "pivot x should preserve sub-pixel canvas coordinates");
    assert.ok(Math.abs(mapping.layers[0].pivot[1] - 100) < 0.5, "pivot y should preserve sub-pixel canvas coordinates");
    assert.equal(mapping.popout_passes.length, 1);
    assert.ok(mapping.popout_passes[0].z > mapping.recommended_frame_front_z);
    assert.deepEqual(mapping.missing_pivots, []);
    assert.equal(mapping.ready_to_render, false);
    assert.ok(mapping.missing_required_visual_layers.includes("frame_front"));

    const anatomyPng = await saveDownload(page, "#export-layer", "near_forearm-browser-test.png");
    const maskPng = await saveDownload(page, "#export-mask", "near_forearm-popout-browser-test.png");
    for (const pngPath of [anatomyPng, maskPng]) {
      const signature = fs.readFileSync(pngPath).subarray(0, 8).toString("hex");
      assert.equal(signature, "89504e470d0a1a0a", path.basename(pngPath) + " must be PNG");
    }
    assert.deepEqual(errors, [], "browser must not report uncaught page errors");

    console.log("RIG ANNOTATOR BROWSER TEST: PASS");
    console.log("  local image load and source resolution gate: verified");
    console.log("  z-index validation and anatomy polygon: verified");
    console.log("  pivot containment: verified");
    console.log("  pop-out mask containment: verified");
    console.log("  compositor mapping, recommended z-order and incomplete-scene guard: verified");
    console.log("  anatomy PNG and pop-out mask PNG downloads: verified");
    console.log("  synthetic fixture only; no character art or external database content used");
    // Test the separate, local-only Visual Reference QA utility.
    await page.goto("http://127.0.0.1:" + PORT + "/tools/visual-qa/index.html", {waitUntil: "domcontentloaded"});
    await page.setInputFiles("#reference-file", SOURCE_IMAGE);
    await page.setInputFiles("#candidate-file", SOURCE_IMAGE);
    await page.waitForFunction(() => document.querySelector("#preview-status").textContent.includes("Both local images loaded"));
    await page.locator("#view-mode").selectOption("overlay");
    await page.locator("#view-mode").selectOption("difference");
    await page.locator("#view-mode").selectOption("side");
    await page.locator("#scale").evaluate((element) => {
      element.value = "100";
      element.dispatchEvent(new Event("input", {bubbles: true}));
    });
    await page.locator("#blend").evaluate((element) => {
      element.value = "50";
      element.dispatchEvent(new Event("input", {bubbles: true}));
    });

    for (const select of await page.locator(".rubric-row select").all()) {
      const key = await select.getAttribute("data-key");
      await select.selectOption(key === "palette" ? "4" : "5");
    }
    for (const gate of await page.locator(".veto").all()) {
      await gate.check();
    }
    assert.equal((await page.locator("#score-value").textContent()).trim(), "98.0/100");
    assert.match(await page.locator("#score-state").textContent(), /98% target/i);

    const comparisonPng = await saveDownload(page, "#export-preview", "private-visual-comparison-browser-test.png");
    assert.equal(
      fs.readFileSync(comparisonPng).subarray(0, 8).toString("hex"),
      "89504e470d0a1a0a",
      "comparison export must be PNG"
    );
    const qaReportPath = await saveDownload(page, "#export-report", "visual-reference-qa-browser-test.json");
    const qaReport = JSON.parse(fs.readFileSync(qaReportPath, "utf8"));
    assert.equal(qaReport.weighted_human_score, 98);
    assert.equal(qaReport.critical_gates_passed, true);
    assert.equal(qaReport.target_98_passed, true);
    assert.equal(qaReport.reference.source_url, "https://dblegends.net/characters?rar=LEGEND%2CULTRA");
    assert.match(qaReport.network_policy, /never fetched/i);
    assert.deepEqual(externalRequests, [], "local visual QA must not make external network requests");
    assert.deepEqual(errors, [], "browser must not report uncaught page errors");

    console.log("VISUAL REFERENCE QA BROWSER TEST: PASS");
    console.log("  two local images and side/overlay/difference modes: verified");
    console.log("  weighted human rubric computes 98/100 with all critical gates: verified");
    console.log("  comparison PNG and JSON report exports: verified");
    console.log("  reference URL stored only as text; zero external network requests: verified");
    console.log("  synthetic fixture only; no character art or external database content used");

  } finally {
    if (browser) await browser.close();
    server.kill("SIGTERM");
  }
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
