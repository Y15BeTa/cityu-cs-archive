// CS6382 习题汇编：HTML 片段 + KaTeX → A4 单栏 PDF
// 用法：node build_习题汇编.js
// 依赖：node、katex（默认 /tmp/cs6382gen/katex/node_modules/katex，可用 KATEX_DIR 覆盖）、
//       Google Chrome（headless 打印）
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const KATEX_DIR = process.env.KATEX_DIR || '/tmp/cs6382gen/katex/node_modules/katex';
const katex = require(KATEX_DIR);
const HERE = __dirname;

function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
let texErrors = 0;
function tex(t, display){
  try { return katex.renderToString(t, {displayMode: display, throwOnError: true, strict: 'ignore'}); }
  catch(e){ texErrors++; console.error('TeX ERR:', t.slice(0,80)); return '<span class="texerr">[TeX]</span>'; }
}
// 正文里的 $...$ / $$...$$ 渲染；\$ 还原为美元符号
function renderMath(src){
  const stash = [];
  src = src.replace(/\\\$/g, () => { stash.push('$'); return '\u0001' + (stash.length-1) + '\u0002'; });
  src = src.replace(/\$\$([\s\S]+?)\$\$/g, (m,t)=> tex(t.trim(), true));
  src = src.replace(/\$([^$\n]+?)\$/g, (m,t)=> tex(t.trim(), false));
  src = src.replace(/\u0001(\d+)\u0002/g, (m,i)=> stash[+i]);
  return src;
}

const CSS = [
'@page { size: A4; margin: 21mm 21mm 19mm 21mm; }',
'@page { @top-left { content: "CS6382 · 期末习题汇编"; font-family:"Heiti SC","PingFang SC",sans-serif; font-size:8pt; color:#A8A8A8; letter-spacing:0.6pt; } @top-right { content: string(part); font-family:"Heiti SC","PingFang SC",sans-serif; font-size:8pt; color:#A8A8A8; } @bottom-center { content: counter(page) " / " counter(pages); font-size:8.4pt; color:#B0B0B0; } }',
'@page:first { @top-left { content:none } @top-right { content:none } @bottom-center { content:none } }',
'html, body { margin:0; padding:0; }',
'body { font-family: "Times New Roman", "Songti SC", "STSong", serif; font-size:10.2pt; line-height:1.72; color:#1b1b1b; -webkit-font-smoothing:antialiased; }',
'.cover { height:250mm; display:flex; flex-direction:column; justify-content:center; break-after:page; }',
'.cover .kicker { font-family:"Heiti SC","PingFang SC",sans-serif; font-size:10pt; letter-spacing:3pt; color:#7A8B99; }',
'.cover h1 { font-family:"Heiti SC","PingFang SC",sans-serif; font-size:30pt; line-height:1.3; margin:8mm 0 4mm; color:#14324A; font-weight:600; }',
'.cover .sub { font-size:13pt; color:#38607D; margin-bottom:14mm; }',
'.cover .meta { font-size:9.6pt; color:#555; line-height:2.0; }',
'.cover .rule { width:38mm; height:2.4pt; background:#B03A2E; margin:6mm 0; }',
'.cover .quote { margin-top:16mm; font-size:9.4pt; color:#6b6b6b; border-left:2pt solid #D9C3B8; padding-left:5mm; }',
'h2.part { font-family:"Heiti SC","PingFang SC",sans-serif; font-size:19pt; color:#14324A; margin:0 0 2mm; font-weight:600; break-before:page; }',
'h2.part .no { color:#B03A2E; font-size:11pt; letter-spacing:2pt; display:block; margin-bottom:2mm; }',
'h2.part .pname { string-set: part content(); }',
'.part-intro { font-size:9.6pt; color:#4b4b4b; background:#F7F4F0; border-left:2.6pt solid #C9A227; padding:3mm 4mm; margin:0 0 6mm; line-height:1.7; }',
'h3.type { font-family:"Heiti SC","PingFang SC",sans-serif; font-size:12.8pt; color:#1F4E6B; margin:7mm 0 1.6mm; padding-left:3mm; border-left:3.4pt solid #1F4E6B; break-after:avoid; }',
'h3.type .cnt { font-size:9pt; color:#8a8a8a; font-weight:400; margin-left:3mm; }',
'.type-note { font-size:9.2pt; color:#5a5a5a; margin:0 0 3mm; padding-left:3mm; }',
'.prob { margin:0 0 9pt; }',
'.phead { display:flex; align-items:baseline; gap:6pt; break-after:avoid; }',
'.pid { font-family:"SF Mono","Menlo",monospace; font-size:8.6pt; color:#B03A2E; border:0.7pt solid #E3B9AC; border-radius:2pt; padding:0.6pt 3.4pt; white-space:nowrap; }',
'.psrc { font-size:8.5pt; color:#6b6b6b; }',
'.psrc b { color:#333; font-weight:600; }',
'.ptag { font-size:8.5pt; color:#2E6B8A; margin:1.2pt 0 3pt; letter-spacing:0.2pt; }',
'.prob p { margin:2.4pt 0; text-align:justify; }',
'.prob p.en { font-size:10pt; }',
'.prob p.zh { font-size:9.1pt; color:#4a4a4a; background:#FAF8F5; padding:1.6mm 2.6mm; border-radius:1.5pt; }',
'.prob p.hint { font-size:8.9pt; color:#7a5a1e; }',
'.prob ul { margin:2pt 0 2pt 5mm; padding:0; }',
'.prob li { margin:1pt 0; font-size:9.6pt; }',
'table { border-collapse:collapse; margin:3pt auto 4pt; font-size:9.4pt; }',
'th, td { padding:1.6pt 9pt; text-align:center; }',
'thead th { border-top:1pt solid #333; border-bottom:0.6pt solid #333; font-weight:600; }',
'tbody tr:last-child td { border-bottom:1pt solid #333; }',
'td.l, th.l { text-align:left; }',
'.marks { color:#B03A2E; font-weight:600; }',
'.note { font-size:9.2pt; color:#444; border:0.7pt solid #E2D8CC; background:#FCFAf7; padding:2.6mm 3.4mm; margin:4mm 0; line-height:1.7; }',
'.note b { color:#14324A; }',
'.toc { font-size:10pt; line-height:2.1; }',
'.toc .lvl1 { font-family:"Heiti SC","PingFang SC",sans-serif; font-size:12pt; color:#14324A; margin-top:5mm; }',
'.toc .lvl2 { margin-left:8mm; color:#333; }',
'.toc .lvl2 span.n { color:#999; font-size:8.6pt; margin-left:4mm; }',
'.blank { height:6mm; }',
'.key { color:#8C2F1E; font-weight:600; }',
'.ans { margin:0 0 6pt; padding-bottom:5pt; border-bottom:0.4pt solid #EFEAE3; }',
'.ans p { font-size:9.7pt; margin:1.8pt 0; }',
'.ans p.key { font-size:10pt; }',
'.ans p.step { padding-left:4mm; }',
'.flag { font-size:8.4pt; color:#8a6d3b; background:#FBF7EC; border-left:2pt solid #D9BE7A; padding:1.2mm 2.4mm; margin:2pt 0; }',
'.texerr { color:#c00; }',
'.foot { margin-top:10mm; font-size:8.6pt; color:#999; text-align:center; }'
].join('\n');

