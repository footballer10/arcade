// Developer portal (admin.html): who played what and when, and gifts. Reads the owner's Firebase Realtime Database
// over REST with the owner's email/password sign-in; the database rules (tools/firebase-rules.json) let only that
// account read everything or send gifts.
import { CLOUD } from './cloud-config.js';
import { HATS, HAT_LABELS } from './avatar.js';
import { NAME_FX, DANCES } from './profile.js';
import { PALETTE, css } from './palette.js';
import { GAME_MAP } from '../games/registry.js';

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const KEY = 'partyhub.admin.v1';
const GNAME = Object.fromEntries(Object.values(GAME_MAP).map((g) => [g.id, g.name]));
let auth = null, data = { players: {}, plays: {}, gifts: {} }, focus = null;
try { auth = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch { /* */ }

async function post(url, body, form) {
  const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': form ? 'application/x-www-form-urlencoded' : 'application/json' }, body: form ? new URLSearchParams(body) : JSON.stringify(body) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error?.message || 'error ' + r.status);
  return j;
}
async function token() {
  if (auth?.token && auth.exp > Date.now() + 60000) return auth.token;
  const r = await post(`https://securetoken.googleapis.com/v1/token?key=${CLOUD.apiKey}`, { grant_type: 'refresh_token', refresh_token: auth.refresh }, true);
  auth = { ...auth, token: r.id_token, refresh: r.refresh_token, exp: Date.now() + r.expires_in * 1000 };
  localStorage.setItem(KEY, JSON.stringify(auth)); return auth.token;
}
async function db(method, path, body) {
  const r = await fetch(`${CLOUD.databaseURL.replace(/\/$/, '')}/${path}.json?auth=${await token()}`, { method, body: body === undefined ? undefined : JSON.stringify(body) });
  if (r.status === 401 || r.status === 403) throw Object.assign(new Error('denied'), { denied: true });
  if (!r.ok) throw new Error('database error ' + r.status);
  return r.json();
}

const ago = (t) => { const s = (Date.now() - t) / 1000; return s < 90 ? 'just now' : s < 3600 ? `${Math.round(s / 60)} min ago` : s < 86400 ? `${Math.round(s / 3600)} h ago` : `${Math.round(s / 86400)} d ago`; };
const when = (t) => new Date(t).toLocaleString([], { weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
const ord = (n) => n + (n % 10 === 1 && n % 100 !== 11 ? 'st' : n % 10 === 2 && n % 100 !== 12 ? 'nd' : n % 10 === 3 && n % 100 !== 13 ? 'rd' : 'th');
const pname = (uid) => data.players[uid]?.name || uid.slice(0, 6);
const dot = (uid) => { const c = data.players[uid]?.color; return `<span class="dot" style="background:${Number.isInteger(c) && PALETTE[c] ? css(c) : '#888'}"></span>`; };

function show(view) { for (const v of ['setup', 'login', 'dash']) $(v).classList.toggle('hidden', v !== view); for (const b of ['refresh', 'signout']) $(b).classList.toggle('hidden', view !== 'dash'); }

async function load() {
  $('updated').textContent = 'loading…';
  try {
    const [players, plays, gifts] = await Promise.all([db('GET', 'players'), db('GET', 'plays'), db('GET', 'gifts')]);
    data = { players: players || {}, plays: plays || {}, gifts: gifts || {} };
  } catch (e) {
    if (e.denied) { show('login'); $('loginMsg').innerHTML = `Signed in, but the database rules don't name this account as the owner yet. In tools/firebase-rules.json replace <code>OWNER_UID</code> with <code>${esc(auth.uid)}</code> (both places) and publish the rules in the Firebase console (Realtime Database → Rules).`; return; }
    $('updated').textContent = e.message; return;
  }
  $('updated').textContent = 'updated ' + new Date().toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  render();
}
function allPlays() {
  const out = [];
  for (const [uid, rows] of Object.entries(data.plays)) for (const r of Object.values(rows || {})) out.push({ uid, ...r });
  return out.sort((a, b) => b.t - a.t);
}
function render() {
  const plays = allPlays(), now = Date.now(), day = 864e5;
  const active = (ms) => new Set(plays.filter((p) => now - p.t < ms).map((p) => p.uid)).size;
  const kp = [[Object.keys(data.players).length, 'players ever'], [active(day), 'played today'], [active(7 * day), 'played this week'],
    [plays.filter((p) => now - p.t < day).length, 'games today'], [plays.length, 'games logged'],
    [Object.values(data.players).filter((p) => now - (p.seen || 0) < 10 * 60e3).length, 'online (10 min)']];
  $('kpis').innerHTML = kp.map(([n, l]) => `<div class="kpi"><b>${n}</b><small>${l}</small></div>`).join('');
  const by = {}; for (const p of plays) by[p.game] = (by[p.game] || 0) + 1;
  $('byGame').textContent = 'Most played: ' + (Object.entries(by).sort((a, b) => b[1] - a[1]).map(([g, n]) => `${GNAME[g] || g} ${n}`).join(' · ') || '—');

  const q = $('search').value.trim().toLowerCase();
  const list = Object.entries(data.players).filter(([, p]) => !q || (p.name || '').toLowerCase().includes(q)).sort((a, b) => (b[1].seen || 0) - (a[1].seen || 0));
  $('players').innerHTML = list.map(([uid, p]) => `<tr data-uid="${uid}" class="${uid === focus ? 'sel' : ''}"><td>${dot(uid)}${esc(p.name)}</td>
    <td class="${now - (p.seen || 0) < 10 * 60e3 ? 'online' : ''}" title="${p.seen ? when(p.seen) : ''}">${p.seen ? ago(p.seen) : '—'}${p.party ? ` <span class="muted">· ${esc(p.party)}</span>` : ''}</td>
    <td>${p.games ?? 0}</td><td>${p.wins ?? 0}</td><td>${p.trophies ?? 0}</td></tr>`).join('') || '<tr><td colspan="5" class="muted">No players yet.</td></tr>';

  const rows = (focus ? plays.filter((p) => p.uid === focus) : plays).slice(0, 300);
  $('feedHead').textContent = focus ? `${pname(focus)}'s games` : 'Recent games';
  $('feedAll').classList.toggle('hidden', !focus);
  $('feed').innerHTML = rows.map((p) => `<tr data-uid="${p.uid}"><td title="${when(p.t)}">${when(p.t)}</td><td>${dot(p.uid)}${esc(pname(p.uid))}</td><td>${esc(GNAME[p.game] || p.game)}${p.early ? ' <span class="muted">(ended early)</span>' : ''}</td>
    <td>${p.place ? ord(p.place) : '—'}${p.of ? `<span class="muted"> of ${p.of}</span>` : ''}</td><td>+${p.trophies || 0}</td><td class="muted">${esc((p.with || []).join(', '))}</td><td class="muted">${esc(p.party || '')}</td></tr>`).join('') || '<tr><td colspan="7" class="muted">No games yet.</td></tr>';

  const sel = $('giftTo').value;
  $('giftTo').innerHTML = `<option value="*">Everyone (${Object.keys(data.players).length} players)</option>` + Object.entries(data.players).sort((a, b) => (a[1].name || '').localeCompare(b[1].name || '')).map(([uid, p]) => `<option value="${uid}">${esc(p.name)} · ${uid.slice(0, 6)}</option>`).join('');
  $('giftTo').value = focus || (sel && [...$('giftTo').options].some((o) => o.value === sel) ? sel : '*');
  renderPending();
}
const GIFT_LABEL = (g) => g.kind === 'trophies' ? `${g.value} trophies` : g.kind === 'hat' ? `${HAT_LABELS[g.value] || g.value} hat` : g.kind === 'fx' ? `${g.value} name style` : g.kind === 'dance' ? `${g.value} dance` : `title “${g.value}”`;
function renderPending() {
  const pend = [];
  for (const [uid, gs] of Object.entries(data.gifts)) for (const [id, g] of Object.entries(gs || {})) if (!focus || uid === focus) pend.push(`<div>⏳ ${esc(GIFT_LABEL(g))} → ${esc(pname(uid))} <button class="ph-btn small" data-cancel="${uid}/${id}" style="padding:0 8px">✕</button></div>`);
  $('pending').innerHTML = pend.length ? `<p>Waiting to be collected (players collect gifts the next time they open the arcade):</p>${pend.join('')}` : '';
}
function giftValueInput() {
  const k = $('giftKind').value;
  const opts = k === 'hat' ? HATS.map((h) => [h, HAT_LABELS[h]]) : k === 'fx' ? NAME_FX.filter((f) => f.id).map((f) => [f.id, f.label]) : k === 'dance' ? DANCES.map((d) => [d.id, d.label]) : null;
  $('giftValWrap').innerHTML = opts ? `<select id="giftVal" style="width:100%">${opts.map(([v, l]) => `<option value="${v}">${esc(l)}</option>`).join('')}</select>`
    : k === 'trophies' ? '<input id="giftVal" type="number" min="1" max="1000" value="25" style="width:100%">'
    : '<input id="giftVal" maxlength="24" placeholder="title text" style="width:100%" required>';
}

$('giftKind').onchange = giftValueInput; giftValueInput();
$('giftForm').onsubmit = async (e) => {
  e.preventDefault();
  const kind = $('giftKind').value, raw = $('giftVal').value.trim();
  const value = kind === 'trophies' ? Math.max(1, Math.min(1000, raw | 0)) : raw.replace(/[<>]/g, '');
  if (!value) return;
  const to = $('giftTo').value, uids = to === '*' ? Object.keys(data.players) : [to];
  if (to === '*' && !confirm(`Send ${GIFT_LABEL({ kind, value })} to all ${uids.length} players?`)) return;
  $('giftMsg').textContent = 'Sending…';
  try {
    const gift = { kind, value, note: $('giftNote').value.trim().slice(0, 60), t: Date.now() };
    await Promise.all(uids.map((u) => db('POST', `gifts/${u}`, gift)));
    $('giftMsg').textContent = `🎁 Sent ${GIFT_LABEL(gift)} to ${to === '*' ? uids.length + ' players' : pname(to)}.`;
    $('giftNote').value = '';
    data.gifts = (await db('GET', 'gifts')) || {}; renderPending();
  } catch (err) { $('giftMsg').innerHTML = `<span class="bad">Could not send: ${esc(err.message)}</span>`; }
};
$('pending').onclick = async (e) => {
  const b = e.target.closest('[data-cancel]'); if (!b) return;
  await db('DELETE', `gifts/${b.dataset.cancel}`).catch(() => null);
  data.gifts = (await db('GET', 'gifts').catch(() => data.gifts)) || {}; renderPending();
};
$('players').onclick = (e) => { const r = e.target.closest('[data-uid]'); if (!r) return; focus = focus === r.dataset.uid ? null : r.dataset.uid; render(); };
$('feed').onclick = (e) => { const r = e.target.closest('[data-uid]'); if (!r) return; focus = r.dataset.uid; render(); };
$('feedAll').onclick = () => { focus = null; render(); };
$('search').oninput = render;
$('refresh').onclick = load;
$('signout').onclick = () => { localStorage.removeItem(KEY); auth = null; $('who').textContent = ''; show('login'); };
$('loginForm').onsubmit = async (e) => {
  e.preventDefault(); $('loginMsg').textContent = 'Signing in…';
  try {
    const r = await post(`https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=${CLOUD.apiKey}`, { email: $('email').value, password: $('pass').value, returnSecureToken: true });
    auth = { uid: r.localId, email: r.email, token: r.idToken, refresh: r.refreshToken, exp: Date.now() + r.expiresIn * 1000 };
    localStorage.setItem(KEY, JSON.stringify(auth)); $('pass').value = ''; $('loginMsg').textContent = '';
    start();
  } catch (err) { $('loginMsg').innerHTML = `<span class="bad">${esc(err.message.replace(/_/g, ' ').toLowerCase())}</span>`; }
};
function start() { $('who').textContent = auth.email || ''; show('dash'); load(); }

if (!CLOUD.apiKey || !CLOUD.databaseURL) show('setup');
else if (auth?.refresh) start();
else show('login');
setInterval(() => { if (!$('dash').classList.contains('hidden') && !document.hidden) load(); }, 60000);
