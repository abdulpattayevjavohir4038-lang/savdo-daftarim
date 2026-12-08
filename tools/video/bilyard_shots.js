// Bilyard hisobchi rolik uchun ekran rasmlari (haqiqiy ilova, namunaviy klub maʼlumotlari bilan)
// node bilyard_shots.js <chiqish papka>   (playwright-core + tizimdagi Chrome)
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require(process.env.PW || 'playwright-core');
const ROOT = path.resolve(__dirname, '../../docs'), OUT = path.resolve(process.argv[2]);
fs.mkdirSync(OUT, { recursive: true });
const MT = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
const srv = http.createServer((q, r) => {
  let p = decodeURIComponent(q.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html';
  fs.readFile(path.join(ROOT, p), (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MT[path.extname(p)] || 'application/octet-stream' }); r.end(d); });
});

function demo() {
  const now = Date.now(), d0 = new Date(); d0.setHours(0, 0, 0, 0); const T = d0.getTime();
  const at = (h, m) => T + (h * 60 + m) * 60000;
  const id = (() => { let i = 0; return () => 'x' + (++i); })();
  const menu = [['🍵', 'Choy (choynak)', 5000], ['☕', 'Qahva', 8000], ['💧', 'Suv 0.5', 4000], ['🥤', 'Coca-Cola 0.5', 9000], ['⚡', 'Energetik', 15000], ['🍫', 'Shokolad', 8000], ['🌻', 'Pista / semechka', 5000], ['🚬', 'Kalyan', 60000]].map(([e, n, p]) => ({ id: id(), emo: e, name: n, price: p }));
  const tables = [['Stol 1', 'Rus', 40000], ['Stol 2', 'Rus', 40000], ['Stol 3', 'Pul (Amerika)', 35000], ['Stol 4', 'Pul (Amerika)', 35000], ['VIP', 'VIP', 60000]].map(([n, t, p]) => ({ id: id(), name: n, type: t, price: p, sess: null }));
  tables[0].sess = { start: now - 47 * 60000 - 12000, pausedMs: 0, pauseAt: null, who: 'Sardor', limit: 60, items: [{ mid: menu[0].id, name: menu[0].name, price: 5000, qty: 1 }, { mid: menu[3].id, name: menu[3].name, price: 9000, qty: 2 }] };
  tables[2].sess = { start: now - 83 * 60000 - 40000, pausedMs: 0, pauseAt: null, who: '', limit: 0, items: [] };
  tables[4].sess = { start: now - 25 * 60000, pausedMs: 0, pauseAt: now - 3 * 60000, who: 'Jasur aka', limit: 0, items: [{ mid: menu[7].id, name: 'Kalyan', price: 60000, qty: 1 }] };
  const hist = [];
  const add = (ti, h1, m1, h2, m2, items, pay, who) => {
    const t = tables[ti], mins = Math.ceil(((h2 * 60 + m2) - (h1 * 60 + m1)) / 5) * 5, ts = Math.round(t.price * mins / 60 / 100) * 100;
    const bs = items.reduce((a, i) => a + i.price * i.qty, 0);
    hist.unshift({ id: id(), kind: 'stol', tid: t.id, tname: t.name, start: at(h1, m1), end: at(h2, m2), mins, price: t.price, timeSum: ts, items, barSum: bs, disc: 0, total: ts + bs, pay, who: who || '', paid: pay !== 'qarz' });
  };
  const it = (k, q) => ({ mid: menu[k].id, name: menu[k].name, price: menu[k].price, qty: q });
  add(0, 10, 5, 11, 20, [it(0, 1)], 'naqd'); add(1, 10, 40, 12, 10, [it(3, 2)], 'karta'); add(2, 11, 0, 12, 0, [], 'naqd');
  add(4, 11, 30, 13, 30, [it(7, 1), it(0, 2)], 'naqd', 'Bekzod'); add(3, 12, 15, 13, 5, [it(2, 2)], 'naqd'); add(0, 12, 0, 13, 40, [it(4, 2)], 'qarz', 'Akmal');
  add(1, 13, 0, 14, 0, [], 'karta');
  return { v: 1, cfg: { name: 'Grand Bilyard', round: 5, minMin: 0 }, tables, menu, hist, exp: [{ id: id(), t: at(9, 30), cat: '🍵 Bar uchun xarid', sum: 180000, note: 'ichimliklar' }] };
}

srv.listen(8766, async () => {
  const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
  const ctx = await b.newContext({ viewport: { width: 390, height: 780 }, deviceScaleFactor: 3, colorScheme: 'light' });
  const pg = await ctx.newPage();
  await pg.route(/telegram\.org/, (r) => r.abort());
  await pg.addInitScript((d) => { if (!sessionStorage.getItem('seeded')) { localStorage.setItem('bilyard_v1', JSON.stringify(d)); sessionStorage.setItem('seeded', '1'); } }, demo());
  const shot = async (n) => { await pg.addStyleTag({ content: '#toast{display:none!important}' }); await pg.waitForTimeout(450); await pg.screenshot({ path: path.join(OUT, n + '.png') }); console.log(n); };
  await pg.goto('http://localhost:8766/ilovalar/'); await pg.waitForTimeout(800); await shot('02');
  await pg.goto('http://localhost:8766/bilyard/'); await pg.waitForTimeout(1200); await shot('01');
  // 03: boshlash oynasi (Stol 2)
  await pg.click('[data-act="start"] >> nth=0'); await pg.fill('#st-who', 'Otabek'); await pg.click('#st-lim [data-m="60"]'); await shot('03');
  await pg.click('#st-go'); await pg.waitForTimeout(600); await pg.evaluate(() => document.getElementById('main').scrollTo(0, 0)); await shot('04');
  // 05: bar
  await pg.click('[data-act="items"] >> nth=0'); await pg.click('.mi >> nth=0'); await pg.click('.mi >> nth=2'); await shot('05');
  await pg.click('#it-ok'); await pg.waitForTimeout(300);
  // 06: hisob (Stol 1)
  await pg.click('[data-act="stop"] >> nth=0'); await shot('06');
  await pg.click('[data-close] >> nth=-1'); await pg.waitForTimeout(200);
  // 07: hisobot
  await pg.click('#bnav [data-go="hisobot"]'); await pg.waitForTimeout(300); await shot('07');
  await pg.evaluate(() => document.getElementById('main').scrollTo(0, 520)); await shot('07b');
  // 08: o'rnatish
  await pg.click('#bnav [data-go="stol"]'); await pg.waitForTimeout(300); await pg.click('[data-act="install"] >> nth=0'); await shot('08');
  await b.close(); srv.close();
});
