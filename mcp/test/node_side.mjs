// Reads [{name, svgs, layout}] as JSON on stdin and prints {name: {ok}|{err}} using the Node
// converter, with the same numbered ids parity.py gives Chrome.
import { converter, bundleFor, MIME } from '../src/convert.js';

const cases = JSON.parse(await new Promise((ok) => { let s = ''; process.stdin.on('data', (d) => (s += d)).on('end', () => ok(s)); }));
const c = converter();
let n = 0;
c._setIdSource(() => 'ga' + (++n).toString(16).padStart(10, '0'));
const out = {};
for (const k of cases) {
  n = 0;
  try { out[k.name] = { ok: bundleFor(k.svgs, k.layout)[MIME] }; }
  catch (e) { out[k.name] = { err: e.constructor.name + ': ' + String(e.message).slice(0, 160) }; }
}
process.stdout.write(JSON.stringify(out));
