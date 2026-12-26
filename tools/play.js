// Сценарии проверки игры в невидимом браузере (один за другим, снимки и ошибки каждого).
//   node tools/play.js <папка сборки> <папка снимков> [имя сценария ...]
// Без имени идут все, кроме poki: он для сборки python tools/build.py poki --bench.
// Нужна сборка с командами: python tools/build.py bridge --debug или --bench.
const { spawnSync } = require('child_process');
const path = require('path');
const fs = require('fs');

const [bundle, out, ...only] = process.argv.slice(2);
if (!bundle || !out) { console.error('node tools/play.js <bundle> <out> [scenario ...]'); process.exit(2); }

const G = 'window.__game';
const lua = s => `js:(window.__cmd=window.__cmd||[]).push(\`${s}\`)`;
const until = (cond, s = 20) => `until:${cond},${s}`;
const ex = s => `expect:${s}`;
const log = s => `expect:window.__log.indexOf('${s}')>=0`;
const start = [`ready`, until(`${G}&&${G}.ready`), 'wait:0.3'];
const skip = [lua('P.data.tutorial=3 lessons.stop() menu("home")'), 'wait:0.8']; // без обучения
const open = until(`!${G}.curtain`);
const PORT = ['--size=540x960'], WIDE = ['--size=1280x720'], PHONE = ['--size=390x844', '--touch=1', '--dpr=2'], LAND = ['--size=844x390', '--touch=1', '--dpr=2'], FAKE = '--platform=1';
const mine = until(`${G}.mine`, 14);
const ARENAS = ['training', 'forest', 'crypt', 'dragon', 'frost', 'pirates', 'factory', 'candy', 'desert', 'storm', 'space', 'neon'];
const auto = lua('P.data.settings.auto=true P.data.settings.fast=true');

