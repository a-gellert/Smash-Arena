# Smash Arena — Google Play ASO (40 локалей)

Пакет с локализованными store listing-текстами для Google Play: title, short description, full description и низкочастотные ключи. Собран вокруг уникального пересечения жанров игры: **бильярд × автобаттлер × рикошет × коллекционирование героев**.

## Что внутри

| Файл | Назначение |
|---|---|
| `smash_arena_google_play_aso.md` | Главный человекочитаемый документ: сводная таблица + все 40 листингов с счётчиками символов |
| `google_play_aso.json` | Машиночитаемый источник для автоматизации, A/B-тестов и будущих обновлений |
| `google_play_aso.csv` | Таблица для Google Sheets / Excel (UTF-8 с BOM, чтобы корректно открывалась в Excel) |
| `listings/<locale>/` | Готовые `title.txt`, `short_description.txt`, `full_description.txt`, `keywords.txt` для копирования в Play Console |
| `build_aso.py` | Генератор и валидатор: пересобирает JSON/CSV/Markdown/`listings` и проверяет лимиты |

Локаль по умолчанию — `en-US`. Всего 40 локалей из официального списка языков Play Console.

## Почему именно эти 40

Список собран по формуле «охват Android-рынка + монетизация + разумная стоимость локализации» для casual-игры с рекламой и IAP:

- **Крупнейшие рынки установок:** English (US), Spanish (ES/LatAm), Portuguese (Brazil), Russian, Indonesian, Turkish, Hindi, Arabic, Vietnamese, Filipino, Thai, Urdu, Bengali, Tamil, Telugu, Swahili.
- **Крупные платящие рынки:** German, French, Japanese, Korean, Chinese (Simplified/Traditional), Italian, Polish, Dutch, Swedish, Danish, Norwegian, Finnish, Czech, Slovak, Hungarian, Romanian, Bulgarian, Greek, Hebrew, Persian.
- **Региональные варианты:** `es-419` (LatAm) и `pt-BR` (Brazil) дают лучший охват, чем `es-US`/`pt-PT`; `zh-TW` покрывает Тайвань/Гонконг.
- **Волна 2:** `en-GB`, `pt-PT`, `fr-CA`, `es-US`, `zh-HK`, `kk`, `sr`, `hr`, `az-AZ`, `ca`, `is-IS`, `lt`, `lv`, `et`, `sl`, `sq`, `mk-MK`, `be`, `hy-AM`, `ka-GE`, `mn-MN`, `ky-KG`, `uz`, `ne-NP`, `si-LK`, `km-KH`, `my-MM`, `lo-LA`, `am`, `zu`, `af`.

## Стратегия низкочастотных ключей

Google Play **не имеет отдельного поля keywords**. Ключи работают через title, short description и full description, а также через рекламные креативы и A/B-тесты. Поэтому в файле есть отдельный список `keywords` — это не поле для загрузки, а пул фраз для текста и продвижения.

### 4 кластера

1. **Billiard / pool + battle** — `billiard battle game`, `turn based pool`, `pool tactics`, локальные аналоги («битва фишек», «sinuca tática», «Billard-Taktik»).
2. **Auto battler** — `pool auto battler`, `physics auto battler`, `arena auto battler` + локальные «автобаттлер / auto battler / 自走棋 / オートバトラー».
3. **Ricochet / physics** — `ricochet arena`, `bounce battle`, `chip battle`, `disc fighters`; локальные «арена рикошетов», «arena de rebotes», «Rikochet-Arena».
4. **Hero collector / deck** — `hero collector games`, `hero collection`, `4-hero deck`; локальные «коллекционирование героев», «coleccionables de héroes», «hősgyűjtés».

### Почему это низкочастотные ключи

- Мы не пытаемся конкурировать за `pool`, `billiards`, `8 ball`, `auto chess`, `hero shooter` в одиночку — это высококонкурентные головы.
- Вместо них используются длинные хвосты на стыке жанров: `pool auto battler`, `turn based pool`, `billiard battle game`, `physics auto battler`, `ricochet arena`. У них ниже конкуренция и выше intent: человек, который ищет такую игру, скорее установит именно Smash Arena.
- В title и short description стоит ровно один-два сильных кластера, в full description — естественные повторы без переспама.
- Локальные фразы не являются дословным переводом: там, где рынок ищет по-английски (`auto battler`, `PvP`), англицизм оставлен; там, где есть свой устойчивый термин («битва фишек», «sinuca», «billiard»), используется он.