const HEAD = (title, extra, bodyClass) => '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>' + title + '</title>\n' +
  '<link rel="stylesheet" href="file://' + KATEX_DIR + '/dist/katex.min.css">\n' +
  '<style>' + CSS + (extra || '') + '</style></head><body' + (bodyClass ? ' class="' + bodyClass + '"' : '') + '>';

function toPdf(out, html){
  const htmlPath = path.join(HERE, out + '.html');
  fs.writeFileSync(htmlPath, html);
  const pdfPath = path.join(HERE, out + '.pdf');
  execFileSync('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', [
    '--headless=new','--disable-gpu','--no-sandbox','--no-pdf-header-footer',
    '--user-data-dir=/tmp/cs6382gen/chromeprofile',
    '--virtual-time-budget=15000','--run-all-compositor-stages-before-draw',
    '--print-to-pdf=' + pdfPath, 'file://' + htmlPath
  ], {stdio:'ignore'});
  try {
    execFileSync(process.env.PY_PDF || 'python3', [path.join(HERE, '_duplex.py'), pdfPath], {stdio:'ignore'});
  } catch(e) { console.log('  (duplex flag skipped)'); }
  const kb = Math.round(fs.statSync(pdfPath).size/1024);
  console.log('built', out, kb + 'KB', 'texErrors=' + texErrors);
}

function build(opts){
  const frags = opts.fragments || fs.readdirSync(HERE).filter(f=>/^_q\d+\.html$/.test(f)).sort();
  let body = frags.map(f => fs.readFileSync(path.join(HERE, f), 'utf8')).join('\n');
  body = renderMath(body);
  toPdf(opts.out, HEAD(opts.title) + body + '</body></html>');
}

