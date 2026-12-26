// Снимки арен без интерфейса для карточек выбора -> Smash Arena/art/photos/arenas.jpg (4×3 по 384×224, порядок в src/data/gen/views.lua).
//   node tools/photos.js <папка отладочной сборки> <папка для кадров>
const { spawnSync } = require('child_process');
const path = require('path');
const [bundle, out] = process.argv.slice(2);
if (!out) { console.error('node tools/photos.js <bundle> <out>'); process.exit(2); }
const ARENAS = ['training', 'forest', 'crypt', 'dragon', 'frost', 'pirates', 'factory', 'candy', 'desert', 'storm', 'space', 'neon'];
const DECKS = { training: ['paladin berserker archer monk', 'boxer cook thief tank'], forest: ['druid beekeeper hunter paladin', 'slime witch bomber minotaur'], crypt: ['paladin phoenix archer monk', 'necromancer reaper vampire wraith'], dragon: ['ice_mage tank shaman king', 'dragon pyro minotaur golem'],
  frost: ['viking ice_mage hunter berserker', 'robot vampire ninja tank'], pirates: ['pirate cook engineer boxer', 'golem samurai cactus slime'], factory: ['engineer robot bomber king', 'magnet thief minotaur boxer'], candy: ['jester cook king witch', 'slime bomber druid dragon'],
  desert: ['cactus samurai hunter phoenix', 'pirate chrono beekeeper ninja'], storm: ['shaman viking phoenix paladin', 'dragon wraith chrono robot'], space: ['chrono robot jester ice_mage', 'magnet slime reaper dragon'], neon: ['ninja jester robot phoenix', 'pyro boxer vampire engineer'] };
const lua = s => `js:(window.__cmd=window.__cmd||[]).push(\`${s}\`)`;
const team = q => '{' + q.split(' ').map(k => `{id=H.by_key.${k}.id,level=7}`).join(',') + '}';
const steps = ['ready', 'until:window.__game&&window.__game.ready,20', 'wait:0.3', lua('P.data.tutorial=3 lessons.stop() menu("home") P.data.settings.auto=true app.photo=true'), 'wait:0.8'];
ARENAS.forEach((a, i) => {
  steps.push(lua(`start({mode="training",arena="${a}",seed=${i * 7 + 3},teams={${team(DECKS[a][0])},${team(DECKS[a][1])}},first=1,skill=0.6,far=1.6})`), 'until:window.__game.arena==`' + a + '`&&!window.__game.curtain,15', 'wait:1.5', `shot:${a}_1`, 'wait:1.1', `shot:${a}_2`, 'wait:0.7', `shot:${a}_3`);
});
const r = spawnSync(process.execPath, [path.join(__dirname, 'web_smoke.js'), bundle, out, '--size=1152x672', '--platform=1', '--steps=' + steps.join(';')], { encoding: 'utf8', maxBuffer: 1 << 26 });
console.log(r.stdout.split('\n').filter(l => /err|fail|ошиб/.test(l)).join('\n'));
const at = a => path.join(out, `${a}_${a === 'training' ? 2 : 1}_1152x672.png`);
const sheet = path.join(__dirname, '..', 'Smash Arena', 'art', 'photos', 'arenas.jpg');
const f = ARENAS.map((_, i) => `[${i}]crop=1080:630:36:21,scale=384:224:flags=lanczos,eq=saturation=1.08[v${i}]`).join(';') + ';' + ARENAS.map((_, i) => `[v${i}]`).join('') + `xstack=inputs=12:layout=${ARENAS.map((_, i) => `${i % 4 * 384}_${Math.floor(i / 4) * 224}`).join('|')}`;
const m = spawnSync('ffmpeg', ['-v', 'error', '-y', ...ARENAS.flatMap(a => ['-i', at(a)]), '-filter_complex', f, '-frames:v', '1', '-q:v', '8', sheet], { encoding: 'utf8' });
console.log(m.status === 0 ? 'готово: ' + sheet : m.stderr);
