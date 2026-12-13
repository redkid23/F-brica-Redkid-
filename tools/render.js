// Fábrica RedKid — renderiza una receta a video vertical 1080x1920
//   node tools/render.js recipes/arepa-pepiada.json            -> out/arepa-pepiada.mp4
//   node tools/render.js recipes/arepa-pepiada.json --preview  -> out/arepa-pepiada_preview.jpg (hoja de fotogramas)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn, spawnSync } = require('child_process');
const ROOT = path.resolve(__dirname, '..'), FPS = 30;
const recipeFile = path.resolve(process.argv[2] || ''), preview = process.argv.includes('--preview');
if (!fs.existsSync(recipeFile)) { console.error('Uso: node tools/render.js recipes/<receta>.json [--preview]'); process.exit(1); }
const recipe = JSON.parse(fs.readFileSync(recipeFile, 'utf8'));
const OUT = path.join(ROOT, 'out'); fs.mkdirSync(OUT, { recursive: true });
const fonts = { 'Lilita One': 'LilitaOne', 'Anton': 'Anton' };
for (const k in fonts) fonts[k] = fs.readFileSync(path.join(ROOT, 'engine/fonts', fonts[k] + '.woff2')).toString('base64');
const run = (cmd, args) => { const r = spawnSync(cmd, args, { stdio: 'inherit' }); if (r.status !== 0) { console.error(cmd + ' falló'); process.exit(1); } };

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('pageerror', e => { console.error('Error en el motor:', e.message); process.exit(1); });
  await page.goto('file://' + path.join(ROOT, 'engine/index.html'));
  const events = await page.evaluate(([r, f]) => window.init(r, f), [recipe, fonts]);
  const grab = t => page.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', 0.93).split(',')[1]; }, t);
  const slug = recipe.slug;
  if (preview) {
    const ts = [];
    for (const s of events.scenes) { if (s.type === 'step') ts.push(s.start + s.dur * .3, s.start + s.dur * .75); else ts.push(s.start + s.dur * .7); }
    const files = [];
    for (const [i, t] of ts.entries()) { const f = path.join(OUT, `.pv_${i}.jpg`); fs.writeFileSync(f, Buffer.from(await grab(t), 'base64')); files.push(f); }
    const cols = 6, args = ['-y', '-v', 'error', ...files.flatMap(f => ['-i', f]), '-filter_complex',
      files.map((_, i) => `[${i}]scale=270:-1[v${i}]`).join(';') + ';' + files.map((_, i) => `[v${i}]`).join('') +
      `xstack=inputs=${files.length}:fill=black:layout=` + files.map((_, i) => `${(i % cols) * 270}_${Math.floor(i / cols) * 480}`).join('|'), path.join(OUT, `${slug}_preview.jpg`)];
    run('ffmpeg', args); files.forEach(f => fs.unlinkSync(f));
    console.log('Vista previa:', path.join(OUT, `${slug}_preview.jpg`), '| tiempos:', ts.map(x => x.toFixed(1)).join(', '));
  } else {
    const silent = path.join(OUT, `.${slug}_silent.mp4`), wav = path.join(OUT, `.${slug}.wav`), ev = path.join(OUT, `.${slug}_events.json`);
    const n = Math.round(events.total * FPS);
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', String(FPS), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < n; i++) {
      const buf = Buffer.from(await grab(i / FPS), 'base64');
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 300 === 0) console.log(`fotograma ${i}/${n}`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
    fs.writeFileSync(ev, JSON.stringify(events));
    const audioArgs = [path.join(__dirname, 'audio.py'), ev, wav];
    const voiceWav = path.join(OUT, `.${slug}_voz.wav`);
    if (recipe.voz && !process.argv.includes('--sin-voz')) {
      const r = spawnSync('python3', [path.join(__dirname, 'voz.py'), recipeFile, ev, voiceWav], { stdio: 'inherit' });
      if (r.status === 0) audioArgs.push(voiceWav); else console.log('Aviso: sin voz (ejecuta bash tools/instalar_voz.sh)');
    }
    run('python3', audioArgs);
    const final = path.join(OUT, `${slug}.mp4`);
    run('ffmpeg', ['-y', '-v', 'error', '-i', silent, '-i', wav, '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', '-movflags', '+faststart', final]);
    [silent, wav, ev, voiceWav].forEach(f => fs.existsSync(f) && fs.unlinkSync(f));
    console.log(`Listo: ${final} (${events.total.toFixed(1)} s)`);
  }
  await browser.close();
})();