const PRINT_CSS = [
'@page { size: A4; margin: 18mm 18mm 16mm 24mm; }',
'@page { @top-left { content: "CS6382 · 期末习题册"; font-family:"Heiti SC","PingFang SC",sans-serif; font-size:7.6pt; color:#999; } @top-right { content: string(part); font-family:"Heiti SC","PingFang SC",sans-serif; font-size:7.6pt; color:#999; } @bottom-center { content: counter(page) " / " counter(pages); font-size:8pt; color:#999; } }',
'@page:first { @top-left{content:none} @top-right{content:none} @bottom-center{content:none} }',
'body.print { font-size:10.2pt; line-height:1.62; color:#000; }',
'body.print .cover h1 { color:#000; }',
'body.print .cover .kicker { color:#555; }',
'body.print .cover .sub { color:#222; }',
'body.print .cover .rule { background:#000; height:1.6pt; }',
'body.print .cover .quote { border-left:1pt solid #999; color:#444; }',
'body.print h2.part { color:#000; }',
'body.print h2.part .no { color:#000; }',
'body.print h3.type { color:#000; border-left:3.2pt solid #000; }',
'body.print h3.type .cnt { color:#666; }',
'body.print .part-intro { background:none; border-left:1.8pt solid #000; color:#222; padding:1mm 0 1mm 4mm; margin:0 0 6mm; }',
'body.print .type-note { color:#444; }',
'body.print .pid { color:#000; border:0.7pt solid #666; border-radius:1.5pt; display:inline-block; margin-right:6pt; }',
'body.print .psrc { color:#444; }',
'body.print .psrc b { color:#000; }',
'body.print .ptag { color:#555; font-style:italic; }',
'body.print .prob p.zh { background:none; color:#333; padding:0; }',
'body.print .prob p.hint { color:#444; }',
'body.print .note { border:0.8pt solid #888; background:none; color:#111; }',
'body.print .toc .lvl1 { color:#000; }',
'body.print .toc { line-height:1.86; }',
'body.print .marks { color:#000; font-weight:700; }',
'body.print table { font-size:9.2pt; }',
'body.print thead th { border-top:1pt solid #000; border-bottom:0.6pt solid #000; }',
'body.print tbody tr:last-child td { border-bottom:1pt solid #000; }',
'body.print .foot { color:#777; }',
'body.print .prob { margin-bottom:4mm; break-inside:avoid; }',
'body.print .blank-space { width:100%; }',
'body.print .keep { break-inside:avoid; }',
'body.print .grp { break-before:page; }',
'body.print .grp.nobreak { break-before:auto; }',
'body.print .prob.lp { break-before:page; }',
'body.print table.appendix { font-size:7.2pt; width:100%; }',
'body.print table.appendix th, body.print table.appendix td { padding:0.5pt 5.5pt; }',
'body.print .cont-break { break-before:page; }',
'body.print .cont-head { font-size:9pt; color:#666; margin:0 0 3mm; border-bottom:0.5pt solid #DDD; padding-bottom:1.2mm; }',
'body.print .workrow { display:flex; justify-content:flex-end; gap:5mm; font-size:7.8pt; color:#888; margin:-0.4mm 0 1.4mm; }',
'body.print h2.part.nobreak { break-before:auto; margin-top:2mm; }',
'body.print .pb { break-before: page; height:0; }',
'body.print .filler { height:245mm; }',
'body.print .fillerpage { height:238mm; break-before:page; break-after:page; }',
'body.print .fillerpage.h2fill { break-after:auto; }',
'body.print .filler-label { display:block; padding-top:3mm; font-size:8pt; color:#BBB; letter-spacing:2pt; }',
'body.print .cont-head { font-size:9pt; color:#666; margin:0 0 3mm; border-bottom:0.5pt solid #DDD; padding-bottom:1.2mm; }',
'body.print h2.part { break-before: page; }',
'body.print .toc .lvl1, body.print .toc .lvl2 { display:flex; align-items:baseline; }',
'body.print .toc .dots { flex:1; border-bottom:0.6pt dotted #BBB; margin:0 3mm 1.4mm; }',
'body.print .toc .pg { min-width:8mm; text-align:right; }',
'body.print .toc .tt { white-space:nowrap; }'
].join('\n');

