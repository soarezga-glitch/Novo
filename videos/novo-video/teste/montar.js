// Renderiza cena.html quadro a quadro (seek determinístico) e entrega ao ffmpeg.
// uso: node montar.js INI FIM saida.mp4 [escala]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'); const path = require('path');
(async () => {
  const [ini, fim, saida, esc] = [+process.argv[2], +process.argv[3], process.argv[4], +(process.argv[5] || 1)];
  const FPS = 30, W = Math.round(1920 * esc), H = Math.round(1080 * esc);
  const segs = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'audio', 'transcricao.json')));
  const palavras = segs.flatMap(s => s.words.map(w => ({ w: w.w.trim(), s: w.s, e: w.e })));
  const br = await chromium.launch();
  const pg = await br.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: esc });
  await pg.goto('file://' + path.join(__dirname, 'cena.html'));
  await pg.evaluate(p => { window.PALAVRAS = p; }, palavras);
  await pg.evaluate(() => document.fonts.ready);
  await pg.evaluate(() => window.prepara());
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-vf', `scale=${W}:${H}`, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', saida], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let n = Math.round(ini * FPS); n < Math.round(fim * FPS); n++) {
    await pg.evaluate(t => window.render(t), n / FPS);
    const buf = await pg.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (n % 150 === 0) console.log((n / FPS).toFixed(1) + 's');
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await br.close();
})();
