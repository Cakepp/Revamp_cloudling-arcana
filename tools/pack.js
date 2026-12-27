// node tools/pack.js -> preview/test-game.html : the whole game in one file (code, styles and pictures inside).
const fs = require('fs'), path = require('path'), R = p => path.join(__dirname, '../game', p); const art = {};
(function walk(d) { for (const f of fs.readdirSync(R('assets/' + d))) { const p = d + f; if (fs.statSync(R('assets/' + p)).isDirectory()) walk(p + '/'); else art[p] = 'data:image/png;base64,' + fs.readFileSync(R('assets/' + p)).toString('base64'); } })('');
let h = fs.readFileSync(R('index.html'), 'utf8'); h = h.replace(/<link rel="stylesheet" href="(.*?)">/, (_, p) => '<style>\n' + fs.readFileSync(R(p), 'utf8') + '</style>');
h = h.replace('<script src="js/data.js">', () => '<script>const ART = ' + JSON.stringify(art) + ';</script><script src="js/data.js">').replace(/<script src="(.*?)"><\/script>/g, (_, p) => '<script>\n' + fs.readFileSync(R(p), 'utf8').replace(/<\/script/g, '<\\/script') + '</script>');
const out = path.join(__dirname, '../preview/test-game.html'); fs.mkdirSync(path.dirname(out), {recursive: true}); fs.writeFileSync(out, h); console.log(out, Math.round(h.length / 1024) + ' KB');
