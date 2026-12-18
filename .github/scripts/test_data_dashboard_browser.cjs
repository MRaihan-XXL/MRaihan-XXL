const fs = require("node:fs");
const http = require("node:http");
const path = require("node:path");
const { chromium } = require(process.env.PLAYWRIGHT_MODULE_PATH);

const ROOT = path.resolve(__dirname, "../..");
const SITE = path.join(ROOT, "player", "data");
const SNAPSHOT = fs.readFileSync(path.join(ROOT, "generated", "snapshot.json"), "utf8");
const MIME = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8"
};

(async () => {
  const server = http.createServer((req, res) => {
    const pathname = decodeURIComponent(new URL(req.url, "http://127.0.0.1").pathname);
    const file = pathname === "/" ? path.join(SITE, "index.html") : path.resolve(SITE, "." + pathname);
    if (!file.startsWith(SITE + path.sep)) {
      res.writeHead(403); res.end("forbidden"); return;
    }
    fs.readFile(file, (error, bytes) => {
      if (error) { res.writeHead(404); res.end("not found"); return; }
      res.writeHead(200, { "Content-Type": MIME[path.extname(file)] || "application/octet-stream" });
      res.end(bytes);
    });
  });

  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const address = server.address();
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    await page.route("https://raw.githubusercontent.com/MRaihan-XXL/MRaihan-XXL/main/generated/snapshot.json", (route) =>
      route.fulfill({ status: 200, contentType: "application/json", headers: { "access-control-allow-origin": "*" }, body: SNAPSHOT })
    );
    await page.goto(`http://127.0.0.1:${address.port}/`);
    await page.waitForFunction(() => document.querySelector("#status-text")?.textContent === "Snapshot connected");

    const play = page.locator("#play-toggle");
    if (await play.isDisabled()) throw new Error("Play control is disabled after a valid snapshot loads");
    await play.click();
    await page.waitForFunction(() => document.querySelector("#play-label")?.textContent === "Pause");
    await page.waitForTimeout(650);
    const advanced = Number(await page.locator("#timeline").inputValue());
    if (advanced <= 0) throw new Error("Play did not advance the timeline");
    await play.click();
    await page.waitForFunction(() => document.querySelector("#play-label")?.textContent === "Play");

    await page.locator("#timeline").evaluate((el) => { el.value = "500"; el.dispatchEvent(new Event("input", { bubbles: true })); });
    if (!(await page.locator("#timeline-state").textContent()).includes("50%")) {
      throw new Error("Seeking did not update the visible progress state");
    }
    await page.locator("#speed").selectOption("2");
    await page.locator("#loop").uncheck();
    const metric = await page.locator("#metric-30d").textContent();
    if (!metric || metric === "—") throw new Error("Real snapshot metrics were not rendered");
    console.log("DATA PLAYER BROWSER TEST: PASS — snapshot load, play, pause, seek, speed, loop and real metrics");

    const reduced = await browser.newPage();
    await reduced.emulateMedia({ reducedMotion: "reduce" });
    await reduced.route("https://raw.githubusercontent.com/MRaihan-XXL/MRaihan-XXL/main/generated/snapshot.json", (route) =>
      route.fulfill({ status: 200, contentType: "application/json", headers: { "access-control-allow-origin": "*" }, body: SNAPSHOT })
    );
    await reduced.goto(`http://127.0.0.1:${address.port}/`);
    await reduced.waitForFunction(() => document.querySelector("#status-text")?.textContent === "Snapshot connected");
    if (!(await reduced.locator("#play-toggle").isDisabled())) {
      throw new Error("Reduced-motion mode must disable autoplay");
    }
    console.log("DATA PLAYER ACCESSIBILITY TEST: PASS — reduced-motion fallback");
    await reduced.close();
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
  }
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
