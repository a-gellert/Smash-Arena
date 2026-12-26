#!/usr/bin/env node
// Обложки, иконка и снимки для витрины.
//   blender -b --factory-startup --python tools/blender/build_cover.py   -> dist/store_raw/*.png, картинки без надписей
//   node tools/gen_store.js covers                                       -> store/cover_*, store/icon_*.png
//   node tools/gen_store.js screens <папка сборки --bench> [ru en …]     -> store/screens/<язык>/*.jpg
const fs = require('fs'), os = require('os'), path = require('path');
const { spawnSync } = require('child_process');
const ROOT = path.resolve(__dirname, '..');
const STORE = path.join(ROOT, 'store'), RAW = path.join(ROOT, 'dist', 'store_raw');
const EDGE = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe'].find(p => fs.existsSync(p));
const url = f => 'file:///' + path.resolve(f).replace(/\\/g, '/');

function render(html, w, h, out) {
  const page = path.join(RAW, '_page.html'), png = path.join(RAW, '_out.png');
  fs.writeFileSync(page, `<!doctype html><meta charset="utf-8"><style>*{margin:0;box-sizing:border-box}body{width:${w}px;height:${h}px;overflow:hidden;position:relative;background:#4a2fb8}img,.f,svg{position:absolute}.f{inset:0}</style>` + html);
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'store_'));
  spawnSync(EDGE, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', '--force-device-scale-factor=1', '--user-data-dir=' + prof, `--window-size=${w},${h + 100}`, '--screenshot=' + png, url(page)], { stdio: 'ignore', timeout: 60000 });
  fs.rmSync(prof, { recursive: true, force: true });
  spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', png, '-vf', `crop=${w}:${h}:0:0`, ...(out.endsWith('.jpg') ? ['-q:v', '2'] : []), out]);
  console.log(path.relative(ROOT, out), Math.round(fs.statSync(out).size / 1024) + ' КБ');
}

const rays = (n, a, color, at) => `repeating-conic-gradient(from 4deg at ${at},${color} 0 ${360 / n * a}deg,transparent ${360 / n * a}deg ${360 / n}deg)`;
const GRADE = 'saturate(1.22) contrast(1.06)';
// вспышка удара: звезда с неровными лучами
const boom = (x, y, r, k = 1) => {
  const star = (R, q, c) => `<polygon fill="${c}" points="${Array.from({ length: 28 }, (_, i) => { const a = i * Math.PI / 14, d = i % 2 ? R * q : R * (0.78 + 0.22 * Math.sin(i * 7.3)); return `${(r + d * Math.cos(a)).toFixed(1)},${(r + d * Math.sin(a)).toFixed(1)}`; }).join(' ')}"/>`;
  return `<svg style="left:${x - r}px;top:${y - r}px;opacity:${k}" width="${2 * r}" height="${2 * r}">${star(r * .98, .52, '#ff8a1f')}${star(r * .74, .55, '#ffd52e')}${star(r * .46, .6, '#ffffff')}</svg>`;
};
const COVERS = [ // имя, размер, исходник, точка кадра, ширина логотипа и его верх, вспышка: x, y, радиус в долях ширины
  ['cover_1920x1080.jpg', 1920, 1080, 'wide', '50% 50%', .385, .008, [.585, .60, .085]],
  ['cover_800x470.png', 800, 470, 'wide', '50% 62%', .385, .0, [.585, .60, .085]],
  ['cover_800x800.png', 800, 800, 'square', '50% 50%', .74, .012, [.655, .66, .12]],
  ['cover_1080x1920.jpg', 1080, 1920, 'tall', '50% 50%', .92, .05, [.70, .665, .17]],
];
const LOGO = url(path.join(ROOT, 'Smash Arena/art/ui/ui/logo.png'));
function covers() {
  for (const [name, w, h, src, at, lw, top, b] of COVERS) render(`
    <div class="f" style="background:radial-gradient(ellipse at 50% 58%,#9fe8ff 0,#38a8ff 34%,#4a4be8 68%,#3a1fa8 100%)"></div>
    <div class="f" style="background:${rays(24, .5, 'rgba(255,255,255,.20)', '50% 58%')}"></div>
    <div style="position:absolute;inset:0;-webkit-mask-image:url(${url(path.join(RAW, src + '.png'))});-webkit-mask-size:cover;-webkit-mask-position:${at}"></div>
    <img src="${url(path.join(RAW, src + '.png'))}" style="inset:0;width:100%;height:100%;object-fit:cover;object-position:${at};filter:${GRADE}">
    ${boom(b[0] * w, b[1] * h, b[2] * w)}
    <div class="f" style="background:linear-gradient(rgba(52,20,150,.55),transparent 36%),radial-gradient(ellipse at 50% 60%,transparent 62%,rgba(30,10,110,.42))"></div>
    <img src="${LOGO}" style="left:50%;top:${top * 100}%;width:${lw * 100}%;transform:translateX(-50%);filter:drop-shadow(0 ${h * .008}px ${h * .012}px rgba(20,6,70,.55))">`, w, h, path.join(STORE, name));
  for (const s of [512, 1024]) render(`<div style="position:absolute;width:1024px;height:1024px;transform:scale(${s / 1024});transform-origin:0 0"><div class="f" style="background:radial-gradient(circle at 50% 50%,#8ff2ff 0,#22b4ff 34%,#4a4be8 74%,#3a1fa8 100%)"></div><div class="f" style="background:${rays(16, .5, 'rgba(255,255,255,.22)', '50% 50%')}"></div>
    ${boom(800, 760, 250)}${boom(170, 250, 130, .9)}
    <img src="${url(path.join(RAW, 'icon.png'))}" style="left:-10%;top:-3%;width:120%;filter:${GRADE} drop-shadow(0 0 0 #fff) drop-shadow(0 16px 20px rgba(20,6,80,.55))"></div>`, s, s, path.join(STORE, `icon_${s}.png`));
}