const S = {
  lessons: [[...PHONE, FAKE], [...start, open, ex(`${G}.screen=='battle'&&${G}.lesson==1&&${G}.tutorial==0`), mine, 'wait:0.8', 'shot:lesson1', 'shoot:40', 'wait:0.3', `fight:${G}.tutorial>=1,60`, 'wait:2', open, mine, 'wait:0.8', 'shot:lesson2',
    `fight:${G}.tutorial>=2,70`, 'wait:2', open, mine, 'wait:0.8', 'shot:lesson3', 'tap:smash', 'wait:0.5', 'shot:smash', `fight:${G}.tutorial>=3,90`, 'wait:2.6', 'shot:present', ex(`${G}.popup=='loot'`)]],
  battle: [[...PORT, FAKE], [...start, ...skip, auto, 'tap:battle', 'wait:1.5', open, ex(`${G}.screen=='battle'`), 'wait:3', 'shot:fight', until(`${G}.popup=='result'||${G}.popup=='chance'`, 150), 'wait:2.5', 'shot:end', ex(`${G}.popup=='chance'||${G}.battles==1`)]],
  chance: [[...PORT, FAKE], [...start, ...skip, lua('P.data.battles=3 cmd.battle()'), 'wait:2', open, 'wait:1', lua('for i=2,4 do fight.B.units[i].hp=0 fight.B.units[i].dead=true end cmd.battle_over(2)'), until(`${G}.popup=='chance'`, 5), 'wait:0.6', 'shot:chance', 'tap:chance_yes', 'wait:1.6', log('rewarded:rewarded'), ex(`${G}.popup==''`), 'shot:back']],
  money: [[...PORT, FAKE], [...start, ...skip, lua('P.data.battles=9 cmd.battle()'), 'wait:2', open, 'wait:0.6', lua('cmd.battle_over(1)'), until(`${G}.popup=='result'`, 6), 'wait:2.2', 'shot:win', 'js:window.__gold=window.__game.gold', 'tap:double', 'wait:1.8', ex(`${G}.gold>window.__gold`), log('rewarded:rewarded'), 'shot:x3',
    'tap:ok', until(`${G}.screen=='menu'&&!${G}.curtain`, 10), 'wait:0.6', ex(`window.__log.indexOf('ad:interstitial')<0&&${G}.trophies>0&&${G}.chests==1`), 'shot:home', lua('portal.forget_ad() cmd.battle()'), 'wait:2', open, 'wait:0.6', lua('cmd.battle_over(1)'), until(`${G}.popup=='result'`, 6), 'wait:2', 'tap:ok', until(`${G}.screen=='menu'`, 10), 'wait:0.8', log('ad:interstitial'),
    'js:window.__log.length=0', lua('P.data.noads=true portal.forget_ad() portal.noads=true cmd.battle()'), 'wait:2', open, 'wait:0.6', lua('cmd.battle_over(1)'), until(`${G}.popup=='result'`, 6), 'wait:2', 'tap:ok', until(`${G}.screen=='menu'`, 10), 'wait:0.8', ex(`window.__log.indexOf('ad:interstitial')<0`)]],
  shop: [[...PORT, FAKE], [...start, ...skip, lua('P.data.battles=3 menu("shop")'), 'wait:0.8', 'shot:shop', 'js:window.__h=window.__game.heroes,window.__m=window.__game.gems', 'tap:buy_starter', 'wait:1.2', ex(`${G}.heroes==window.__h+1&&${G}.gems==window.__m+150`), 'shot:starter', 'tap:ok', 'wait:0.8', ex(`${G}.popup=='hero'`), 'tap:close', 'wait:0.6', 'tap:buy_noads', 'wait:1.2', ex(`${G}.noads`), 'tap:ok', 'wait:0.8', 'tap:buy_pass', 'wait:1.2', log('consume:pass'), 'shot:pass',
    'js:window.__payFail=1,window.__g=window.__game.gems', lua('app.popup=nil app.redraw() cmd.iap("gems_s")'), 'wait:1', 'shot:cancel', ex(`${G}.gems==window.__g`), 'js:window.__payFail=0', lua('cmd.iap("gems_s")'), 'wait:1.2', ex(`${G}.gems==window.__g+150`), log('consume:gems_s')]],
  league: [[...PORT, FAKE], [...start, ...skip, lua('menu("league")'), 'wait:0.8', 'shot:guest', 'tap:sign_in', 'wait:1.2', log('authorize'), 'shot:board', lua('P.data.league.points=120 menu("league")'), 'wait:0.6', 'shot:prizes', ex(`${G}.league==120`)]],
  heroes: [[...PHONE, FAKE], [...start, ...skip, lua('P.data.gold=9000 for k in pairs(P.data.lv) do P.data.cards[k]=40 end P.data.cards.tank=4 menu("heroes")'), 'wait:0.8', 'shot:list', lua('cmd.popup("hero","paladin")'), 'wait:1', 'tap:upgrade', 'wait:0.6', 'tap:upgrade', 'wait:0.8', ex(`${G}.gold<9000`), 'shot:up', 'tap:following', 'wait:0.8', 'tap:close', 'wait:0.6', ex(`${G}.popup==''`)]],
  chest: [[...PHONE, FAKE], [...start, ...skip, lua('P.data.chests[1]={n=2,arena=1} menu("home")'), 'wait:0.6', 'tap:chest1', 'wait:0.6', 'shot:slot', 'tap:start', 'wait:0.6', 'tap:chest1', 'wait:0.5', 'tap:ad_skip', 'wait:2.4', 'shot:open', 'tap:tap', 'wait:1.2', 'shot:first', 'tap:tap', 'wait:1', 'tap:tap', 'wait:1', 'shot:last']],
  lose: [[...PORT, FAKE], [...start, ...skip, lua('P.data.battles=1 P.data.trophies=150 P.data.best=150 cmd.battle()'), 'wait:2', open, 'wait:0.6', lua('cmd.battle_over(2)'), until(`${G}.popup=='result'`, 6), 'wait:2', 'shot:lose', ex(`${G}.trophies<150&&${G}.trophies>=100`), 'tap:ok', until(`${G}.screen=='menu'&&!${G}.curtain`, 10), ex(`${G}.battles==2&&${G}.chests==0`)]],
  tower: [[...PHONE, FAKE], [...start, ...skip, lua('menu("tower")'), 'wait:0.8', 'tap:floor', 'wait:1.6', open, ex(`${G}.screen=='battle'`), 'wait:1.5', lua('cmd.battle_over(1)'), until(`${G}.popup=='result'`, 6), 'wait:2', 'shot:result', 'tap:ok', until(`${G}.screen=='menu'&&!${G}.curtain`, 10), 'wait:0.6', ex(`${G}.tower==1&&${G}.popup==''`), lua('P.data.tower=9 menu("tower")'), 'wait:0.8', 'shot:boss', 'tap:floor', 'wait:1.6', until(`!${G}.curtain`, 20), 'wait:2.2', 'shot:giant', lua('cmd.battle_over(1)'), until(`${G}.popup=='result'`, 6), 'wait:2', 'tap:ok', until(`${G}.popup=='loot'`, 10), 'wait:1.5', 'shot:prize']],
  tasks: [[...PORT, FAKE], [...start, ...skip, lua('for _,q in ipairs(P.data.tasks.daily) do pr.did(q.key,q.n) end pr.did("win",30) app.tab="daily" menu("tasks")'), 'wait:0.8', 'shot:daily', 'js:window.__m=window.__game.gems', lua('for i=1,3 do pr.task_take(false,i) end changed() menu("tasks")'), 'wait:0.6', ex(`${G}.gems>window.__m`), 'shot:taken',
    lua('app.tab="season" P.data.pass.paid=true P.data.pass.xp=950 menu("tasks")'), 'wait:0.6', 'shot:season', lua('app.tab="awards" menu("tasks")'), 'wait:0.6', 'shot:ach', lua('P.data.best=700 P.data.trophies=700 menu("road")'), 'wait:0.6', 'shot:road', 'tap:road700', 'wait:1.5', ex(`${G}.popup!=''`), 'shot:hero']],
  restore: [[...PORT, FAKE, '--owned=noads,gems_m'], [...start, 'wait:1', ex(`${G}.noads`), log('consume:gems_m'), `expect:window.__log.indexOf('consume:noads')<0`, ex(`${G}.gems>=30+550+100`)]],
  poki: [[...PORT], [...start, open, mine, 'shoot:150', 'wait:0.5', log('poki:gameplayStart'), ...skip, lua('P.data.battles=9 cmd.battle()'), 'wait:2', open, 'wait:0.6', lua('cmd.battle_over(1)'), until(`${G}.popup=='result'`, 6), 'wait:2', 'tap:double', 'wait:1', log('poki:rewardedBreak'), 'tap:ok', until(`${G}.screen=='menu'`, 10), 'wait:0.6',
    lua('portal.forget_ad() cmd.battle()'), 'wait:2', open, 'wait:0.6', lua('cmd.battle_over(1)'), until(`${G}.popup=='result'`, 6), 'wait:2', 'tap:ok', until(`${G}.screen=='menu'`, 10), 'wait:0.6', log('poki:commercialBreak'), log('poki:gameplayStop'), lua('menu("shop")'), 'wait:0.6', 'shot:shop']],
  turn: [[...PHONE, FAKE], [...start, ...skip, lua('cmd.train("neon")'), 'wait:2.4', open, mine, 'shoot:150', 'wait:0.4', 'size:844,390', 'wait:1.5', 'shot:wide', ex(`${G}.wide&&${G}.screen=='battle'`), mine, 'shoot:110', 'wait:0.8', 'size:390,844', 'wait:1.5', 'shot:tall', ex(`!${G}.wide`), 'hide', 'wait:1', 'show', 'wait:0.5', ex(`${G}.popup=='pause'`), 'tap:resume', 'wait:0.4', ex(`!${G}.paused`)]],
  keys: [[...WIDE, FAKE], [...start, ...skip, lua('cmd.train("factory")'), 'wait:2.4', open, mine, 'hold:ArrowLeft,0.4', 'wait:0.2', 'shot:aim', 'js:window.__turn=window.__game.turn', 'key:Space', until(`${G}.turn>window.__turn`, 14), 'key:Escape', 'wait:0.5', ex(`${G}.popup=='pause'`), 'shot:pause', 'key:Escape', 'wait:0.4']],
  two: [[...PHONE, FAKE], [...start, ...skip, lua('cmd.duel("candy")'), 'wait:2.4', open, mine, 'js:window.__team=window.__game.team', 'shot:one', 'shoot:140', until(`${G}.team!=window.__team&&${G}.mine`, 20), 'shot:other', 'shoot:140', until(`${G}.team==window.__team&&${G}.mine`, 20)]],
  arenas: [[...PORT, FAKE], [...start, ...skip, auto, ...ARENAS.map(a => [lua(`cmd.train("${a}")`), 'wait:4.5', ex(`${G}.arena=='${a}'`), `shot:${a}`]).flat()]],
  arenas_wide: [[...LAND, FAKE], [...start, ...skip, auto, ...ARENAS.map(a => [lua(`cmd.train("${a}")`), 'wait:3.2', ex(`${G}.arena=='${a}'`), `shot:${a}`]).flat()]],
  slow: [[...PORT, FAKE, '--slow=150'], [...start, ...skip, lua('cmd.train("neon")'), 'wait:2.2', ex(`${G}.curtain`), 'shot:load', until(`${G}.arena=='neon'&&!${G}.curtain`, 30), 'wait:1.5', 'shot:in']],
  nopack: [[...PORT, FAKE, '--cfg=packs.url=nowhere/'], [...start, ...skip, lua('cmd.train("neon")'), 'wait:7', until(`${G}.screen=='menu'&&!${G}.curtain`, 20), 'wait:0.4', 'shot:sorry', ex(`${G}.arena=='training'`)]],
};
for (const l of ['ru', 'en', 'tr', 'es', 'pt', 'de']) {
  const pages = [['home', 'menu("home")'], ['heroes', 'menu("heroes")'], ['shop', 'menu("shop")'], ['league', 'menu("league")'], ['tasks', 'app.tab="daily" menu("tasks")'], ['road', 'menu("road")'], ['tower', 'menu("tower")'], ['arenas', 'menu("arenas")'],
    ['hero', 'menu("heroes") cmd.popup("hero","jester")'], ['settings', 'cmd.popup("settings")'], ['login', 'cmd.popup("login")'], ['about', 'cmd.popup("about",3)'], ['slot', 'P.data.chests[1]={n=2,arena=1} cmd.popup("slot",1)']];
  for (const [n, size] of [['', PHONE], ['_wide', LAND]]) S['lang_' + l + n] = [[...size, FAKE, '--lang=' + l], [...start, ...skip, ...pages.map(([k, c]) => [lua(c), 'wait:0.7', 'shot:' + k]).flat(),
    lua('app.popup=nil cmd.battle()'), 'wait:2.6', open, 'shot:battle', lua('cmd.battle_over(1)'), until(`${G}.popup=='result'`, 6), 'wait:2.2', 'shot:result', ex(`${G}.lang=='${l}'`)]];
}

