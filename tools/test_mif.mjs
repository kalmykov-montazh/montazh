// 28.12.2026: игра «Правда или миф»: счёт верный, старые и битые кнопки не ломают, кнопки влезают в 64 байта, у каждой шпаргалки есть обе версии
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import assert from 'assert';
const S = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'sait'), D = fs.mkdtempSync('/tmp/mif-');
fs.writeFileSync(D + '/package.json', '{"type":"module"}'); for (const f of ['mif.js', 'schet.js']) fs.copyFileSync(S + '/_kg/' + f, D + '/' + f);
const M = await import(D + '/mif.js'), hook = fs.readFileSync(S + '/functions/tg/webhook.js', 'utf8');
for (const UA of ['', '1']) for (const plan of ['vse', 'nichego', 'odna']) {
  let out = []; const keys = [], db = { prepare: () => ({ bind: (...a) => (a.length === 3 && keys.push(a[0]), 0) }), batch: async () => 0 };
  const c = { tg: async (e, m, b) => out.push(b), env: { UA, STAT_DB: db }, chat: 1 };
  await M.mifStep(c, 'mf');
  for (let i = 0; i < M.Q.length; i++) {
    const k = out.at(-1).reply_markup.inline_keyboard[0]; for (const b of k) assert(Buffer.byteLength(b.callback_data) <= 64);
    const ok = plan === 'vse' || (plan === 'odna' && i === 0), y = ok ? M.Q[i].da : !M.Q[i].da; out = [];
    await M.mifStep(c, k[y ? 0 : 1].callback_data); assert.equal(out.length, 2); assert(out[0].text.startsWith(ok ? '✅' : '❌')); assert(out[0].text.includes(M.Q[i][UA ? 'ua' : 'ru'][1]));
  }
  const f = out[1], n = { vse: null, nichego: 0, odna: 1 }[plan]; if (n !== null) assert(f.text.includes(` ${n} `), f.text);
  assert(f.reply_markup.inline_keyboard.flat().some(b => /zayavka/.test(b.url || ''))); assert(f.reply_markup.inline_keyboard.length <= 5);
  assert(keys.includes('clk:mif-start') && keys.includes('clk:mif-fin'));
}
for (const bad of ['mf:0:1:y:', 'mf:1:9:y:', 'mf:x', 'mf:1:0:z:']) { const out = []; await M.mifStep({ tg: async (e, m, b) => out.push(b), env: {}, chat: 1 }, bad); assert.equal(out.length, 2, bad); }
for (const q of M.Q) for (const k of [q.g, q.g + 'ua']) assert(new RegExp(`\\n  ${k}:\\s`).test(hook), 'нет шпаргалки ' + k);
console.log('ИГРА В ПОРЯДКЕ');