const PRINT_COVER = [
'<section class="cover">',
'  <div class="kicker">CITY UNIVERSITY OF HONG KONG · CS6382</div>',
'  <h1>算法分析与博弈论<br>期末习题册</h1>',
'  <div class="sub">打印手写版 · 44 题 · 单栏 A4</div>',
'  <div class="rule"></div>',
'  <div class="meta">',
'    2026/27 Semester A　·　期末考试 2026-12-19（周六）09:30–11:30<br>',
'    姓名 ____________　　日期 ____________　　目标得分 ______ / 60<br>',
'    建议：双面长边翻、A4 100%、黑白打印；左侧留 24mm 装订边',
'  </div>',
'  <div class="quote">每题下方留白作答，按题型给 70–130mm；一道题不跨页。做完在题头右侧记用时，再翻《答案册》核对。</div>',
'</section>'
].join('\n');

const BLANK = {
 'T1-1':85,'T1-2':85,'T1-3':75,'T1-4':75,'T1-5':75,'T1-6':100,'T1-7':85,
 'T2-1':120,'T2-2':110,'T2-3':110,'T2-4':120,'T2-5':120,
 'T3-1':120,'T3-2':105,'T3-3':110,'T3-4':125,'T3-5':90,'T3-6':95,
 'T4-1':115,'T4-2':105,
 'T5-1':95,'T5-2':130,
 'T6-1':110,'T6-2':110,'T6-3':110,
 'T7-1':115,'T7-2':115,'T7-3':100,'T7-4':90,
 'T8-1':85,'T8-2':90,
 'T9-1':105,'T9-2':105,'T9-3':90,'T9-4':85,
 'T10-1':90,'T10-2':95,
 'T11-1':90,'T11-2':85,
 'T12-1':125,
 'T13-1':125,'T13-2':95,'T13-3':70,'T13-4':80
};

function withBlanks(body, map){
  return body.replace(/<section class="prob">([\s\S]*?)<\/section>/g, function(m, inner){
    var pm = inner.match(/class="pid">([^<]+)</);
    var pid = pm ? pm[1].trim() : '';
    var h = (map && map[pid] != null) ? map[pid] : 0;
    var work = '<div class="workrow"><span>用时 ______ 分</span><span class="box">□ 做完\u3000□ 已核对</span></div>';
    var withWork = inner.replace(/(<div class="ptag">[\s\S]*?<\/div>)/, '$1' + work);
    return '<section class="prob">' + withWork + '<div class="blank-space" style="height:' + h + 'mm"></div></section>';
  });
}

function measureStatements(body){
  var script = '<script>window.addEventListener("load",function(){var o={};document.querySelectorAll("section.prob").forEach(function(s){var p=s.querySelector(".pid"),b=s.querySelector(".blank-space");var h=s.getBoundingClientRect().height/3.7795-(b?parseFloat(b.style.height)||0:0);if(p)o[p.textContent.trim()]=Math.round(h*10)/10;});document.title="M"+JSON.stringify(o);});<\/script>';
  var html = HEAD('m', PRINT_CSS, 'print') + renderMath(body) + script + '</body></html>';
  var hp = path.join(HERE, '_measure.html');
  fs.writeFileSync(hp, html);
  var out = execFileSync('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', [
    '--headless=new','--disable-gpu','--no-sandbox','--user-data-dir=/tmp/cs6382gen/chromeprofile',
    '--virtual-time-budget=8000','--dump-dom','file://' + hp
  ], {encoding:'utf8', stdio:['ignore','pipe','ignore']});
  var m = out.match(/<title>M([\s\S]*?)<\/title>/);
  if(!m) return {};
  try { return JSON.parse(m[1]); } catch(e){ return {}; }
}

