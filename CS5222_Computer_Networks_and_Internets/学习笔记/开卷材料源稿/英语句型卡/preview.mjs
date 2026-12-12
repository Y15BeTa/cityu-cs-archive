import { spawn } from "node:child_process";
import { writeFileSync, mkdirSync } from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const [, , htmlPath, outDir] = process.argv;
const PORT = 9400 + Math.floor(Math.random() * 200);
const profile = "/tmp/chrome-cdp-" + PORT;
mkdirSync(outDir, { recursive: true });
const chrome = spawn(CHROME, ["--headless=new","--remote-debugging-port="+PORT,"--user-data-dir="+profile,"--no-sandbox","--disable-gpu","--no-first-run","--allow-file-access-from-files","--hide-scrollbars","about:blank"], { stdio: "ignore" });
const base = "http://127.0.0.1:" + PORT;
for (let i = 0; i < 100; i++) { try { if ((await fetch(base + "/json/version")).ok) break; } catch {} await sleep(150); }
const list = await (await fetch(base + "/json/list")).json();
const ws = new WebSocket(list.find(t => t.type === "page").webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let id = 0; const pend = new Map(); const evs = new Map();
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { const p = pend.get(m.id); pend.delete(m.id); m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result); } else if (m.method) { const a = evs.get(m.method) || []; evs.delete(m.method); a.forEach(f => f(m.params)); } };
const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; ws.send(JSON.stringify({ id: i, method, params })); pend.set(i, { res, rej }); });
const once = (m) => new Promise((res, rej) => { const a = evs.get(m) || []; a.push(res); evs.set(m, a); setTimeout(() => rej(new Error("timeout")), 20000); });
await send("Page.enable");
await send("Network.enable");
await send("Network.setCacheDisabled", { cacheDisabled: true });
await send("Emulation.setDeviceMetricsOverride", { width: 1200, height: 1000, deviceScaleFactor: 2, mobile: false });
const loaded = once("Page.loadEventFired");
await send("Page.navigate", { url: "file://" + htmlPath + "?v=" + Date.now() });
await loaded; await sleep(1400);
await send("Runtime.evaluate", { expression: "window.scrollTo(0,0)" });
const expr = "(() => { const pages = [...document.querySelectorAll('.page')]; return pages.map((p, i) => { const r = p.getBoundingClientRect(); const cols = [...p.querySelectorAll('.col')].map(c => Math.round(c.getBoundingClientRect().height)); return { i: i + 1, top: Math.round(r.top + scrollY), left: Math.round(r.left + scrollX), w: Math.round(r.width), h: Math.round(r.height), cols, colsH: Math.round(p.querySelector('.cols').getBoundingClientRect().height) }; }); })()";
const r = await send("Runtime.evaluate", { returnByValue: true, expression: expr });
console.log(JSON.stringify(r.result.value));
for (const b of r.result.value) {
  const shot = await send("Page.captureScreenshot", { format: "png", fromSurface: true, captureBeyondViewport: true, clip: { x: b.left, y: b.top, width: b.w, height: b.h, scale: 1.6 } });
  writeFileSync(outDir + "/p" + b.i + ".png", Buffer.from(shot.data, "base64"));
}
chrome.kill("SIGTERM"); process.exit(0);