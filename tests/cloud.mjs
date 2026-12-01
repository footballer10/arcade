// Developer portal (admin.html + core/cloud.js) against a fake Firebase (auth + Realtime Database REST, with the
// ownership rules of tools/firebase-rules.json): players log games, the owner sees them and sends a gift that arrives.
import { startStatic, startPeer, startRelay, RELAY, launch, openPage, waitFor, check, createParty } from './harness.mjs';
const srv = await startStatic(8080); await startPeer(9000); await startRelay(9002);
const { browser, context } = await launch();
const DBURL = 'https://fake-rtdb.test', OWNER = 'owner-uid';
const DB = {}, tokens = {}; let n = 0;
const get = (path) => path.reduce((o, k) => (o == null ? o : o[k]), DB);
const set = (path, v) => { let o = DB; path.slice(0, -1).forEach((k) => { o = o[k] ||= {}; }); if (v === null) delete o[path.at(-1)]; else o[path.at(-1)] = v; };
const allowed = (uid, method, p) => uid === OWNER || (method === 'GET' ? p[0] === 'gifts' && p[1] === uid
  : (p[0] === 'players' && p[1] === uid) || (p[0] === 'plays' && p[1] === uid && method === 'POST') || (p[0] === 'gifts' && p[1] === uid && method === 'DELETE'));
async function fake(ctx) {
  await ctx.route('**/core/cloud-config.js', (r) => r.fulfill({ status: 200, contentType: 'text/javascript', body: `export const CLOUD = { apiKey: 'k', databaseURL: '${DBURL}' };` }));
  await ctx.route('https://identitytoolkit.googleapis.com/**', (r) => {
    const anon = r.request().url().includes('signUp'), body = JSON.parse(r.request().postData() || '{}');
    if (!anon && body.password !== 'pw') return r.fulfill({ status: 400, contentType: 'application/json', body: JSON.stringify({ error: { message: 'INVALID_PASSWORD' } }) });
    const uid = anon ? 'anon' + ++n : OWNER, t = 'tok' + ++n; tokens[t] = uid;
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ localId: uid, idToken: t, refreshToken: 'r' + t, expiresIn: '3600', email: body.email }) });
  });
  await ctx.route(DBURL + '/**', (r) => {
    const u = new URL(r.request().url()), uid = tokens[u.searchParams.get('auth')], m = r.request().method();
    const p = u.pathname.replace(/\.json$/, '').split('/').filter(Boolean);
    if (!uid || !allowed(uid, m, p)) return r.fulfill({ status: 401, contentType: 'application/json', body: '{"error":"Permission denied"}' });
    const body = r.request().postData() ? JSON.parse(r.request().postData()) : null;
    let out = null;
    if (m === 'GET') out = get(p) ?? null;
    else if (m === 'PATCH') { set(p, { ...(get(p) || {}), ...body }); out = body; }
    else if (m === 'POST') { const id = 'id' + ++n; set([...p, id], body); out = { name: id }; }
    else if (m === 'DELETE') set(p, null);
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(out) });
  });
}
const base = `http://127.0.0.1:8080/index.html?dev=1&cloud=1&peer=127.0.0.1:9000${RELAY}&testfps=4`;
const pctx = await context(); await fake(pctx);
const A = await openPage(pctx, base, 'A');
const actx = await context(); await fake(actx);
let D;
try {
  await createParty(A, 'Luke');
  await A.evaluate(() => window.__hub.act({ type: 'bot+' }));
  await A.evaluate(() => { window.__hub.act({ type: 'mode', mode: 'pick' }); window.__hub.act({ type: 'choose', game: 'coingrab' }); window.__hub.act({ type: 'start', force: true }); });
  await waitFor(A, () => window.__hub.screen === 'setup', null, 15000, 'setup'); await A.click('#setupReady');
  await waitFor(A, () => window.__hub.state.phase === 'playing' && window.__hub.runtime?.started, null, 60000, 'playing');
  await A.evaluate(() => window.__hub.act({ type: 'endGame' }));
  await waitFor(A, () => window.__hub.screen === 'results', null, 15000, 'results');
  await waitFor(A, () => !!JSON.parse(localStorage.getItem('partyhub.cloud.v1') || 'null')?.uid, null, 8000, 'signed in anonymously');
  const uid = await A.evaluate(() => JSON.parse(localStorage.getItem('partyhub.cloud.v1')).uid);
  for (let i = 0; i < 40 && !DB.plays?.[uid]; i++) await new Promise((r) => setTimeout(r, 200));
  check(DB.players?.[uid]?.name === 'Luke' && DB.players[uid].games === 1, 'player card saved (name, lifetime games)');
  const play = Object.values(DB.plays?.[uid] || {})[0];
  check(play?.game === 'coingrab' && play.place >= 1 && play.with?.length === 1 && play.party, `game logged: ${JSON.stringify(play)}`);

  D = await openPage(actx, 'http://127.0.0.1:8080/admin.html', 'D');
  await D.fill('#email', 'me@x.test'); await D.fill('#pass', 'wrong'); await D.click('#loginForm button');
  await waitFor(D, () => /invalid/.test(document.getElementById('loginMsg').textContent), null, 5000, 'wrong password rejected');
  check(true, 'wrong password is rejected');
  await D.fill('#pass', 'pw'); await D.click('#loginForm button');
  await waitFor(D, () => document.querySelectorAll('#players tr[data-uid]').length === 1 && document.querySelectorAll('#feed tr[data-uid]').length === 1, null, 8000, 'dashboard');
  check(/Luke/.test(await D.textContent('#players')) && /Coin Grab/.test(await D.textContent('#feed')), 'admin sees the player and the game they played');
  await D.selectOption('#giftKind', 'hat'); await D.selectOption('#giftVal', 'halo'); await D.selectOption('#giftTo', uid);
  await D.fill('#giftNote', 'thanks for testing'); await D.click('#giftForm button');
  await waitFor(D, () => /Sent/.test(document.getElementById('giftMsg').textContent), null, 5000, 'gift sent');
  check(Object.keys(DB.gifts?.[uid] || {}).length === 1, 'gift stored for that player');
  if (process.env.SHOT) { await D.setViewportSize({ width: 1280, height: 800 }); await D.screenshot({ path: process.env.SHOT, fullPage: true }); }

  check(!(await A.evaluate(() => import('/core/profile.js').then((m) => m.hatUnlocked('halo')))), 'halo still locked before the gift arrives');
  await A.goto(base);
  await waitFor(A, () => [...document.querySelectorAll('.ph-toast')].some((t) => /gave you/.test(t.textContent)), null, 15000, 'gift toast');
  check(await A.evaluate(() => import('/core/profile.js').then((m) => m.hatUnlocked('halo'))), 'gift arrived: halo hat unlocked, with a toast');
  check(!Object.keys(DB.gifts?.[uid] || {}).length, 'collected gift removed (cannot be collected twice)');
  const errs = [...A.errors, ...D.errors].filter((e) => !/WebSocket|ERR_CONNECTION_REFUSED|401|400 \(Bad Request\)/.test(e));
  if (errs.length) console.log(errs.join('\n'));
  check(errs.length === 0, 'no console errors');
  console.log('CLOUD PASSED');
} catch (e) { console.log('CLOUD FAILED', e.message, [...A.errors, ...(D?.errors || [])].join('\n')); process.exitCode = 1; }
await browser.close(); srv.close(); setTimeout(() => process.exit(), 100);
