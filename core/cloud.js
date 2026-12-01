// Developer cloud (optional, free Firebase): every player's browser signs in anonymously (no account, nothing to type),
// keeps its player card up to date, logs each game it finishes, and collects gifts the developer sends from admin.html.
// Plain REST (no Firebase SDK). Everything here is best-effort: failures are silent and never touch the party.
import { CLOUD } from './cloud-config.js';
import * as prof from './profile.js';

const KEY = 'partyhub.cloud.v1';
// off for local copies and tests (they would fill the real log) unless ?cloud=1
const local = /^(localhost|127\.0\.0\.1|arcade\.test)$/.test(location.hostname) && !/[?&]cloud=1/.test(location.search);
const on = () => !!(CLOUD.apiKey && CLOUD.databaseURL) && !local && !/[?&]cloud=off/.test(location.search);
let auth = null, pending = null;
try { auth = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch { /* */ }
const saveAuth = () => { try { localStorage.setItem(KEY, JSON.stringify(auth)); } catch { /* */ } };

async function post(url, body, form = false) {
  const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': form ? 'application/x-www-form-urlencoded' : 'application/json' }, body: form ? new URLSearchParams(body) : JSON.stringify(body) });
  if (!r.ok) throw new Error('auth ' + r.status);
  return r.json();
}
// A fresh ID token (anonymous player). Signs up once per browser; refreshes when the hour-long token runs out.
async function token() {
  if (auth?.token && auth.exp > Date.now() + 60000) return auth.token;
  if (pending) return pending;
  pending = (async () => {
    try {
      if (auth?.refresh) {
        const r = await post(`https://securetoken.googleapis.com/v1/token?key=${CLOUD.apiKey}`, { grant_type: 'refresh_token', refresh_token: auth.refresh }, true);
        auth = { uid: r.user_id, token: r.id_token, refresh: r.refresh_token, exp: Date.now() + r.expires_in * 1000 };
      } else {
        const r = await post(`https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=${CLOUD.apiKey}`, { returnSecureToken: true });
        auth = { uid: r.localId, token: r.idToken, refresh: r.refreshToken, exp: Date.now() + r.expiresIn * 1000 };
      }
      saveAuth(); return auth.token;
    } finally { pending = null; }
  })();
  return pending;
}
async function db(method, path, body) {
  const t = await token();
  const r = await fetch(`${CLOUD.databaseURL.replace(/\/$/, '')}/${path}.json?auth=${t}`, { method, body: body === undefined ? undefined : JSON.stringify(body) });
  if (!r.ok) throw new Error('db ' + r.status);
  return r.json();
}
const quiet = (p) => p.catch(() => null);

// The player card the developer sees: name, looks, lifetime totals, last seen.
export function seen(look, party = '') {
  if (!on()) return;
  const st = prof.stats();
  quiet(token().then(() => db('PATCH', `players/${auth.uid}`, {
    name: look.name, color: look.color, hat: look.hat, seen: Date.now(), party,
    trophies: st.trophies, games: st.games, wins: st.wins,
  })));
}
// One finished game, from this player's point of view.
export function logPlay(row) {
  if (!on()) return;
  quiet(token().then(() => db('POST', `plays/${auth.uid}`, { ...row, t: Date.now() })));
}
// Collect gifts: apply each to the profile, then delete it. Calls back with descriptions of what arrived.
export async function claimGifts(onGift) {
  if (!on()) return;
  try {
    await token();
    const gifts = await db('GET', `gifts/${auth.uid}`) || {};
    for (const [id, g] of Object.entries(gifts)) {
      await db('DELETE', `gifts/${auth.uid}/${id}`);   // delete first: a gift can never be collected twice
      const what = prof.grant(g.kind, g.value);
      if (what) onGift(what, g.note || '');
    }
  } catch { /* offline / not set up */ }
}
export const enabled = on;
