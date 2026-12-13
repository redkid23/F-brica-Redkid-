// node engine3d/render3d.js proto.html --frames 0.5,2,4,5.5 out.jpg   |   --video 6 out.mp4
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path'), { spawn, spawnSync } = require('child_process');
const ROOT = __dirname, [page_, mode, arg, outFile] = process.argv.slice(2);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
srv.listen(0, async () => {
  const port = srv.address().port, b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  if (process.env.TIEMPOS) await p.addInitScript(`window.TIEMPOS = ${fs.readFileSync(process.env.TIEMPOS, 'utf8')};`);
  p.on('pageerror', e => { console.error('ERR', e.message); process.exit(1); }); p.on('console', m => { if (m.type() === 'error') console.error('console:', m.text()); });
  await p.goto(`http://127.0.0.1:${port}/${page_}`); await p.waitForFunction(() => window.ready === true, null, { timeout: 120000 });
  await p.evaluate(async () => { await document.fonts.load('128px Anton'); await document.fonts.load('600 40px Inter'); });
  const grab = t => p.evaluate(t => { render(t); return document.getElementById('out').toDataURL('image/jpeg', .92).split(',')[1]; }, t);
  const t0 = Date.now();
  if (mode === '--frames') {
    const ts = arg.split(',').map(Number), files = [];
    for (const [i, t] of ts.entries()) { const f = `/tmp/claude-0/s/285222637169/scratchpad/f3d_${i}.jpg`; fs.writeFileSync(f, Buffer.from(await grab(t), 'base64')); files.push(f); }
    spawnSync('ffmpeg', ['-y', '-v', 'error', ...files.flatMap(f => ['-i', f]), '-filter_complex', files.map((_, i) => `[${i}]scale=360:-1[v${i}]`).join(';') + ';' + files.map((_, i) => `[v${i}]`).join('') + `hstack=inputs=${files.length}`, outFile], { stdio: 'inherit' });
  } else {
    const dur = Number(arg), n = Math.round(dur * 30);
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', outFile], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < n; i++) { const buf = Buffer.from(await grab(i / 30), 'base64'); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 60 === 0) console.log(`fotograma ${i}/${n}`); }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  console.log('segundos:', ((Date.now() - t0) / 1000).toFixed(1)); await b.close(); srv.close();
});