function buildPrint(){
  var names = ['_q1.html','_q2.html','_q3.html','_q4.html'];
  var body = names.map(function(n){ return fs.readFileSync(path.join(HERE, n), 'utf8'); }).join('\n');
  body = body.replace(/<!--PRINT-COVER-START-->[\s\S]*?<!--PRINT-COVER-END-->/, PRINT_COVER);
  body = body.replace(/<h2 class="part"><span class="no">使用说明<\/span>[\s\S]*?<!--PRINT-NOTE-END-->/, '');
  body = body.replace('<h2 class="part"><span class="no">目录</span>', '<h2 class="part nobreak"><span class="no">目录</span>');
  body = body.replace('<h2 class="part"><span class="no">附录</span>', '<div class="pb"></div><h2 class="part"><span class="no">附录</span>');
  body = body.replace('题目册 · 按考试题型编次', '习题册 · 打印手写版');

  body = body.replace(/<div class="lvl2">(T(\d+)[^<]*)<span class="n">([^<]*)<\/span><\/div>/g, function(m, txt, num, cnt){
    return '<div class="lvl2"><span class="tt">' + txt + '</span><span class="n">' + cnt + '</span><span class="dots"></span><span class="pg" data-t="T' + num + '"></span></div>';
  });
  body = body.replace(/<div class="lvl1">第([一二三四])编([^<]*)<\/div>/g, function(m, n, rest){
    return '<div class="lvl1"><span class="tt">第' + n + '编' + rest + '</span><span class="dots"></span><span class="pg" data-b="' + n + '"></span></div>';
  });

  var fill = [];
  var used = {};
  try { fill = JSON.parse(fs.readFileSync(path.join(HERE, '_fill.json'), 'utf8')); } catch(e){}
  var toc = {};
  try { toc = JSON.parse(fs.readFileSync(path.join(HERE, '_toc.json'), 'utf8')); } catch(e){}

  var LONG = { 'T5-2':1, 'T13-1':1, 'T9-1':1, 'T6-1':1, 'T7-1':1 };
  var map = {};
  Object.keys(BLANK).forEach(function(k){ map[k] = BLANK[k]; });
  Object.keys(LONG).forEach(function(k){ if (map[k]) map[k] = 90; });

  body = body.replace(/<section class="prob">([\s\S]*?)<\/section>/g, function(m, inner){
    var pm = inner.match(/class="pid">([^<]+)</);
    var pid = pm ? pm[1].trim() : '';
    var work = '<div class="workrow"><span>用时 ______ 分</span><span class="box">□ 做完\u3000□ 已核对</span></div>';
    var withWork = inner.replace(/(<div class="ptag">[\s\S]*?<\/div>)/, '$1' + work);
    var h = map[pid] || 60;
    var head = '';
    var lpc = '';
    return head + '<section class="prob' + lpc + '" data-pid="' + pid + '">' + withWork + '<div class="blank-space" style="height:' + h + 'mm"></div></section>';
  });

  body = body.replace(/(<h3 class="type">[\s\S]*?<\/h3>\s*<p class="type-note">[\s\S]*?<\/p>)\s*(<section class="prob(?: lp)?" data-pid="([^"]+)">)/g, function(m, head, secOpen, pid){
    var nfg = fill.filter(function(x){ return x === pid; }).length;
    var pre = '';
    for (var gi=0; gi<nfg; gi++) pre += '<div class="fillerpage"><span class="filler-label">草稿</span></div>';
    used[pid] = true;
    return pre + '<div class="grp">' + head + '</div>' + secOpen.replace('prob lp', 'prob');
  });

  Object.keys(fill.reduce(function(acc,x){acc[x]=1;return acc;},{})).forEach(function(pid){
    if (used[pid]) return;
    var n = fill.filter(function(x){ return x === pid; }).length;
    var pre = '';
    for (var i2=0;i2<n;i2++) pre += '<div class="fillerpage"><span class="filler-label">草稿</span></div>';
    body = body.replace('<section class="prob" data-pid="' + pid + '">', pre + '<section class="prob" data-pid="' + pid + '">');
  });

  body = body.replace(/(<section class="prob" data-pid="([^"]+)">[\s\S]*?<\/section>)/g, function(m, sec, pid){
    return LONG[pid] ? (m + '<div class="cont-break"></div><div class="cont-head"><span class="pid">' + pid + '</span> 作答（续）　用时 ______ 分　□ 已核对</div><div class="blank-space" style="height:200mm"></div>') : m;
  });

  Object.keys(toc).forEach(function(k){
    body = body.replace(new RegExp('(<span class="pg" data-t="' + k + '">)([^<]*)(</span>)'), '$1' + toc[k] + '$3');
    body = body.replace(new RegExp('(<span class="pg" data-b="' + k + '">)([^<]*)(</span>)'), '$1' + toc[k] + '$3');
  });


  body = body.replace('<table style="font-size:8.6pt; width:100%">', '<table class="appendix">');
  toPdf('CS6382_习题汇编_习题册_打印版_v1', HEAD('CS6382 期末习题册 · 打印手写版', PRINT_CSS, 'print') + renderMath(body) + '</body></html>');
}

module.exports = { build, buildPrint, renderMath };
if (require.main === module) {
  build({ out:'CS6382_习题汇编_题目册_v1', title:'CS6382 期末习题汇编 · 题目册',
          fragments: fs.readdirSync(HERE).filter(f=>/^_q\d+\.html$/.test(f)).sort() });
  build({ out:'CS6382_习题汇编_答案册_v1', title:'CS6382 期末习题汇编 · 答案册',
          fragments: fs.readdirSync(HERE).filter(f=>/^_a\d+\.html$/.test(f)).sort() });
  buildPrint();
}