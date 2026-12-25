// Reproducible visual QA for the Legends roster and player.
// Requires Node 22+ and a local Chrome install.
// Usage: node tools/visual-qa/capture_legends.mjs
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const OUT = path.join(ROOT, 'docs/visual/roster-cutout-qa-2026-12-25');
const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9334;
fs.mkdirSync(OUT, { recursive: true });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const toUrl = (rel) => 'file:///' + path.join(ROOT, rel).replace(/\\/g, '/');
const harness = 'tools/visual-qa/legends-roster-harness.html';

const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
  `--remote-debugging-port=${PORT}`, `--user-data-dir=${path.join(process.env.TEMP || 'C:/Temp', 'mr-cdp-profile-qa')}`, 'about:blank',
], { stdio: 'ignore' });

async function getWs() {
  for (let i = 0; i < 40; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const page = list.find((t) => t.type === 'page');
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await sleep(250);
  }
  throw new Error('Chrome CDP not ready');
}

const ws = new WebSocket(await getWs());
await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
let nextId = 1;
const pending = new Map();
const errors = [];
ws.onmessage = (ev) => {
  const msg = JSON.parse(ev.data);
  if (msg.id && pending.has(msg.id)) {
    const { resolve, reject } = pending.get(msg.id);
    pending.delete(msg.id);
    msg.error ? reject(new Error(JSON.stringify(msg.error))) : resolve(msg.result);
  } else if (msg.method === 'Runtime.exceptionThrown') {
    errors.push('EXCEPTION ' + (msg.params.exceptionDetails?.text || '') + ' ' + (msg.params.exceptionDetails?.exception?.description || ''));
  } else if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error') {
    errors.push('LOG ' + msg.params.entry.text + ' ' + (msg.params.entry.url || ''));
  }
};
function send(method, params = {}) {
  const id = nextId++;
  return new Promise((resolve, reject) => {
    pending.set(id, { resolve, reject });
    ws.send(JSON.stringify({ id, method, params }));
  });
}
async function evalJs(expression) {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails));
  return r.result.value;
}
async function setViewport(width, height) {
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: width < 500 });
}
async function setReduced(reduced) {
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: reduced ? 'reduce' : 'no-preference' }] });
}
async function load(url, reduced = false) {
  await setReduced(reduced);
  await send('Page.navigate', { url });
  for (let i = 0; i < 80; i++) {
    await sleep(100);
    try { if (await evalJs('document.readyState') === 'complete') break; } catch {}
  }
  await sleep(1400);
}
async function shot(name, wait = 800) {
  await sleep(wait);
  const m = await send('Page.getLayoutMetrics');
  const cs = m.cssContentSize;
  const res = await send('Page.captureScreenshot', {
    format: 'png', captureBeyondViewport: true,
    clip: { x: 0, y: 0, width: Math.ceil(cs.width), height: Math.ceil(cs.height), scale: 1 },
  });
  fs.writeFileSync(path.join(OUT, name), Buffer.from(res.data, 'base64'));
  console.log('shot', name, Math.ceil(cs.width), 'x', Math.ceil(cs.height));
}
async function frame(name) {
  const res = await send('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: 900, height: 620, scale: 1 } });
  fs.writeFileSync(path.join(OUT, name), Buffer.from(res.data, 'base64'));
  console.log('frame', name);
}

await send('Page.enable');
await send('Runtime.enable');
await send('Log.enable');

// README roster harness at the four review widths.
for (const [name, w, h] of [
  ['after-roster-1280.png', 1280, 900], ['after-roster-900.png', 964, 900],
  ['after-roster-768.png', 768, 900], ['after-roster-390.png', 390, 844],
]) {
  await setViewport(w, h);
  await load(toUrl(harness), false);
  await shot(name, 900);
}

// Harness animation proof: same hero region captured 1.4s apart.
await setViewport(1280, 900);
await load(toUrl(harness), false);
await frame('anim-harness-a.png');
await sleep(1400);
await frame('anim-harness-b.png');

// Player: desktop, interactions, alternate units, mobile, reduced motion.
await setViewport(1280, 1000);
await load(toUrl('player/legends.html'), false);
const checks = {};
checks.reducedDefault = await evalJs("matchMedia('(prefers-reduced-motion: reduce)').matches");
checks.initialStatus = await evalJs("document.getElementById('status').textContent");
checks.rosterCount = await evalJs("document.getElementById('roster').children.length");
checks.rosterIds = await evalJs("Array.from(document.getElementById('roster').children).map(function(b){return b.getAttribute('aria-label')})");
checks.heroButton = await evalJs("({pressed:document.getElementById('heroBtn').getAttribute('aria-pressed'), text:document.getElementById('heroBtn').textContent})");
checks.charBox = await evalJs("(function(){var s=document.getElementById('stage').getBoundingClientRect(),c=document.getElementById('character').getBoundingClientRect();return {stage:[Math.round(s.width),Math.round(s.height)],char:[Math.round(c.width),Math.round(c.height)]};})()");
checks.anim = await evalJs("(function(){var a=document.querySelector('.character').getAnimations();return {count:a.length,state:a[0]&&a[0].playState,t0:a[0]&&Math.round(a[0].currentTime)};})()");
await shot('player-desktop-1280.png', 700);
await sleep(900);
checks.animAdvanced = await evalJs("(function(){var a=document.querySelector('.character').getAnimations();return a[0]&&Math.round(a[0].currentTime);})()");
await frame('anim-player-a.png');
await sleep(1400);
await frame('anim-player-b.png');

await evalJs("document.getElementById('motionBtn').click()");
checks.afterPause = await evalJs("({status:document.getElementById('status').textContent, cls:document.getElementById('stage').className, anim:document.querySelector('.character').getAnimations()[0].playState, pressed:document.getElementById('motionBtn').getAttribute('aria-pressed')})");
await evalJs("document.getElementById('motionBtn').click()");
checks.afterResume = await evalJs("document.querySelector('.character').getAnimations()[0].playState");
await evalJs("document.getElementById('auraBtn').click()");
await sleep(500);
checks.afterAuraOff = await evalJs("({status:document.getElementById('status').textContent, cls:document.getElementById('stage').className, vis:getComputedStyle(document.querySelector('.aura')).visibility, op:getComputedStyle(document.querySelector('.aura')).opacity})");
await evalJs("document.getElementById('auraBtn').click()");
await evalJs("(function(){var s=document.getElementById('speed');s.value='2';s.dispatchEvent(new Event('input',{bubbles:true}));})()");
checks.afterSpeed = await evalJs("({out:document.getElementById('speedOut').textContent, tPulse:getComputedStyle(document.getElementById('stage')).getPropertyValue('--t-pulse')})");
await evalJs("(function(){var s=document.getElementById('intensity');s.value='1.5';s.dispatchEvent(new Event('input',{bubbles:true}));})()");
checks.afterIntensity = await evalJs("({out:document.getElementById('intensityOut').textContent, pts:document.querySelectorAll('#particles .pt').length, val:getComputedStyle(document.getElementById('stage')).getPropertyValue('--intensity')})");

// Supporting roster indices: [508,495,735,680,730,751,726,717]
await evalJs("document.getElementById('roster').children[6].click()");
await sleep(600);
checks.unit726 = await evalJs("({name:document.getElementById('name').textContent, card:document.getElementById('stage').classList.contains('is-card'), img:document.getElementById('character').getAttribute('src'), tier:document.getElementById('tier').textContent})");
await shot('player-726.png', 500);
await evalJs("document.getElementById('roster').children[5].click()");
await sleep(500);
checks.unit751 = await evalJs("({name:document.getElementById('name').textContent, card:document.getElementById('stage').classList.contains('is-card'), img:document.getElementById('character').getAttribute('src')})");
await shot('player-751.png', 500);
await evalJs("document.getElementById('roster').children[4].click()");
await sleep(500);
checks.unit730 = await evalJs("({name:document.getElementById('name').textContent, card:document.getElementById('stage').classList.contains('is-card'), img:document.getElementById('character').getAttribute('src')})");
await shot('player-730.png', 500);
await evalJs("document.getElementById('roster').children[2].click()");
await sleep(500);
checks.duo735 = await evalJs("({name:document.getElementById('name').textContent, card:document.getElementById('stage').classList.contains('is-card')})");
await shot('player-duo-735.png', 500);

// Hero return (no duplicated hero card in the grid).
await evalJs("document.getElementById('heroBtn').click()");
await sleep(400);
checks.heroReturn = await evalJs("({name:document.getElementById('name').textContent, cid:document.getElementById('cid').textContent, heroPressed:document.getElementById('heroBtn').getAttribute('aria-pressed')})");

// Keyboard navigation inside the support grid.
await evalJs("document.getElementById('roster').children[0].focus()");
await evalJs("document.getElementById('roster').children[0].click()");
await sleep(200);
await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'ArrowRight', code: 'ArrowRight', windowsVirtualKeyCode: 39 });
await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'ArrowRight', code: 'ArrowRight', windowsVirtualKeyCode: 39 });
await sleep(300);
checks.keyboardNext = await evalJs("({cid:document.getElementById('cid').textContent, name:document.getElementById('name').textContent})");

