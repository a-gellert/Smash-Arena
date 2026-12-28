# Smash Arena

Пошаговые бои, где герои летают как фишки: оттяни, прицелься, отпусти. Сделано на Defold 1.14, выходит в вебе: Яндекс Игры и другие площадки через Playgama Bridge, отдельная сборка для Poki.

## Что внутри

- 36 героев, у каждого своё умение и помощь союзнику, который его задел.
- 12 арен со своими ловушками: отталкиватель, шипы, лава и головы драконов, лёд, бочки и пушки, пила и ленты, желе, зыбучий песок, ветер и молнии, чёрная дыра с порталами, пинбол.
- Дорога кубков, сундуки с картами, уровни героев до 10, башня на 60 этажей, недельная лига, сезонный пропуск, задания, достижения, подарки за вход.
- Бой с соперником, тренировка на любой открытой арене, бой вдвоём на одном экране.
- 6 языков, книжная и альбомная ориентация, касания, мышь, клавиатура и геймпад.

## Сборка

```bash
python tools/build.py bridge --zip     # smash_arena_yandex.zip
python tools/build.py poki --zip       # smash_arena_poki.zip
python tools/build.py bridge --debug   # отладочная, dist/web/bridge_debug
python tools/build.py bridge --bench   # релизный движок с командами для проверок
```

Нужны Python 3, установленный Defold и интернет (библиотеки площадок). Другие ключи описаны в начале [tools/build.py](tools/build.py). Выпуск по шагам — в [docs/RELEASE_YANDEX.md](docs/RELEASE_YANDEX.md).

В основной архив входит только тренировочный двор. Остальные арены и часть музыки лежат рядом с `index.html`, в `packs/<имя>.zip`: игра докачивает их, пока игрок в меню или в бою.

## Где что лежит

Проект Defold — папка `Smash Arena`.

| Папка | Что в ней |
|---|---|
| `src/sim` | правила боя без движка: физика, умения, ловушки, соперник. Проверяются в LuaJIT |
| `src/data` | герои, арены, экономика, языки. `src/data/gen` создаётся скриптами, руками не править |
| `src/meta` | сохранение, карты, сундуки, лига, башня, задания, магазин |
| `src/game`, `src/view` | ход боя, обучение, камера, эффекты, загрузка арен |
| `src/ui` | меню, экран боя, окна |
| `src/platform` | реклама, покупки, таблицы, звук, языки |
| `app` | коллекции и скрипты Defold, `app/packs` — арены отдельными пакетами |
| `art` | модели, картинки, звук, материалы |
| `webres/web` | шаблоны страницы и настройки Playgama Bridge |

Рядом: `tools` — сборка, генераторы и проверки, `store` — тексты, обложки и снимки для витрины, `docs` — инструкции.

Папки `main`, `entities`, `assets`, `rendercam`, `res`, `adjust`, `input` внутри `Smash Arena` остались от прежней версии игры. В веб-сборку они не входят.

Модели, арены, портреты и обложки делает Blender 5.2 без окна по скриптам из `tools/blender`, иконки и интерфейс — `tools/gen_ui.js`. Готовые файлы уже в репозитории.

Герой описан в `tools/blender/heroes_a.py`, `heroes_b.py` или `heroes_c.py`. Общие части (голова, руки, оружие, плащ) лежат в `figure.py`, приёмы лепки — в `sculpt.py`. Обновить героя и его портрет:

```bash
blender -b --factory-startup --python tools/blender/build_heroes.py -- viking --preview=dist/viking.png
blender -b --factory-startup --python tools/blender/portraits.py -- viking
blender -b --factory-startup --python tools/blender/portraits.py -- --join
```

## Проверки

```bash
luajit tools/check_lua.lua        # синтаксис и опечатки в именах
luajit tools/check_lang.lua       # одинаковые ключи во всех языках
luajit tools/test_battle.lua      # правила боя: все герои на всех аренах
luajit tools/test_meta.lua        # экономика: месяц игры трёх типов игроков
node tools/play.js dist/web/bridge_bench dist/shots              # сценарии в невидимом браузере
node tools/play.js dist/web/bridge_bench dist/shots lessons      # один сценарий
```

`test_battle.lua` следит и за тем, чтобы выстрел всегда заканчивался, а стороны были равны. С `SHOTS=1` он печатает самый долгий выстрел на каждой арене.

Сила героев: `luajit tools/balance.lua <зерно> <секунды> [уровень] > часть.txt`, затем `luajit tools/balance.lua sum часть*.txt`.

Источники звуков и их лицензии — в [art/audio/CREDITS.md](<Smash Arena/art/audio/CREDITS.md>).
