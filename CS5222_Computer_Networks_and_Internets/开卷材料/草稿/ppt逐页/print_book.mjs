import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";

const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const [, , htmlPath, pdfPath] = process.argv;
const PORT = 9351;
const chrome = spawn(CHROME, [
  "--headless=new", "--remote-debugging-port=" + PORT,
  "--user-data-dir=/tmp/chrome-cdp-book", "--no-sandbox", "--disable-gpu",
  "--disable-crash-reporter", "--disable-breakpad", "--no-first-run",
  "--no-default-browser-check", "--allow-file-access-from-files", "--hide-scrollbars",
  "about:blank",
], { stdio: "ignore", env: { ...process.env, TMPDIR: "/tmp" } });
const base = "http://127.0.0.1:" + PORT;
async function waitDevtools() {
  for (let i = 0; i < 120; i++) {
    try { const r = await fetch(base + "/json/version"); if (r.ok) return await r.json(); } catch {}
    await sleep(150);
  }
  throw new Error("devtools not up");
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
        const { resolve, reject } = c.pending.get(msg.id); c.pending.delete(msg.id);
        msg.error ? reject(new Error(JSON.stringify(msg.error))) : resolve(msg.result);
      } else if (msg.method) {
        const w = c.events.get(msg.method) || []; c.events.delete(msg.method); w.forEach(f => f(msg.params));
      }
    };
    return c;
  }
  send(method, params = {}) {
    const id = ++this.id; this.ws.send(JSON.stringify({ id, method, params }));
    return new Promise((resolve, reject) => this.pending.set(id, { resolve, reject }));
  }
  once(method, timeoutMs = 30000) {
    return new Promise((resolve, reject) => {
      const arr = this.events.get(method) || []; arr.push(resolve); this.events.set(method, arr);
      setTimeout(() => reject(new Error("timeout " + method)), timeoutMs);
    });
  }
}
await waitDevtools();
const list = await (await fetch(base + "/json/list")).json();
const pageWs = list.find(t => t.type === "page").webSocketDebuggerUrl;
const cdp = await Cdp.connect(pageWs);
await cdp.send("Page.enable");
const loaded = cdp.once("Page.loadEventFired");
await cdp.send("Page.navigate", { url: "file://" + htmlPath });
await loaded;
await sleep(1800);
const footer = '<div style=\'width:100%;font-family:"Helvetica Neue",Helvetica,Arial,"PingFang SC";font-size:7.4pt;color:#000;padding:0 6mm;display:flex;justify-content:space-between;\'>'
  + '<span style=\'border-top:.5pt solid #000;padding-top:.8mm;flex:1\'>CS5222 · PPT 逐页精讲（中英对照·黑白高对比）</span>'
  + '<span style=\'border-top:.5pt solid #000;padding-top:.8mm;padding-left:3mm\'><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>';
const { data } = await cdp.send("Page.printToPDF", {
  printBackground: true, displayHeaderFooter: true,
  headerTemplate: '<span style="font-size:0"></span>',
  footerTemplate: footer,
  preferCSSPageSize: true,
  marginTop: 0, marginBottom: 0, marginLeft: 0, marginRight: 0,
});
writeFileSync(pdfPath, Buffer.from(data, "base64"));
console.log("wrote", pdfPath);
chrome.kill("SIGTERM"); process.exit(0);
