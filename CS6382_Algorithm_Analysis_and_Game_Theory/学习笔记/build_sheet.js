// CS6382 开卷小抄：LaTeX 版 markdown → A4 两栏 HTML（KaTeX 服务端渲染）
//
// 依赖：node + katex。首次安装（cache/HOME 指到可写目录）：
//   mkdir -p ~/katexenv && cd ~/katexenv && npm i katex@0.16.9
// 运行：
//   KATEX_DIR=~/katexenv/node_modules/katex node build_sheet.js 开卷小抄_内容源_v0.5.md ./html
//   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
//     --no-pdf-header-footer --virtual-time-budget=8000 --print-to-pdf=./html/sheet.pdf \
//     file://$PWD/html/sheet.html
const fs = require('fs');
const path = require('path');
let KATEX_DIR = process.env.KATEX_DIR || '/tmp/cs6382gen/katex/node_modules/katex';
let katex;
try { katex = require('katex'); } catch (e) { katex = require(KATEX_DIR); }

const [, , mdPath, outDir] = process.argv;
const md = fs.readFileSync(mdPath, 'utf8');

let errs = 0;
function renderTex(tex, display) {
  try {
    return katex.renderToString(tex, { displayMode: display, throwOnError: true, strict: 'ignore' });
  } catch (e) {
    errs++;
    return '<span style="color:#c00">[TeX ERR]</span>';
  }
}
function esc(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
function inline(line) {
  const parts = line.split('$');
  let out = '';
  for (let i = 0; i < parts.length; i++) {
    out += (i % 2 === 1) ? renderTex(parts[i], false) : esc(parts[i]);
  }
  return out;
}

const blocks = [];
let cur = null;
for (const raw of md.split('\n')) {
  const line = raw.replace(/\s+$/, '');
  if (line.startsWith('# ')) continue;
  if (line.startsWith('> ')) continue;
  if (line.startsWith('## ')) {
    let head = line.slice(3).trim();
    let mark = '';
    if (head.endsWith('★') || head.endsWith('○')) { mark = head.slice(-1); head = head.slice(0, -1).trim(); }
    cur = { head, mark, rows: [] };
    blocks.push(cur);
    continue;
  }
  if (!cur || !line.startsWith('- ')) continue;
  let body = line.slice(2).trim();
  let kind = '';
  if (body.startsWith('@ ')) { kind = 'en'; body = body.slice(2).trim(); }
  else if (body.startsWith('! ')) { kind = 'hot'; body = body.slice(2).trim(); }
  const dm = body.match(/^\$\$([\s\S]+)\$\$$/);
  if (dm) { cur.rows.push({ kind, html: renderTex(dm[1], true) }); }
  else { cur.rows.push({ kind, html: inline(body) }); }
}

const body = blocks.map(b => {
  const mk = b.mark ? ' <span class="mark">' + b.mark + '</span>' : '';
  const rows = b.rows.map(r => '<p class="' + r.kind + '">' + r.html + '</p>').join('\n');
  return '<h2>' + esc(b.head) + mk + '</h2>\n' + rows;
}).join('\n');

const KATEX_CSS = path.join(KATEX_DIR, 'dist', 'katex.min.css');
const css = fs.readFileSync(KATEX_CSS, 'utf8');
const html = '<!doctype html><html><head><meta charset="utf-8"><style>' + css + '</style>' +
'<style>' +
'@page{size:A4;margin:6.5mm 7mm}' +
'html,body{margin:0;padding:0}' +
'body{position:relative;font-family:"Times New Roman","Heiti SC",serif;font-size:8.0pt;line-height:10.4pt;color:#111}' +
'.rule{position:absolute;left:50%;top:12mm;bottom:5mm;width:0.5pt;background:#BFCCDB}' +
'.hdr{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:3pt;font-size:9.2pt;color:#143A5C;letter-spacing:0.2pt}' +
'.hdr span{font-size:7.2pt;color:#555}' +
'.cols{column-count:2;column-gap:5mm;column-fill:auto}' +
'h2{font-family:"Heiti SC",sans-serif;font-size:9.2pt;color:#143A5C;margin:4.2pt 0 1pt;line-height:11.0pt;break-after:avoid}' +
'h2 .mark{color:#C00000;font-size:7pt}' +
'p{margin:0.4pt 0;text-indent:0;break-inside:avoid}' +
'p.en{color:#2E75B6}' +
'p.hot{color:#9C1B1B}' +
'.katex{font-size:1.05em}' +
'.katex-display{margin:1pt 0}' +
'</style></head><body>' +
'<div class="hdr"><b>CS6382 · ALGORITHM ANALYSIS &amp; GAME THEORY</b><span>Final 12-19 09:30–11:30 · LT-15 · 1×A4 单面手写</span></div>' +
'<div class="rule"></div><div class="cols">' + body + '</div></body></html>';

fs.mkdirSync(outDir, { recursive: true });
fs.copyFileSync(KATEX_CSS, path.join(outDir, 'katex.min.css'));
fs.cpSync(path.join(KATEX_DIR, 'dist', 'fonts'), path.join(outDir, 'fonts'), { recursive: true });
fs.writeFileSync(path.join(outDir, 'sheet.html'), html);
console.log('blocks', blocks.length, 'tex errors', errs, 'html bytes', html.length);