// Pointer tilt.
await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 300, y: 520 });
await sleep(300);
checks.tilt = await evalJs("({px:getComputedStyle(document.getElementById('stage')).getPropertyValue('--px'), py:getComputedStyle(document.getElementById('stage')).getPropertyValue('--py'), cls:document.getElementById('stage').className})");
await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 1200, y: 1100 });
await sleep(400);
checks.tiltReset = await evalJs("getComputedStyle(document.getElementById('stage')).getPropertyValue('--px')");

await setViewport(390, 844);
await load(toUrl('player/legends.html'), false);
checks.mobileMetrics = await evalJs("({sw:document.documentElement.scrollWidth,iw:window.innerWidth,stage:(function(){var r=document.getElementById('stage').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})(),char:(function(){var r=document.getElementById('character').getBoundingClientRect();return [Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]})()})");
await shot('player-mobile-390.png', 700);

await setViewport(1280, 1000);
await load(toUrl('player/legends.html'), true);
checks.reduced = await evalJs("({status:document.getElementById('status').textContent, cls:document.getElementById('stage').className, state:document.querySelector('.character').getAnimations()[0]&&document.querySelector('.character').getAnimations()[0].playState})");

checks.consoleErrors = errors;
fs.writeFileSync(path.join(OUT, 'player-checks.json'), JSON.stringify(checks, null, 2) + '\n');
console.log(JSON.stringify(checks, null, 2));
ws.close();
chrome.kill();
