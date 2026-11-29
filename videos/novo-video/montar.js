// Renderiza pagina.html quadro a quadro (tempo exato por quadro) e entrega ao ffmpeg.
// uso: node montar.js INI FIM saida.mp4        |   node montar.js --quadros t1 t2 ...  (prévias .jpg)
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path');
const PREV = '/tmp/claude-0/-home-user-Novo/94a4c3e8-2639-5ba7-8b26-7b1b2821f111/scratchpad';
(async () => {
  const br = await chromium.launch();
  const pg = await br.newPage({ viewport: { width: 1920, height: 1080 } });
  await pg.goto('file://' + path.resolve(process.env.PAGINA || path.join(__dirname, 'pagina.html')));
  await pg.evaluate(() => document.fonts.ready); await pg.evaluate(() => window.prepara());
  if (process.argv[2] === '--quadros') {
    for (const t of process.argv.slice(3)) {
      await pg.evaluate(t => window.render(t), +t);
      await pg.screenshot({ path: `${PREV}/d_${t}.jpg`, type: 'jpeg', quality: 80 });
    }
    await br.close(); return;
  }
  const [ini, fim, saida] = [+process.argv[2], +process.argv[3], process.argv[4]]; const FPS = 30;
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', saida], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let n = Math.round(ini * FPS); n < Math.round(fim * FPS); n++) {
    await pg.evaluate(t => window.render(t), n / FPS);
    const buf = await pg.screenshot({ type: 'jpeg', quality: 90 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (n % 300 === 0) console.log((n / FPS).toFixed(0) + 's');
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await br.close();
})();