// ---------------------------------------------------------------- снимки: пять с компьютера и четыре с телефона
const G = 'window.__game';
const lua = s => `js:(window.__cmd=window.__cmd||[]).push(\`${s}\`)`;
const team = (q, lv) => '{' + q.split(' ').map(k => `{id=H.by_key.${k}.id,level=${lv}}`).join(',') + '}';
const fight = (arena, me, foe, seed, lv = 7) => [lua(`app.popup=nil fight.auto=false P.data.settings.auto=false start({mode="ladder",arena="${arena}",seed=${seed},name=5,teams={${team(me, lv)},${team(foe, lv)}},first=1,skill=0.6,far=1.8})`), 'wait:0.6', `until:${G}.arena=='${arena}'&&!${G}.curtain&&${G}.mine,20`, 'wait:0.5'];
const smash = [lua('fight.B.rage[1]=100 app.tell("units") fight.toggle_smash()'), 'wait:0.3'];
// линия прицела с отскоком от стены в соперника: самый наглядный выстрел из возможных
const aim = [lua(`local B,best,q=fight.B,nil,0 for i=1,240 do local a=i*math.pi/120 local p,h=B:trace(math.cos(a),math.sin(a),1,false,2.4)
  if h and not h.ally and #p>=6 then local l=0 for k=3,#p-1,2 do l=l+math.sqrt((p[k]-p[k-2])^2+(p[k+1]-p[k-1])^2) end local v=l-(#p>8 and 8 or 0) if v>q then best,q=a,v end end end
  if best then fight.cfg.far=2.4 fight.S.aim={x=math.cos(best),y=math.sin(best),p=1} fight.S.trace=nil end`.replace(/\n\s*/g, ' ')), 'wait:0.6'];
