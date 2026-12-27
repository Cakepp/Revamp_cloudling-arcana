// Reads the balance numbers out of a running build of the OLD game, so the new game can be compared with them.
//   in the old repo:  QA_OUT=/tmp/old.html bash src/v5.87/rebuild.sh
//   here:             node tools/dump_balance.js /tmp/old.html docs/data/old-balance.json
//   compare only:     node tools/dump_balance.js <build.html> docs/data/old-balance.json --check
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const [src, out, mode] = process.argv.slice(2), b = await chromium.launch(), p = await b.newPage({viewport: {width: 390, height: 844}});
  await p.goto('file://' + path.resolve(src)); await p.waitForFunction(() => window.__E); await p.waitForTimeout(2500);
  const d = await p.evaluate(() => {
    const o = {}; for (const k of ['MAXLV', 'JOBLV', 'JOB', 'SK', 'MT', 'MCF', 'JALIAS', 'SZ', 'BEAT', 'CARD']) o[k] = JSON.parse(JSON.stringify(__E(k), (k, v) => typeof v === 'string' && v.startsWith('data:') ? undefined : v));
    o.EXP_TO_NEXT = Array.from({length: o.MAXLV - 1}, (_, i) => __E('need(' + (i + 1) + ')')); return o;
  });
  await b.close();
  const txt = '{\n' + Object.entries(d).map(([k, v]) => JSON.stringify(k) + ': ' + (v && !Array.isArray(v) && typeof v === 'object'
    ? '{\n' + Object.entries(v).map(([a, c]) => '  ' + JSON.stringify(a) + ': ' + JSON.stringify(c)).join(',\n') + '\n}' : JSON.stringify(v))).join(',\n') + '\n}\n';
  if (mode === '--check') {
    const same = fs.readFileSync(out, 'utf8') === txt, old = JSON.parse(fs.readFileSync(out, 'utf8'));
    if (!same) for (const k in old) for (const a in Object(old[k])) if (JSON.stringify(old[k][a]) !== JSON.stringify(Object(d[k])[a])) console.log('changed:', k, a);
    console.log(same ? 'OK: numbers match the old game' : 'DIFFERENT'); process.exit(same ? 0 : 1);
  }
  fs.writeFileSync(out, txt); console.log('wrote', out, Object.entries(d).map(([k, v]) => k + ':' + (Object.keys(Object(v)).length || v)).join(' '));
})();
