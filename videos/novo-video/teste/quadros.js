// Tira quadros soltos para conferir: node quadros.js t1 t2 ...
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const segs = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'audio', 'transcricao.json')));
  const palavras = segs.flatMap(s => s.words.map(w => ({ w: w.w.trim(), s: w.s, e: w.e })));
  const br = await chromium.launch(); const pg = await br.newPage({ viewport: { width: 1920, height: 1080 } });
  await pg.goto('file://' + path.join(__dirname, 'cena.html'));
  await pg.evaluate(p => { window.PALAVRAS = p; }, palavras);
  await pg.evaluate(() => document.fonts.ready); await pg.evaluate(() => window.prepara());
  for (const t of process.argv.slice(2)) {
    await pg.evaluate(t => window.render(t), +t);
    await pg.screenshot({ path: `/tmp/claude-0/-home-user-Novo/94a4c3e8-2639-5ba7-8b26-7b1b2821f111/scratchpad/q_${t}.jpg`, type: 'jpeg', quality: 80 });
  }
  await br.close();
})();