const RICH = [lua(`for i,h in ipairs(H.list) do local open = h.rarity<4 or h.key=="dragon" or h.key=="king" if open then P.data.lv[h.key]=h.rarity==1 and 8 or h.rarity==2 and 7 or h.rarity==3 and 5 or 3 P.data.seen[h.key]=true end P.data.cards[h.key]=(i*13)%40+3 end
  P.data.deck={"dragon","king","ninja","ice_mage"} P.data.gold=12400 P.data.gems=640 P.data.trophies=1240 P.data.best=1240 P.data.battles=90 P.data.wins=61 P.data.tutorial=3 P.data.tower=23 P.data.noads=true P.data.bought={starter=true,legend=true}
  for _,q in ipairs(E.ROAD) do if q[1]<1100 then P.data.road[tostring(q[1])]=true end end P.data.login.n=5 P.data.league.points=214 P.data.league.rank=4 P.data.chests={{n=3,arena=8},{n=2,arena=8},{n=4,arena=8}} lessons.stop() menu("home")`.replace(/\n\s*/g, ' ')), 'wait:2.5', lua('app.popup=nil app.redraw()'), 'wait:0.6'];
const SHOTS = {
  pc: ['1920x1080', [], [
    ...fight('training', 'viking paladin archer king', 'tank dragon slime jester', 4), ...aim, 'shot:1_aim',
    ...fight('pirates', 'pirate ninja engineer king', 'golem samurai cactus slime', 12), ...smash, 'shoot:320,0', 'wait:0.25', 'shot:2_smash',
    ...fight('neon', 'robot jester ninja phoenix', 'pyro boxer vampire engineer', 9), 'shoot:320,30', 'wait:0.75', 'shot:3_neon',
    ...fight('dragon', 'ice_mage shaman tank king', 'dragon pyro minotaur golem', 5), 'shoot:320,8', 'wait:0.9', 'shot:4_dragon',
    lua('app.popup=nil menu("heroes")'), 'wait:1.2', 'shot:5_heroes']],
  phone: ['540x960', ['--touch=1', '--dpr=2'], [
    ...fight('forest', 'druid beekeeper hunter paladin', 'witch slime bomber minotaur', 6), ...aim, 'shot:1_aim',
    ...fight('space', 'chrono robot jester ice_mage', 'magnet slime reaper dragon', 8), ...smash, 'shoot:150,0', 'wait:0.3', 'shot:2_space',
    ...fight('candy', 'cook jester king witch', 'slime bomber druid dragon', 3), 'shoot:150,16', 'wait:0.8', 'shot:3_candy',
    lua('app.popup=nil menu("home")'), 'wait:1', lua('cmd.popup("hero","dragon")'), 'wait:1.4', 'shot:4_hero']],
};
function screens(bundle, langs) {
  for (const lang of langs) {
    const dir = path.join(STORE, 'screens', lang);
    fs.rmSync(dir, { recursive: true, force: true });
    fs.mkdirSync(dir, { recursive: true });
    for (const [kind, [size, flags, steps]] of Object.entries(SHOTS)) {
      const raw = path.join(RAW, `${lang}_${kind}`);
      fs.rmSync(raw, { recursive: true, force: true });
      const r = spawnSync(process.execPath, [path.join(__dirname, 'web_smoke.js'), bundle, raw, '--size=' + size, '--platform=1', '--lang=' + lang, ...flags, '--steps=' + ['ready', `until:${G}&&${G}.ready,30`, 'wait:0.4', ...RICH, ...steps].join(';')], { encoding: 'utf8', maxBuffer: 1 << 26 });
      const bad = (r.stdout + r.stderr).split('\n').filter(l => /\[lua-err\]|\[js-err\]|\[fail\]|unknown/.test(l));
      if (r.status !== 0 || bad.length) { console.error(bad.join('\n') || r.stderr); process.exitCode = 1; }
      for (const f of fs.readdirSync(raw).filter(f => f.endsWith('.png'))) spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(raw, f), '-q:v', '2', path.join(dir, `${kind}${f.replace(/_\d+x\d+\.png$/, '.jpg')}`)]);
    }
    console.log(lang, fs.readdirSync(dir).length + ' снимков');
  }
}

fs.mkdirSync(RAW, { recursive: true });
fs.mkdirSync(STORE, { recursive: true });
const [, , what, ...rest] = process.argv;
if (what === 'covers') covers();
else if (what === 'screens' && rest[0]) screens(path.resolve(rest[0]), rest.length > 1 ? rest.slice(1) : ['ru', 'en', 'tr', 'es', 'pt', 'de']);
else { console.error('covers | screens <папка сборки> [языки]'); process.exit(2); }