### Распределение по полям

- **Title (до 30):** бренд + главный жанровый маркер. Например, `Smash Arena: Pool Battler`, `Smash Arena: Битва фишек`, `Smash Arena: Billard-Taktik`.
- **Short description (до 80):** формула «жанр + 3 действия + 30 секунд». Это самый конверсионный текст в поиске и на карточке.
- **Full description (до 4000):** хук → как играть → 6 буллетов → прогрессия → «если любишь X, Y, Z» → CTA. В среднем 900–1300 символов; для CJK — компактнее.
- **Keywords:** 12 фраз на локаль, 4 кластера × 3 варианта. Использовать в рекламных кампаниях, описаниях креативов, Google Ads и при следующем обновлении листинга.

## Лимиты и проверка

- Title — 30 символов.
- Short description — 80 символов.
- Full description — 4000 символов.
- Валидатор считает **UTF-16 units**, как Play Console, а не только `len()` Python. Это важно для деванагари, бенгальского, тамильского и телугу, где комбинирующие знаки могут увеличивать счётчик.
- Текущий максимум: title 29/30, short 72/80, full 1302/4000. Запас оставлен специально.

Пересобрать и проверить:

```bash
python publish/aso/build_aso.py
```

Скрипт упадёт, если превышен лимит, есть дубликат локали, пустой keyword или меньше 8 ключей.

## Как загрузить в Play Console

1. Play Console → **Store listing** → **Manage translations** → **Add languages**.
2. Выбрать 40 локалей из таблицы (коды совпадают с Play Console: `en-US`, `es-ES`, `es-419`, `pt-BR`, `ru-RU`, `id`, `tr-TR`, `hi-IN`, `ar`, `de-DE`, `fr-FR`, `ja-JP`, `ko-KR`, `zh-CN`, `zh-TW`, `it-IT`, `pl-PL`, `vi-VN`, `th`, `uk`, `nl-NL`, `ms`, `fil`, `sv-SE`, `da-DK`, `no-NO`, `fi-FI`, `cs-CZ`, `sk`, `hu-HU`, `ro`, `bg`, `el-GR`, `iw-IL`, `fa-IR`, `ur`, `bn-BD`, `ta-IN`, `te-IN`, `sw`).
3. Для каждой локали открыть `listings/<locale>/` и скопировать:
   - `title.txt` → Title;
   - `short_description.txt` → Short description;
   - `full_description.txt` → Full description.
4. `keywords.txt` **не загружается** — это референс для рекламы и будущих правок.
5. Сохранить и отправить на review.

## Перед публикацией

- **Вычитка носителями.** Тексты написаны так, чтобы быть готовыми к публикации, но для бенгальского, тамильского, телугу, урду, персидского, греческого, финского и венгерского желательна вычитка носителем — особенно для коротких description, где нет места исправить впечатление.
- **RTL-локали** (`ar`, `iw-IL`, `fa-IR`, `ur`): проверить, что скриншоты и иконки не ломают вёрстку; тексты в файлах уже в logical order.
- **Локализация стора ≠ локализация игры.** Сейчас UI игры поддерживает RU/EN (`main/i18n.lua`). Store listing можно публиковать на 40 языках, но для конверсии желательно хотя бы перевести onboarding, HUD и кнопку «В бой» на топ-10 языков или явно указать, что игра на английском.
- **PvP-позиционирование.** В README игры указано «PvP». Если бои идут против ботов или асинхронно, замените `PvP` на `arena battles` / «бои на арене» в title/short/full, чтобы не нарушить Google Play Misrepresentation policy.
- **Не добавлять** в метаданные `best`, `No.1`, `free`, названия конкурентов (`8 Ball Pool`, `Auto Chess` и т.п.), эмодзи и обещания, которых нет в игре.
- **A/B-тесты.** Первые кандидаты: title `Pool Battler` vs `Ricochet PvP`; short `30-second` vs `15–30 sec`; full с блоком «how to play» vs без него. Меняйте по одному элементу за тест.

## Источник

- `Smash Arena/game.project`: `best.pvp.smasharena.battle`, version 1.01 (30).
- `Smash Arena/README.md`: 10 героев, 2v2/3v3/4v4, 4 арены, колода 4 героев, сундуки, колесо, 15–30 секунд на первый бой.
- Официальный список языков Play Console: <https://support.google.com/googleplay/android-developer/answer/9844778>.