let bad = 0;
const names = only.length ? Object.keys(S).filter(n => only.some(o => n === o || (o.endsWith('*') && n.startsWith(o.slice(0, -1))))) : Object.keys(S).filter(n => n !== 'poki'); // poki — только на сборке для Poki
for (const name of names) {
  const [flags, steps] = S[name];
  const dir = path.join(out, name);
  fs.rmSync(dir, { recursive: true, force: true });
  const t0 = Date.now();
  const r = spawnSync(process.execPath, [path.join(__dirname, 'web_smoke.js'), bundle, dir, ...flags, '--steps=' + steps.join(';')], { encoding: 'utf8', maxBuffer: 1 << 26 });
  const lines = (r.stdout + '\n' + r.stderr).split('\n').filter(l => /\[lua-err\]|\[js-err\]|\[fail\]|stack|^\s+\S+\.lua|\.script:|unknown|WARN/.test(l));
  const ok = r.status === 0 && !lines.some(l => /\[/.test(l));
  if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${name} ${((Date.now() - t0) / 1000).toFixed(0)} с`);
  if (!ok) console.log(lines.slice(0, 14).map(l => '     ' + l.trim().slice(0, 400)).join('\n'));
}
console.log(bad ? `не прошло: ${bad}` : `все сценарии прошли: ${names.length}`);
process.exit(bad ? 1 : 0);
