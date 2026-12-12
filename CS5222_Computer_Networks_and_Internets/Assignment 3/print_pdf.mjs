// Print a local HTML file to PDF through the Chrome DevTools Protocol,
// so that headers/footers can be switched off (the --print-to-pdf flag ignores that option here).
import { spawn } from "node:child_process";
import { writeFileSync, existsSync } from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";

const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const [, , htmlPath, pdfPath] = process.argv;
if (!htmlPath || !pdfPath) {
  console.error("usage: node print_pdf.mjs <input.html> <output.pdf>");
  process.exit(1);
}

const PORT = 9333;
const chrome = spawn(CHROME, [
  "--headless=new",
  "--remote-debugging-port=" + PORT,
  "--user-data-dir=/tmp/chrome-cdp-a3",
  "--no-sandbox",
  "--disable-gpu",
  "--disable-crash-reporter",
  "--disable-breakpad",
  "--no-first-run",
  "--no-default-browser-check",
  "--allow-file-access-from-files",
  "--hide-scrollbars",
  "about:blank",
], { stdio: "ignore", env: { ...process.env, TMPDIR: "/tmp" } });

const base = "http://127.0.0.1:" + PORT;

async function waitForDevtools() {
  for (let i = 0; i < 100; i++) {
    try {
      const r = await fetch(base + "/json/version");
      if (r.ok) return await r.json();
    } catch {}
    await sleep(150);
  }
  throw new Error("Chrome DevTools endpoint did not start");
}

class Cdp {
  constructor(ws) { this.ws = ws; this.id = 0; this.pending = new Map(); this.events = new Map(); }
  static async connect(url) {
    const ws = new WebSocket(url);
    await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
    const c = new Cdp(ws);
    ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && c.pending.has(msg.id)) {
        const { resolve, reject } = c.pending.get(msg.id);
        c.pending.delete(msg.id);
        msg.error ? reject(new Error(JSON.stringify(msg.error))) : resolve(msg.result);
      } else if (msg.method) {
        const waiters = c.events.get(msg.method) || [];
        c.events.delete(msg.method);
        waiters.forEach((w) => w(msg.params));
      }
    };
    return c;
  }
  send(method, params = {}) {
    const id = ++this.id;
    this.ws.send(JSON.stringify({ id, method, params }));
    return new Promise((resolve, reject) => this.pending.set(id, { resolve, reject }));
  }
  once(method, timeoutMs = 20000) {
    return new Promise((resolve, reject) => {
      const arr = this.events.get(method) || [];
      arr.push(resolve);
      this.events.set(method, arr);
      setTimeout(() => reject(new Error("timeout waiting for " + method)), timeoutMs);
    });
  }
}

const version = await waitForDevtools();
let pageWs;
try {
  const r = await fetch(base + "/json/new?" + encodeURIComponent("about:blank"), { method: "PUT" });
  const target = await r.json();
  pageWs = target.webSocketDebuggerUrl;
} catch {
  const list = await (await fetch(base + "/json/list")).json();
  pageWs = list.find((t) => t.type === "page").webSocketDebuggerUrl;
}

const cdp = await Cdp.connect(pageWs);
await cdp.send("Page.enable");
const loaded = cdp.once("Page.loadEventFired");
await cdp.send("Page.navigate", { url: "file://" + htmlPath });
await loaded;
await sleep(1200);  // let the inline SVGs settle

const { data } = await cdp.send("Page.printToPDF", {
  printBackground: true,
  displayHeaderFooter: false,
  preferCSSPageSize: true,
  marginTop: 0, marginBottom: 0, marginLeft: 0, marginRight: 0,
});
writeFileSync(pdfPath, Buffer.from(data, "base64"));
console.log("wrote", pdfPath, existsSync(pdfPath));
chrome.kill("SIGTERM");
process.exit(0);
