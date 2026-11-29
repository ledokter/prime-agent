const { chromium } = require('playwright');
const TL = require('./timeline.json'); const FPS = 30; const N = Math.ceil(TL.total * FPS);
const W = +process.argv[2], NW = +process.argv[3];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + __dirname + '/anim.html'); await p.evaluate(() => document.fonts.ready);
  for (let f = W; f < N; f += NW) {
    await p.evaluate(t => render(t), f / FPS);
    await p.screenshot({ path: `frames/f${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 95 });
  }
  await b.close();
})();
