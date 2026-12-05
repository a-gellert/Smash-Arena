# Smash Arena — Google Play ASO (40 locales)

Игра: **Smash Arena** (`best.pvp.smasharena.battle`, 1.01/30). Жанр: пошаговый PvP-автобаттлер с физикой бильярда, рикошетами и героями.

## Как читать файл

- **Title** — до 30 символов, публикуется в Play Console. **Short description** — до 80 символов. **Full description** — до 4000 символов.
- В JSON/CSV рядом с текстом лежат точные счётчики символов (UTF-16, как в Play Console).
- **Keywords** — не отдельное поле Google Play, а низкочастотные фразы для текста, рекламных креативов, A/B-тестов и будущих обновлений листинга.
- Папка `listings/<locale>/` содержит готовые `title.txt`, `short_description.txt`, `full_description.txt` и `keywords.txt` для копирования в Play Console.

## Ключевая стратегия

Низкочастотные кластеры, вокруг которых собраны все 40 локалей:

1. **Billiard / pool + battle** — `billiard battle game`, `turn based pool`, `pool tactics`.
2. **Auto battler** — `pool auto battler`, `physics auto battler`, `arena auto battler`.
3. **Ricochet / physics** — `ricochet arena`, `bounce battle`, `chip battle`, `disc fighters`.
4. **Hero collector / deck** — `hero collector games`, `4-hero deck`, `hero collection`.

В каждом листинге — 12 локализованных фраз. Точные совпадения распределены по title, short description и full description без переспама; `keywords` — пул для рекламы и A/B-тестов, а не поле Play Console.

## Сводная таблица

T — title, S — short description, F — full description (счётчики UTF-16).

| # | Locale | Language | Title | T | S | F |
|---:|---|---|---|---:|---:|---:|
| 1 | `en-US` | English (United States) | Smash Arena: Pool Battler | 25 | 72 | 1103 |
| 2 | `es-ES` | Spanish (Spain) | Smash Arena: Billar Táctico | 27 | 72 | 1221 |
| 3 | `es-419` | Spanish (Latin America) | Smash Arena: Billar Táctico | 27 | 70 | 1192 |
| 4 | `pt-BR` | Portuguese (Brazil) | Smash Arena: Sinuca Tática | 26 | 69 | 1178 |
| 5 | `ru-RU` | Russian | Smash Arena: Битва фишек | 24 | 65 | 1118 |
| 6 | `id` | Indonesian | Smash Arena: Biliar Taktis | 26 | 66 | 1150 |
| 7 | `tr-TR` | Turkish | Smash Arena: Bilardo Taktik | 27 | 60 | 1116 |
| 8 | `hi-IN` | Hindi | Smash Arena: बिलियर्ड्स बैटल | 28 | 59 | 1008 |
| 9 | `ar` | Arabic | Smash Arena: معركة البلياردو | 28 | 56 | 941 |
| 10 | `de-DE` | German | Smash Arena: Billard-Taktik | 27 | 72 | 1232 |
| 11 | `fr-FR` | French (France) | Smash Arena: Billard Tactique | 29 | 66 | 1302 |
| 12 | `ja-JP` | Japanese | Smash Arena: ビリヤードバトル | 21 | 29 | 550 |
| 13 | `ko-KR` | Korean | Smash Arena: 당구 배틀 | 18 | 30 | 548 |
| 14 | `zh-CN` | Chinese (Simplified) | Smash Arena: 台球对战 | 17 | 22 | 408 |
| 15 | `zh-TW` | Chinese (Traditional) | Smash Arena: 撞球對戰 | 17 | 22 | 408 |
| 16 | `it-IT` | Italian | Smash Arena: Biliardo Tattico | 29 | 62 | 1173 |
| 17 | `pl-PL` | Polish | Smash Arena: Bilardowa Bitwa | 28 | 61 | 1166 |
| 18 | `vi-VN` | Vietnamese | Smash Arena: Bida Đấu Trường | 28 | 59 | 1068 |
| 19 | `th` | Thai | Smash Arena: บิลเลียดแบทเทิล | 28 | 56 | 880 |
| 20 | `uk` | Ukrainian | Smash Arena: Битва кульок | 25 | 66 | 1105 |
| 21 | `nl-NL` | Dutch | Smash Arena: Biljart PvP | 24 | 57 | 1137 |
| 22 | `ms` | Malay | Smash Arena: Biliard Battle | 27 | 63 | 1149 |
| 23 | `fil` | Filipino | Smash Arena: Bilyar Battle | 26 | 62 | 1300 |
| 24 | `sv-SE` | Swedish | Smash Arena: Biljardduell | 25 | 62 | 1098 |
| 25 | `da-DK` | Danish | Smash Arena: Billardduel | 24 | 59 | 1080 |
| 26 | `no-NO` | Norwegian | Smash Arena: Biljardduell | 25 | 60 | 1063 |
| 27 | `fi-FI` | Finnish | Smash Arena: Biljarditaistelu | 29 | 65 | 1198 |
| 28 | `cs-CZ` | Czech | Smash Arena: Kulečníkový duel | 29 | 60 | 1069 |
| 29 | `sk` | Slovak | Smash Arena: Biliardová bitka | 29 | 60 | 1097 |
| 30 | `hu-HU` | Hungarian | Smash Arena: Biliárd csata | 26 | 69 | 1197 |
| 31 | `ro` | Romanian | Smash Arena: Biliard PvP | 24 | 69 | 1205 |
| 32 | `bg` | Bulgarian | Smash Arena: Билярдна битка | 27 | 67 | 1118 |
| 33 | `el-GR` | Greek | Smash Arena: Μάχη Μπιλιάρδου | 28 | 65 | 1251 |
| 34 | `iw-IL` | Hebrew | Smash Arena: קרב ביליארד | 24 | 50 | 896 |
| 35 | `fa-IR` | Persian | Smash Arena: نبرد بیلیارد | 25 | 59 | 1023 |
| 36 | `ur` | Urdu | Smash Arena: بلیئرڈ جنگ | 23 | 53 | 1012 |
| 37 | `bn-BD` | Bengali (Bangladesh) | Smash Arena: বিলিয়ার্ড যুদ্ধ | 29 | 58 | 1062 |
| 38 | `ta-IN` | Tamil | Smash Arena: பில்லியர்டு போர் | 29 | 62 | 1245 |
| 39 | `te-IN` | Telugu | Smash Arena: బిలియర్డ్ యుద్ధం | 29 | 65 | 1119 |
| 40 | `sw` | Swahili | Smash Arena: Vita ya Biliadi | 28 | 62 | 1216 |

## Листинги по локалям

### 1. en-US — English (United States)

**Title** (25/30): Smash Arena: Pool Battler

**Short description** (72/80):

```text
Pool meets auto-battler: shoot, ricochet, smash rivals in 30-second PvP.
```

**Full description** (1103/4000):

```text
Pool meets auto-battler in Smash Arena — a turn-based pool battle game where one clever shot can flip the whole match.

Aim and launch your round fighters across a floating arena. Bounce off the walls, chain ricochets and trigger hero abilities to smash the enemy team. Win in 15–30 seconds, collect gold, cards and chests, then jump straight into the next battle.

• 10 heroes with unique abilities: tanks, snipers, healers and tricksters
• 2v2, 3v3 and 4v4 turn-based battles
• Physics-driven shots — every angle and ricochet matters
• Build a 4-hero deck, upgrade cards and unlock 4 arenas
• Short chests, daily wheel and instant rewards
• One-thumb controls and no long tutorial

Build your deck, level up your favorite fighters and unlock new arenas as your prestige grows. Every victory brings cards, gold and chests — spend them on hero levels, new fighters and faster chest timers.

If you enjoy pool games, billiards, turn-based tactics, auto battlers, physics puzzles or hero collectors, this ricochet arena was made for you.

Download Smash Arena and win your first chip battle in 30 seconds!
```

**Low-frequency keywords** (12):

`pool auto battler` · `turn based pool` · `billiard battle game` · `ricochet arena` · `physics auto battler` · `chip battle` · `hero collector games` · `pool tactics` · `bounce battle` · `arena auto battler` · `disc fighters` · `smash arena`

---

### 2. es-ES — Spanish (Spain)

**Title** (27/30): Smash Arena: Billar Táctico

**Short description** (72/80):

```text
Billar + auto battler: dispara, rebota y derriba rivales en 30 segundos.
```

**Full description** (1221/4000):

```text
El billar se une al auto battler en Smash Arena, un juego de batallas por turnos donde un tiro inteligente puede cambiar todo el combate.

Apunta y lanza a tus fichas redondas por una arena flotante. Rebota en las paredes, encadena ricochetes y activa las habilidades de tus héroes para destruir al equipo rival. Gana en 15–30 segundos, recoge oro, cartas y cofres, y salta directo a la siguiente batalla.

• 10 héroes con habilidades únicas: tanques, francotiradores, sanadores y embaucadores
• Batallas por turnos 2v2, 3v3 y 4v4
• Tiros con física: cada ángulo y rebote importa
• Crea un mazo de 4 héroes, mejora cartas y desbloquea 4 arenas
• Cofres cortos, rueda diaria y recompensas instantáneas
• Control con un dedo y sin tutorial largo

Construye tu mazo, sube de nivel a tus luchadores favoritos y desbloquea nuevas arenas mientras crece tu prestigio. Cada victoria da cartas, oro y cofres: úsalos para mejorar héroes, conseguir nuevos luchadores y acelerar los cofres.

Si te gustan los juegos de billar, la táctica por turnos, los auto battlers, los puzles de física o los coleccionables de héroes, esta arena de ricochetes es para ti.

¡Descarga Smash Arena y gana tu primera batalla de fichas en 30 segundos!
```

**Low-frequency keywords** (12):

`auto battler de billar` · `billar por turnos` · `juego de batalla de billar` · `arena de ricochetes` · `auto battler físico` · `batalla de fichas` · `juegos de héroes coleccionables` · `táctica de billar` · `batalla con rebotes` · `auto battler de arena` · `luchadores de disco` · `smash arena`

---

### 3. es-419 — Spanish (Latin America)

**Title** (27/30): Smash Arena: Billar Táctico

**Short description** (70/80):

```text
Billar + auto battler: dispara, rebota y vence rivales en 30 segundos.
```

**Full description** (1192/4000):

```text
El billar se une al auto battler en Smash Arena, un juego de batallas por turnos donde un tiro inteligente puede cambiar todo el combate.

Apunta y lanza a tus fichas redondas por una arena flotante. Rebota en las paredes, encadena rebotes y activa las habilidades de tus héroes para destruir al equipo rival. Gana en 15–30 segundos, recoge oro, cartas y cofres, y salta directo a la siguiente batalla.

• 10 héroes con habilidades únicas: tanques, francotiradores, sanadores y embaucadores
• Batallas por turnos 2v2, 3v3 y 4v4
• Tiros con física: cada ángulo y rebote importa
• Mazo de 4 héroes, mejoras de cartas y 4 arenas
• Cofres cortos, ruleta diaria y recompensas instantáneas
• Control con un dedo y sin tutorial largo

Arma tu mazo, sube de nivel a tus luchadores favoritos y desbloquea nuevas arenas mientras crece tu prestigio. Cada victoria da cartas, oro y cofres: úsalos para mejorar héroes, conseguir nuevos luchadores y acelerar los cofres.

Si te gustan los juegos de billar, la táctica por turnos, los auto battlers, los rompecabezas de física o coleccionar héroes, esta arena de rebotes es para ti.

¡Descarga Smash Arena y gana tu primera batalla de fichas en 30 segundos!
```

**Low-frequency keywords** (12):

`auto battler de billar` · `billar por turnos` · `juego de batalla de billar` · `arena de rebotes` · `auto battler de física` · `batalla de fichas` · `juegos de coleccionar héroes` · `táctica de billar` · `batalla de rebotes` · `auto battler de arena` · `luchadores de disco` · `smash arena`

---

### 4. pt-BR — Portuguese (Brazil)

**Title** (26/30): Smash Arena: Sinuca Tática

**Short description** (69/80):

```text
Sinuca + auto battler: atire, rebote e derrube rivais em 30 segundos.
```

**Full description** (1178/4000):

```text
A sinuca encontra o auto battler em Smash Arena, um jogo de batalhas por turnos em que uma tacada inteligente pode virar a partida inteira.

Mire e lance seus lutadores redondos pela arena flutuante. Rebote nas paredes, encadeie ricochetes e ative as habilidades dos heróis para destruir o time rival. Vença em 15–30 segundos, colete ouro, cartas e baús e caia direto na próxima batalha.

• 10 heróis com habilidades únicas: tanques, atiradores, curandeiros e trapaceiros
• Batalhas por turnos 2v2, 3v3 e 4v4
• Tacadas com física: cada ângulo e rebote importa
• Monte um deck de 4 heróis, melhore cartas e desbloqueie 4 arenas
• Baús curtos, roleta diária e recompensas instantâneas
• Controle com um dedo e sem tutorial longo

Monte seu deck, suba o nível dos lutadores favoritos e desbloqueie novas arenas conforme seu prestígio cresce. Cada vitória rende cartas, ouro e baús: use tudo para melhorar heróis, recrutar lutadores e acelerar os baús.

Se você gosta de sinuca, bilhar, táticas por turnos, auto battlers, puzzles de física ou coleções de heróis, esta arena de ricochetes foi feita para você.

Baixe Smash Arena e vença sua primeira batalha de fichas em 30 segundos!
```

**Low-frequency keywords** (12):

`auto battler de sinuca` · `sinuca por turnos` · `jogo de batalha de sinuca` · `arena de ricochete` · `auto battler de física` · `batalha de fichas` · `jogos de colecionar heróis` · `tática de sinuca` · `batalha de rebote` · `auto battler de arena` · `lutadores de disco` · `smash arena`

---

### 5. ru-RU — Russian

**Title** (24/30): Smash Arena: Битва фишек

**Short description** (65/80):

```text
Бильярд + автобаттлер: стреляй, рикошеть и побеждай за 30 секунд.
```

**Full description** (1118/4000):

```text
Бильярд встречает автобаттлер в Smash Arena — быстрой пошаговой PvP-игре, где один точный выстрел может перевернуть весь бой.

Прицелься и запусти своих круглых бойцов по парящей арене. Отскакивай от стен, выстраивай цепочки рикошетов и активируй способности героев, чтобы разбить команду соперника. Побеждай за 15–30 секунд, забирай золото, карты и сундуки — и сразу в следующий бой.

• 10 героев с уникальными способностями: танки, снайперы, целители и хитрецы
• Пошаговые бои 2v2, 3v3 и 4v4
• Выстрелы на физике: важен каждый угол и отскок
• Колода из 4 героев, улучшение карт и 4 арены
• Короткие сундуки, ежедневное колесо и мгновенные награды
• Управление одним пальцем и без долгого туториала

Собирай колоду, прокачивай любимых бойцов и открывай новые арены вместе с престижем. Каждая победа приносит карты, золото и сундуки — трать их на уровни героев, новых бойцов и ускорение сундуков.

Если тебе нравятся бильярд, пошаговая тактика, автобаттлеры, физические головоломки или коллекционирование героев, эта арена рикошетов создана для тебя.

Скачай Smash Arena и выиграй свою первую битву фишек за 30 секунд!
```

**Low-frequency keywords** (12):

`бильярдный автобаттлер` · `пошаговый бильярд` · `игра битва фишек` · `арена рикошетов` · `физический автобаттлер` · `битва фишек` · `коллекционирование героев` · `тактика бильярда` · `бой с отскоками` · `арена автобаттлер` · `дисковые бойцы` · `smash arena`

---

### 6. id — Indonesian

**Title** (26/30): Smash Arena: Biliar Taktis

**Short description** (66/80):

```text
Biliar + auto battler: bidik, pantulkan, menangkan dalam 30 detik.
```

**Full description** (1150/4000):

```text
Biliar bertemu auto battler di Smash Arena, game pertarungan bergiliran di mana satu tembakan cerdas bisa membalikkan seluruh pertandingan.

Bidik dan luncurkan petarung bulatmu ke arena melayang. Pantulkan dari dinding, ciptakan pantulan berantai, dan aktifkan kemampuan pahlawan untuk menghancurkan tim lawan. Menang dalam 15–30 detik, kumpulkan emas, kartu, dan peti, lalu langsung ke pertarungan berikutnya.

• 10 pahlawan dengan kemampuan unik: tank, penembak jitu, penyembuh, dan penipu
• Pertarungan bergiliran 2v2, 3v3, dan 4v4
• Tembakan berbasis fisika: setiap sudut dan pantulan penting
• Dek 4 pahlawan, upgrade kartu, dan 4 arena
• Peti singkat, roda harian, dan hadiah instan
• Kontrol satu jari tanpa tutorial panjang

Susun dek, tingkatkan petarung favoritmu, dan buka arena baru seiring prestise bertambah. Setiap kemenangan memberi kartu, emas, dan peti — gunakan untuk level pahlawan, petarung baru, dan peti yang lebih cepat.

Jika kamu suka biliar, taktik bergiliran, auto battler, puzzle fisika, atau koleksi pahlawan, arena pantulan ini cocok untukmu.

Unduh Smash Arena dan menangkan pertarungan chip pertamamu dalam 30 detik!
```

**Low-frequency keywords** (12):

`auto battler biliar` · `biliar bergiliran` · `game pertarungan biliar` · `arena pantulan` · `auto battler fisika` · `pertarungan chip` · `game koleksi pahlawan` · `taktik biliar` · `pertarungan pantul` · `auto battler arena` · `petarung cakram` · `smash arena`

---

### 7. tr-TR — Turkish

**Title** (27/30): Smash Arena: Bilardo Taktik

**Short description** (60/80):

```text
Bilardo + auto battler: nişan al, sektir, 30 saniyede kazan.
```

**Full description** (1116/4000):

```text
Bilardo ve auto battler Smash Arena'da buluşuyor: akıllıca bir vuruşun tüm maçı değiştirebildiği hızlı, sıra tabanlı bir PvP oyunu.

Yuvarlak savaşçılarını uçan arenada nişan alıp fırlat. Duvarlardan sek, zincirleme sıçramalar yap ve kahramanların özel yeteneklerini tetikleyerek rakip takımı dağıt. 15–30 saniyede kazan, altın, kart ve sandık topla, hemen sonraki savaşa atla.

• Benzersiz yeteneklere sahip 10 kahraman: tanklar, keskin nişancılar, şifacılar ve kurnazlar
• 2v2, 3v3 ve 4v4 sıra tabanlı savaşlar
• Fizik tabanlı vuruşlar: her açı ve sekme önemli
• 4 kahramanlık deste, kart yükseltmeleri ve 4 arena
• Kısa sandıklar, günlük çark ve anında ödüller
• Tek parmak kontrolü, uzun eğitim yok

Deste kur, favori savaşçılarını seviye atlat ve prestijin arttıkça yeni arenaların kilidini aç. Her zafer kart, altın ve sandık getirir — bunları kahraman seviyelerine, yeni savaşçılara ve daha hızlı sandıklara harca.

Bilardo, sıra tabanlı taktik, auto battler, fizik bulmacaları veya kahraman koleksiyonu seviyorsan bu sıçrama arenası tam sana göre.

Smash Arena'yı indir ve ilk pul savaşını 30 saniyede kazan!
```

**Low-frequency keywords** (12):

`bilardo auto battler` · `sıra tabanlı bilardo` · `bilardo savaş oyunu` · `sıçrama arenası` · `fizik auto battler` · `pul savaşı` · `kahraman koleksiyon oyunları` · `bilardo taktiği` · `sekme savaşı` · `arena auto battler` · `disk savaşçıları` · `smash arena`

---

### 8. hi-IN — Hindi

**Title** (28/30): Smash Arena: बिलियर्ड्स बैटल

**Short description** (59/80):

```text
बिलियर्ड्स + ऑटो बैटलर: निशाना लगाएं और 30 सेकंड में जीतें।
```

**Full description** (1008/4000):

```text
Smash Arena में बिलियर्ड्स और ऑटो बैटलर मिलते हैं — एक तेज़ टर्न-बेस्ड PvP गेम, जहाँ एक स्मार्ट शॉट पूरा मुकाबला पलट सकता है।

अपने गोल फाइटर्स को तैरते एरिना पर निशाना लगाकर छोड़ें। दीवारों से उछालें, रिकोशे की चेन बनाएं और हीरो की खास क्षमताएं चलाकर दुश्मन टीम को हराएं। 15–30 सेकंड में जीतें, सोना, कार्ड और चेस्ट इकट्ठा करें, और सीधे अगली लड़ाई में कूदें।

• खास क्षमताओं वाले 10 हीरो: टैंक, स्नाइपर, हीलर और चालाक
• 2v2, 3v3 और 4v4 टर्न-बेस्ड बैटल
• फिजिक्स वाले शॉट: हर कोण और रिकोशे मायने रखता है
• 4 हीरो की डेक, कार्ड अपग्रेड और 4 एरिना
• छोटे चेस्ट, डेली व्हील और तुरंत इनाम
• एक उंगली का कंट्रोल, लंबा ट्यूटोरियल नहीं

अपनी डेक बनाएं, पसंदीदा फाइटर्स को लेवल अप करें और प्रेस्टीज बढ़ने पर नए एरिना खोलें। हर जीत कार्ड, सोना और चेस्ट देती है — इन्हें हीरो लेवल, नए फाइटर्स और तेज़ चेस्ट पर खर्च करें।

अगर आपको बिलियर्ड्स, टर्न-बेस्ड टैक्टिक्स, ऑटो बैटलर, फिजिक्स पहेलियाँ या हीरो कलेक्शन पसंद हैं, तो यह रिकोशे एरिना आपके लिए है।

Smash Arena डाउनलोड करें और 30 सेकंड में अपनी पहली चिप बैटल जीतें!
```

**Low-frequency keywords** (12):

`बिलियर्ड्स ऑटो बैटलर` · `टर्न बेस्ड बिलियर्ड्स` · `बिलियर्ड्स बैटल गेम` · `रिकोशे एरिना` · `फिजिक्स ऑटो बैटलर` · `चिप बैटल` · `हीरो कलेक्शन गेम` · `बिलियर्ड्स टैक्टिक्स` · `बाउंस बैटल` · `एरिना ऑटो बैटलर` · `डिस्क फाइटर` · `स्मैश एरिना`

---

### 9. ar — Arabic

**Title** (28/30): Smash Arena: معركة البلياردو

**Short description** (56/80):

```text
بلياردو + أوتو باتلر: صوّب، ارتدّ، وانتصر خلال 30 ثانية.
```

**Full description** (941/4000):

```text
البلياردو يلتقي بأوتو باتلر في Smash Arena، لعبة معارك سريعة بالأدوار حيث يمكن لطلقة ذكية واحدة أن تقلب المباراة.

صوّب وأطلق مقاتليك الدائريين فوق حلبة عائمة. ارتد عن الجدران، واصنع سلاسل ارتدادات، وفعّل قدرات الأبطال لسحق الفريق الخصم. اربح في 15–30 ثانية، واجمع الذهب والبطاقات والصناديق، ثم انتقل مباشرة إلى المعركة التالية.

• 10 أبطال بقدرات فريدة: دبابات، قناصة، معالجون، ومخادعون
• معارك بالأدوار 2 ضد 2 و3 ضد 3 و4 ضد 4
• طلقات مبنية على الفيزياء: كل زاوية وارتداد مهم
• تشكيلة من 4 أبطال، ترقيات بطاقات، و4 حلبات
• صناديق قصيرة، عجلة يومية، ومكافآت فورية
• تحكم بإصبع واحد دون شرح طويل

ابنِ تشكيلتك، وطوّر مقاتليك المفضلين، وافتح حلبات جديدة مع ارتفاع هيبتك. كل انتصار يمنحك بطاقات وذهبًا وصناديق — أنفقها على مستويات الأبطال ومقاتلين جدد وتسريع الصناديق.

إذا كنت تحب البلياردو، والتكتيك بالأدوار، وأوتو باتلر، وألغاز الفيزياء، أو جمع الأبطال، فهذه حلبة الارتداد صُنعت لك.

حمّل Smash Arena واربح أول معركة رقائق لك خلال 30 ثانية!
```

**Low-frequency keywords** (12):

`أوتو باتلر بلياردو` · `بلياردو بالأدوار` · `لعبة معركة بلياردو` · `حلبة ارتداد` · `أوتو باتلر فيزيائي` · `معركة رقائق` · `ألعاب جمع الأبطال` · `تكتيك البلياردو` · `معركة ارتدادات` · `أوتو باتلر حلبة` · `مقاتلو الأقراص` · `smash arena`

---

### 10. de-DE — German

**Title** (27/30): Smash Arena: Billard-Taktik

**Short description** (72/80):

```text
Billard trifft Auto-Battler: schieße, pralle ab, gewinne in 30 Sekunden.
```

**Full description** (1232/4000):

```text
Billard trifft Auto-Battler: In Smash Arena entscheidet ein kluger Schuss die ganze Runde. Das schnelle rundenbasierte PvP-Spiel bringt Physik, Helden und Taktik auf eine schwebende Arena.

Ziele und schieße deine runden Kämpfer über das Spielfeld. Nutze Banden, kettenartige Rikochets und die einzigartigen Heldenfähigkeiten, um das gegnerische Team zu zertrümmern. Gewinne in 15–30 Sekunden, sammle Gold, Karten und Truhen und spring direkt in die nächste Schlacht.

• 10 Helden mit einzigartigen Fähigkeiten: Tanks, Scharfschützen, Heiler und Trickser
• Rundenbasierte Duelle 2v2, 3v3 und 4v4
• Physik-Schüsse: Jeder Winkel und Rikochet zählt
• 4-Helden-Deck, Karten-Upgrades und 4 Arenen
• Kurze Truhen, tägliches Glücksrad und Sofortbelohnungen
• Ein-Finger-Steuerung, kein langes Tutorial

Baue dein Deck, level deine Lieblingskämpfer und schalte neue Arenen frei, während dein Prestige wächst. Jeder Sieg bringt Karten, Gold und Truhen — investiere sie in Heldenlevel, neue Kämpfer und schnellere Truhen.

Wenn du Billard, rundenbasierte Taktik, Auto-Battler, Physikrätsel oder Heldensammlungen magst, ist diese Rikochet-Arena genau dein Spiel.

Lade Smash Arena herunter und gewinne deine erste Chip-Schlacht in 30 Sekunden!
```

**Low-frequency keywords** (12):

`Billard Auto-Battler` · `rundenbasiertes Billard` · `Billard-Kampfspiel` · `Rikochet-Arena` · `Physik Auto-Battler` · `Chip-Schlacht` · `Heldensammelspiele` · `Billard-Taktik` · `Rikochet-Duell` · `Arena Auto-Battler` · `Scheibenkämpfer` · `smash arena`

---

### 11. fr-FR — French (France)

**Title** (29/30): Smash Arena: Billard Tactique

**Short description** (66/80):

```text
Billard + auto-battler : tirez, ricochez et gagnez en 30 secondes.
```

**Full description** (1302/4000):

```text
Le billard rencontre l'auto-battler dans Smash Arena, un jeu de combat au tour par tour où un tir bien placé peut renverser toute la partie.

Visez et propulsez vos combattants ronds sur une arène flottante. Rebondissez sur les murs, enchaînez les ricochets et déclenchez les capacités des héros pour écraser l'équipe adverse. Gagnez en 15–30 secondes, récupérez or, cartes et coffres, puis enchaînez directement avec le combat suivant.

• 10 héros aux capacités uniques : tanks, snipers, soigneurs et filous
• Combats au tour par tour 2v2, 3v3 et 4v4
• Tirs basés sur la physique : chaque angle et chaque rebond comptent
• Un deck de 4 héros, des cartes à améliorer et 4 arènes
• Coffres courts, roue quotidienne et récompenses instantanées
• Contrôle au doigt et sans long tutoriel

Construisez votre deck, améliorez vos combattants préférés et débloquez de nouvelles arènes à mesure que votre prestige grimpe. Chaque victoire rapporte cartes, or et coffres : dépensez-les en niveaux de héros, nouveaux combattants et coffres plus rapides.

Si vous aimez le billard, la tactique au tour par tour, les auto-battlers, les puzzles de physique ou les collections de héros, cette arène de ricochets est faite pour vous.

Téléchargez Smash Arena et remportez votre premier combat de jetons en 30 secondes !
```

**Low-frequency keywords** (12):

`auto-battler de billard` · `billard au tour par tour` · `jeu de combat de billard` · `arène de ricochets` · `auto-battler physique` · `combat de jetons` · `jeux de collection de héros` · `tactique au billard` · `combat à rebonds` · `auto-battler d'arène` · `combattants de disque` · `smash arena`

---

### 12. ja-JP — Japanese

**Title** (21/30): Smash Arena: ビリヤードバトル

**Short description** (29/80):

```text
ビリヤード×オートバトラー。狙って跳ね返し、30秒で勝利！
```

**Full description** (550/4000):

```text
ビリヤードとオートバトラーが融合した『Smash Arena』。1つのショットで試合がひっくり返る、スピーディーなターン制PvPゲームです。

浮かぶアリーナで丸いファイターを狙って発射。壁に当てて跳ね返し、リコシェをつなげ、ヒーローの能力を発動して敵チームを粉砕しましょう。15～30秒で勝利し、ゴールド・カード・宝箱を手に入れて、そのまま次のバトルへ。

• 個性豊かな能力を持つ10人のヒーロー：タンク、スナイパー、ヒーラー、トリッカー
• 2v2、3v3、4v4のターン制バトル
• 物理ベースのショット：角度と跳ね返りが勝敗を決める
• 4人のヒーローデッキ、カード強化、4つのアリーナ
• 短時間で開く宝箱、デイリーホイール、即時報酬
• 指1本の操作、長いチュートリアルなし

デッキを組み、お気に入りのファイターを育て、名声を上げて新しいアリーナを解放。勝利するたびにカード、ゴールド、宝箱を獲得。ヒーローレベル、新しいファイター、宝箱の短縮に使いましょう。

ビリヤード、ターン制タクティクス、オートバトラー、物理パズル、ヒーロー収集が好きなら、このリコシェ・アリーナはあなたのためのゲームです。

Smash Arenaをダウンロードして、30秒で最初のチップバトルに勝利しよう！
```

**Low-frequency keywords** (12):

`ビリヤード オートバトラー` · `ターン制 ビリヤード` · `ビリヤード バトルゲーム` · `リコシェ アリーナ` · `物理 オートバトラー` · `チップバトル` · `ヒーロー収集ゲーム` · `ビリヤード 戦略` · `跳ね返りバトル` · `アリーナ オートバトラー` · `ディスクファイター` · `smash arena`

---

### 13. ko-KR — Korean

**Title** (18/30): Smash Arena: 당구 배틀

**Short description** (30/80):

```text
당구 × 오토배틀러. 조준하고 튕겨 30초 만에 승리!
```

**Full description** (548/4000):

```text
당구와 오토배틀러가 만난 Smash Arena. 단 한 번의 샷으로 경기 흐름을 뒤집는 빠른 턴제 PvP 게임입니다.

떠 있는 아레나에서 둥근 파이터를 조준해 발사하세요. 벽에 튕기고 연쇄 반사를 만들고, 영웅 능력을 터뜨려 적 팀을 부수세요. 15~30초 만에 승리하고 골드, 카드, 상자를 모은 뒤 바로 다음 전투로 달려가세요.

• 독특한 능력을 가진 10명의 영웅: 탱커, 저격수, 힐러, 트릭스터
• 2v2, 3v3, 4v4 턴제 전투
• 물리 기반 샷: 모든 각도와 반사가 중요
• 4영웅 덱, 카드 업그레이드, 4개 아레나
• 짧은 상자, 일일 룰렛, 즉시 보상
• 한 손가락 조작, 긴 튜토리얼 없음

덱을 만들고 좋아하는 파이터를 키우며 명성을 높여 새 아레나를 해금하세요. 승리할 때마다 카드, 골드, 상자를 얻습니다. 영웅 레벨, 새 파이터, 상자 단축에 사용하세요.

당구, 턴제 전술, 오토배틀러, 물리 퍼즐, 영웅 수집을 좋아한다면 이 리코셰 아레나는 당신을 위한 게임입니다.

Smash Arena를 다운로드하고 30초 만에 첫 칩 배틀을 승리하세요!
```

**Low-frequency keywords** (12):

`당구 오토배틀러` · `턴제 당구` · `당구 배틀 게임` · `리코셰 아레나` · `물리 오토배틀러` · `칩 배틀` · `영웅 수집 게임` · `당구 전략` · `튕기기 배틀` · `아레나 오토배틀러` · `디스크 파이터` · `smash arena`

---

### 14. zh-CN — Chinese (Simplified)

**Title** (17/30): Smash Arena: 台球对战

**Short description** (22/80):

```text
台球×自走棋：瞄准、弹射，30秒内击败对手！
```

**Full description** (408/4000):

```text
当台球遇上自走棋，就有了 Smash Arena——一款节奏明快的回合制 PvP 游戏，一记聪明的弹射就能扭转整场战斗。

在悬浮竞技场上瞄准并发射你的圆形战士。利用墙壁反弹、连锁弹射和英雄技能击溃敌方队伍。15–30 秒结束一局，收集金币、卡牌和宝箱，然后立刻进入下一场战斗。

• 10 位拥有独特技能的英雄：坦克、狙击手、治疗师和诡术师
• 2v2、3v3、4v4 回合制对战
• 物理弹射：每个角度和反弹都至关重要
• 4 英雄卡组、卡牌升级、4 张竞技场
• 短时间宝箱、每日转盘、即时奖励
• 单指操作，无需冗长教程

组建卡组，升级喜欢的战士，提升声望解锁新竞技场。每场胜利都会带来卡牌、金币和宝箱——用它们提升英雄等级、招募新战士、缩短宝箱时间。

如果你喜欢台球、回合制策略、自走棋、物理解谜或英雄收集，这座弹射竞技场就是为你而生。

下载 Smash Arena，30 秒赢下你的第一场棋子对战！
```

**Low-frequency keywords** (12):

`台球自走棋` · `回合制台球` · `台球对战游戏` · `弹射竞技场` · `物理自走棋` · `棋子对战` · `英雄收集游戏` · `台球策略` · `反弹对战` · `竞技场自走棋` · `圆盘战士` · `smash arena`

---

### 15. zh-TW — Chinese (Traditional)

**Title** (17/30): Smash Arena: 撞球對戰

**Short description** (22/80):

```text
撞球×自走棋：瞄準、彈射，30秒內擊敗對手！
```

**Full description** (408/4000):

```text
當撞球遇上自走棋，就有了 Smash Arena——一款節奏明快的回合制 PvP 遊戲，一記聰明的彈射就能扭轉整場戰鬥。

在懸浮競技場上瞄準並發射你的圓形戰士。利用牆壁反彈、連鎖彈射和英雄技能擊潰敵方隊伍。15–30 秒結束一局，收集金幣、卡牌和寶箱，然後立刻進入下一場戰鬥。

• 10 位擁有獨特技能的英雄：坦克、狙擊手、治療師和詭術師
• 2v2、3v3、4v4 回合制對戰
• 物理彈射：每個角度和反彈都至關重要
• 4 英雄牌組、卡牌升級、4 張競技場
• 短時間寶箱、每日轉盤、即時獎勵
• 單指操作，無需冗長教學

組建牌組，升級喜歡的戰士，提升聲望解鎖新競技場。每場勝利都會帶來卡牌、金幣和寶箱——用它們提升英雄等級、招募新戰士、縮短寶箱時間。

如果你喜歡撞球、回合制策略、自走棋、物理解謎或英雄收集，這座彈射競技場就是為你而生。

下載 Smash Arena，30 秒贏下你的第一場棋子對戰！
```

**Low-frequency keywords** (12):

`撞球自走棋` · `回合制撞球` · `撞球對戰遊戲` · `彈射競技場` · `物理自走棋` · `棋子對戰` · `英雄收集遊戲` · `撞球策略` · `反彈對戰` · `競技場自走棋` · `圓盤戰士` · `smash arena`

---

### 16. it-IT — Italian

**Title** (29/30): Smash Arena: Biliardo Tattico

**Short description** (62/80):

```text
Biliardo + auto battler: mira, rimbalza e vinci in 30 secondi.
```

**Full description** (1173/4000):

```text
Il biliardo incontra l'auto battler in Smash Arena, un gioco di battaglie a turni dove un tiro intelligente può ribaltare l'intero match.

Mira e lancia i tuoi combattenti rotondi sull'arena sospesa. Rimbalza sulle pareti, incatena i rimbalzi e attiva le abilità degli eroi per distruggere la squadra avversaria. Vinci in 15–30 secondi, raccogli oro, carte e forzieri, poi passa subito alla battaglia successiva.

• 10 eroi con abilità uniche: tank, cecchini, guaritori e imbroglioni
• Battaglie a turni 2v2, 3v3 e 4v4
• Tiri basati sulla fisica: ogni angolo e rimbalzo conta
• Mazzo da 4 eroi, carte potenziabili e 4 arene
• Forzieri brevi, ruota giornaliera e ricompense istantanee
• Controlli con un dito e nessun tutorial lungo

Costruisci il mazzo, potenzia i combattenti preferiti e sblocca nuove arene mentre il prestigio cresce. Ogni vittoria porta carte, oro e forzieri: spendili in livelli degli eroi, nuovi combattenti e forzieri più veloci.

Se ami il biliardo, la tattica a turni, gli auto battler, i puzzle di fisica o le collezioni di eroi, questa arena di rimbalzi è fatta per te.

Scarica Smash Arena e vinci la tua prima battaglia di pedine in 30 secondi!
```

**Low-frequency keywords** (12):

`auto battler biliardo` · `biliardo a turni` · `gioco battaglia biliardo` · `arena rimbalzi` · `auto battler fisico` · `battaglia di pedine` · `giochi collezione eroi` · `tattica biliardo` · `battaglia rimbalzi` · `auto battler arena` · `combattenti disco` · `smash arena`

---

### 17. pl-PL — Polish

**Title** (28/30): Smash Arena: Bilardowa Bitwa

**Short description** (61/80):

```text
Bilard + auto battler: celuj, odbijaj i wygrywaj w 30 sekund.
```

**Full description** (1166/4000):

```text
Bilard spotyka auto battlera w Smash Arena — szybkiej grze PvP turowanej, w której jeden celny strzał może odwrócić całą walkę.

Celuj i wystrzeliwuj swoich okrągłych wojowników po unoszącej się arenie. Odbijaj się od ścian, łącz rykoszety i uruchamiaj umiejętności bohaterów, aby rozbić drużynę przeciwnika. Wygrywaj w 15–30 sekund, zbieraj złoto, karty i skrzynki, a potem wskakuj do kolejnej bitwy.

• 10 bohaterów z unikalnymi umiejętnościami: czołgi, snajperzy, uzdrowiciele i spryciarze
• Turowe bitwy 2v2, 3v3 i 4v4
• Strzały oparte na fizyce: liczy się każdy kąt i odbicie
• Talia 4 bohaterów, ulepszanie kart i 4 areny
• Krótkie skrzynki, codzienne koło i natychmiastowe nagrody
• Sterowanie jednym palcem, bez długiego samouczka

Buduj talię, ulepszaj ulubionych wojowników i odblokowuj nowe areny wraz ze wzrostem prestiżu. Każde zwycięstwo daje karty, złoto i skrzynki — wydawaj je na poziomy bohaterów, nowych wojowników i szybsze skrzynki.

Jeśli lubisz bilard, turowe taktyki, auto battlery, łamigłówki fizyczne lub kolekcjonowanie bohaterów, ta arena rykoszetów jest dla Ciebie.

Pobierz Smash Arena i wygraj swoją pierwszą bitwę żetonów w 30 sekund!
```

**Low-frequency keywords** (12):

`auto battler bilardowy` · `turowy bilard` · `gra bitwa bilardowa` · `arena rykoszetów` · `fizyczny auto battler` · `bitwa żetonów` · `gry kolekcjonowanie bohaterów` · `taktyka bilardowa` · `bitwa odbić` · `arena auto battler` · `wojownicy dysków` · `smash arena`

---

### 18. vi-VN — Vietnamese

**Title** (28/30): Smash Arena: Bida Đấu Trường

**Short description** (59/80):

```text
Bida + auto battler: ngắm, bắn, nảy và thắng trong 30 giây.
```

**Full description** (1068/4000):

```text
Bida gặp auto battler trong Smash Arena — game PvP theo lượt nhanh, nơi một cú bắn khôn ngoan có thể lật ngược cả trận.

Ngắm và phóng những chiến binh tròn của bạn khắp đấu trường lơ lửng. Dội tường, tạo chuỗi nảy và kích hoạt kỹ năng anh hùng để đè bẹp đội đối thủ. Thắng trong 15–30 giây, thu vàng, thẻ và rương, rồi lao ngay vào trận tiếp theo.

• 10 anh hùng với kỹ năng độc đáo: xe tăng, bắn tỉa, hồi máu và lừa lọc
• Trận đấu theo lượt 2v2, 3v3 và 4v4
• Cú bắn theo vật lý: mọi góc và độ nảy đều quan trọng
• Bộ bài 4 anh hùng, nâng cấp thẻ và 4 đấu trường
• Rương ngắn, vòng quay hàng ngày và phần thưởng tức thì
• Điều khiển một ngón tay, không cần hướng dẫn dài

Xây bộ bài, nâng cấp chiến binh yêu thích và mở khóa đấu trường mới khi uy tín tăng. Mỗi chiến thắng mang lại thẻ, vàng và rương — dùng chúng để tăng cấp anh hùng, chiêu mộ chiến binh và rút ngắn rương.

Nếu bạn thích bida, chiến thuật theo lượt, auto battler, giải đố vật lý hoặc sưu tầm anh hùng, đấu trường nảy này dành cho bạn.

Tải Smash Arena và thắng trận đấu chip đầu tiên trong 30 giây!
```

**Low-frequency keywords** (12):

`auto battler bida` · `bida theo lượt` · `game đấu bida` · `đấu trường nảy` · `auto battler vật lý` · `trận đấu chip` · `game sưu tầm anh hùng` · `chiến thuật bida` · `trận đấu nảy` · `auto battler đấu trường` · `chiến binh đĩa` · `smash arena`

---

### 19. th — Thai

**Title** (28/30): Smash Arena: บิลเลียดแบทเทิล

**Short description** (56/80):

```text
บิลเลียด + Auto Battler: เล็ง ยิง สะท้อน ชนะใน 30 วินาที
```

**Full description** (880/4000):

```text
เมื่อบิลเลียดผสมกับ Auto Battler ใน Smash Arena เกม PvP ผลัดเทิร์นสุดไวที่ยิงดีเพียงครั้งเดียวก็พลิกทั้งแมตช์ได้

เล็งและยิงนักสู้ทรงกลมของคุณข้ามอารีน่าลอยฟ้า ใช้กำแพงสะท้อน สร้างคอมโบเด้ง และเปิดสกิลฮีโร่เพื่อทุบทีมศัตรู ชนะใน 15–30 วินาที เก็บทอง การ์ด และหีบ แล้วกระโดดเข้าสู่ศึกถัดไปทันที

• ฮีโร่ 10 ตัวพร้อมสกิลเฉพาะ: แทงค์, สไนเปอร์, ฮีลเลอร์ และตัวป่วน
• ศึกผลัดเทิร์น 2v2, 3v3 และ 4v4
• การยิงอิงฟิสิกส์: ทุกมุมและการสะท้อนสำคัญ
• เด็คฮีโร่ 4 ตัว อัปเกรดการ์ด และ 4 อารีน่า
• หีบสั้น วงล้อรายวัน และรางวัลทันที
• ควบคุมด้วยนิ้วเดียว ไม่มีบทช่วยสอนยาว

สร้างเด็ค อัปเลเวลนักสู้ที่ชอบ และปลดล็อกอารีน่าใหม่เมื่อชื่อเสียงเพิ่มขึ้น ทุกชัยชนะมอบการ์ด ทอง และหีบ — ใช้พัฒนาฮีโร่ จ้างนักสู้ใหม่ และเร่งหีบให้เร็วขึ้น

ถ้าคุณชอบบิลเลียด แท็กติกผลัดเทิร์น Auto Battler ปริศนาฟิสิกส์ หรือสะสมฮีโร่ อารีน่าเด้งนี้สร้างมาเพื่อคุณ

ดาวน์โหลด Smash Arena แล้วชนะศึกชิปแรกใน 30 วินาที!
```

**Low-frequency keywords** (12):

`บิลเลียด auto battler` · `บิลเลียดผลัดเทิร์น` · `เกมต่อสู้บิลเลียด` · `อารีน่าเด้ง` · `auto battler ฟิสิกส์` · `ศึกชิป` · `เกมสะสมฮีโร่` · `แท็กติกบิลเลียด` · `ศึกสะท้อน` · `auto battler อารีน่า` · `นักสู้ดิสก์` · `smash arena`

---

### 20. uk — Ukrainian

**Title** (25/30): Smash Arena: Битва кульок

**Short description** (66/80):

```text
Більярд + авто-батлер: цілься, рикошети та перемагай за 30 секунд.
```

**Full description** (1105/4000):

```text
Більярд зустрічає авто-батлер у Smash Arena — швидкій покроковій PvP-грі, де один влучний постріл може перевернути весь бій.

Прицілься і запусти своїх круглих бійців по ширяючій арені. Відскакуй від стін, вибудовуй ланцюжки рикошетів і активуй здібності героїв, щоб розбити команду супротивника. Перемагай за 15–30 секунд, збирай золото, картки та скрині — і одразу в наступний бій.

• 10 героїв з унікальними здібностями: танки, снайпери, цілителі та хитрюги
• Покрокові бої 2v2, 3v3 і 4v4
• Постріли на фізиці: важливий кожен кут і відскік
• Колода з 4 героїв, покращення карт і 4 арени
• Короткі скрині, щоденне колесо й миттєві нагороди
• Керування одним пальцем і без довгого туторіалу

Збирай колоду, прокачуй улюблених бійців і відкривай нові арени разом із престижем. Кожна перемога приносить картки, золото та скрині — витрачай їх на рівні героїв, нових бійців і швидші скрині.

Якщо тобі подобаються більярд, покрокова тактика, авто-батлери, фізичні головоломки чи колекціонування героїв, ця арена рикошетів створена для тебе.

Завантаж Smash Arena і виграй свою першу битву фішок за 30 секунд!
```

**Low-frequency keywords** (12):

`більярдний авто-батлер` · `покроковий більярд` · `гра битва фішок` · `арена рикошетів` · `фізичний авто-батлер` · `битва фішок` · `колекціонування героїв` · `тактика більярду` · `бій з відскоками` · `арена авто-батлер` · `дискові бійці` · `smash arena`

---

### 21. nl-NL — Dutch

**Title** (24/30): Smash Arena: Biljart PvP

**Short description** (57/80):

```text
Biljart + auto battler: mik, stuit en win in 30 seconden.
```

**Full description** (1137/4000):

```text
Biljart ontmoet auto battler in Smash Arena, een snelle turn-based PvP-game waarin één slim schot de hele strijd kan kantelen.

Mik en lanceer je ronde vechters over een zwevende arena. Kaats tegen de muren, keten ricochets en activeer heldenvaardigheden om het vijandelijke team te verpletteren. Win in 15–30 seconden, verzamel goud, kaarten en kisten en spring meteen naar het volgende gevecht.

• 10 helden met unieke vaardigheden: tanks, sluipschutters, genezers en trucjes
• Turn-based gevechten 2v2, 3v3 en 4v4
• Fysica-schoten: elke hoek en stuit telt
• Deck van 4 helden, kaartupgrades en 4 arena's
• Korte kisten, dagelijks rad en directe beloningen
• Besturing met één vinger, geen lange tutorial

Bouw je deck, level je favoriete vechters op en ontgrendel nieuwe arena's terwijl je prestige groeit. Elke overwinning levert kaarten, goud en kisten op — besteed ze aan heldenniveaus, nieuwe vechters en snellere kisten.

Hou je van biljart, turn-based tactiek, auto battlers, natuurkundepuzzels of helden verzamelen? Dan is deze ricochet-arena voor jou gemaakt.

Download Smash Arena en win je eerste chipgevecht in 30 seconden!
```

**Low-frequency keywords** (12):

`biljart auto battler` · `turn-based biljart` · `biljart gevechtsspel` · `ricochet arena` · `physics auto battler` · `chipgevecht` · `helden verzamelspel` · `biljart tactiek` · `stuitgevecht` · `arena auto battler` · `disc vechters` · `smash arena`

---

### 22. ms — Malay

**Title** (27/30): Smash Arena: Biliard Battle

**Short description** (63/80):

```text
Biliard + auto battler: bidik, lantun dan menang dalam 30 saat.
```

**Full description** (1149/4000):

```text
Biliard bertemu auto battler dalam Smash Arena, permainan PvP bergilir yang pantas di mana satu tembakan bijak boleh mengubah seluruh pertempuran.

Bidik dan lancarkan pejuang bulat anda merentasi arena terapung. Lantun dari dinding, rantaikan lantunan dan aktifkan kebolehan wira untuk menghancurkan pasukan lawan. Menang dalam 15–30 saat, kumpul emas, kad dan peti, kemudian terus masuk pertempuran seterusnya.

• 10 wira dengan kebolehan unik: kereta kebal, penembak tepat, penyembuh dan penipu
• Pertempuran bergilir 2v2, 3v3 dan 4v4
• Tembakan berasaskan fizik: setiap sudut dan lantunan penting
• Dek 4 wira, naik taraf kad dan 4 arena
• Peti masa singkat, roda harian dan ganjaran segera
• Kawalan satu jari tanpa tutorial panjang

Bina dek, tingkatkan pejuang kegemaran dan buka arena baharu apabila prestij meningkat. Setiap kemenangan memberi kad, emas dan peti — gunakan untuk tahap wira, pejuang baharu dan peti lebih pantas.

Jika anda suka biliard, taktik bergilir, auto battler, teka-teki fizik atau mengumpul wira, arena lantunan ini dicipta untuk anda.

Muat turun Smash Arena dan menangi pertempuran cip pertama anda dalam 30 saat!
```

**Low-frequency keywords** (12):

`auto battler biliard` · `biliard bergilir` · `permainan pertempuran biliard` · `arena lantunan` · `auto battler fizik` · `pertempuran cip` · `permainan kumpul wira` · `taktik biliard` · `pertempuran lantun` · `auto battler arena` · `pejuang cakera` · `smash arena`

---

### 23. fil — Filipino

**Title** (26/30): Smash Arena: Bilyar Battle

**Short description** (62/80):

```text
Bilyar + auto battler: umis, tumalbog at manalo sa 30 segundo.
```

**Full description** (1300/4000):

```text
Pinagsama ng Smash Arena ang bilyar at auto battler — isang mabilis na turn-based PvP game kung saan ang isang matalinong tira ay kayang baliktarin ang buong laban.

Umis at ilunsad ang iyong mga bilog na mandirigma sa lumulutang na arena. Tumalbog sa mga pader, gumawa ng sunod-sunod na ricochet at patakbuhin ang mga kakayahan ng bayani para durugin ang kalabang koponan. Manalo sa 15–30 segundo, mangolekta ng ginto, card at dibdib, at dumiretso sa susunod na laban.

• 10 bayani na may natatanging kakayahan: tank, sniper, healer at manloloko
• Turn-based na laban 2v2, 3v3 at 4v4
• Mga tira na batay sa physics: mahalaga ang bawat anggulo at pagtalbog
• Deck ng 4 na bayani, upgrade ng card at 4 na arena
• Maiikling dibdib, araw-araw na gulong at agarang gantimpala
• Isang daliring kontrol, walang mahabang tutorial

Buuin ang deck, i-level up ang paboritong mandirigma at i-unlock ang mga bagong arena habang tumataas ang prestihiyo. Bawat panalo ay nagbibigay ng card, ginto at dibdib — gastusin ang mga ito sa level ng bayani, bagong mandirigma at mas mabilis na dibdib.

Kung mahilig ka sa bilyar, turn-based tactics, auto battler, physics puzzle o pagkolekta ng bayani, para sa iyo ang ricochet arena na ito.

I-download ang Smash Arena at manalo sa iyong unang chip battle sa 30 segundo!
```

**Low-frequency keywords** (12):

`bilyar auto battler` · `turn-based bilyar` · `bilyar battle game` · `ricochet arena` · `physics auto battler` · `chip battle` · `hero collection games` · `bilyar tactics` · `bounce battle` · `arena auto battler` · `disc fighters` · `smash arena`

---

### 24. sv-SE — Swedish

**Title** (25/30): Smash Arena: Biljardduell

**Short description** (62/80):

```text
Biljard + auto battler: sikta, studsa och vinn på 30 sekunder.
```

**Full description** (1098/4000):

```text
Biljard möter auto battler i Smash Arena – ett snabbt turordningsbaserat PvP-spel där ett smart skott kan vända hela matchen.

Sikta och skjut iväg dina runda krigare över en svävande arena. Studsa mot väggarna, kedja ricocheter och aktivera hjältarnas förmågor för att krossa motståndarlaget. Vinn på 15–30 sekunder, samla guld, kort och kistor och hoppa direkt in i nästa strid.

• 10 hjältar med unika förmågor: tankar, prickskyttar, healers och lurifaxar
• Turordningsbaserade strider 2v2, 3v3 och 4v4
• Fysikbaserade skott: varje vinkel och studs räknas
• Deck med 4 hjältar, kortuppgraderingar och 4 arenor
• Korta kistor, dagligt hjul och direkta belöningar
• Enfingerkontroll, ingen lång tutorial

Bygg din deck, levla dina favoritkrigare och lås upp nya arenor när din prestige växer. Varje seger ger kort, guld och kistor – använd dem till hjältenivåer, nya krigare och snabbare kistor.

Om du gillar biljard, turordningstaktik, auto battlers, fysikpussel eller hjältesamlingar är den här ricochet-arenan gjord för dig.

Ladda ner Smash Arena och vinn din första chipstrid på 30 sekunder!
```

**Low-frequency keywords** (12):

`biljard auto battler` · `turordningsbaserad biljard` · `biljardstridsspel` · `ricochet arena` · `fysik auto battler` · `chipstrid` · `hjältesamlingsspel` · `biljardtaktik` · `studsstrid` · `arena auto battler` · `diskkrigare` · `smash arena`

---

### 25. da-DK — Danish

**Title** (24/30): Smash Arena: Billardduel

**Short description** (59/80):

```text
Billard + auto battler: sigt, studs og vind på 30 sekunder.
```

**Full description** (1080/4000):

```text
Billard møder auto battler i Smash Arena – et hurtigt turbaseret PvP-spil, hvor et smart skud kan vende hele kampen.

Sigt og skyd dine runde krigere af sted over en svævende arena. Studs mod væggene, kæd ricocheter sammen og aktivér heltenes evner for at knuse modstanderholdet. Vind på 15–30 sekunder, saml guld, kort og kister, og hop direkte videre til næste kamp.

• 10 helte med unikke evner: tanks, snigskytter, healere og snydepelse
• Turbaserede kampe 2v2, 3v3 og 4v4
• Fysikbaserede skud: hver vinkel og studs betyder noget
• Deck med 4 helte, kortopgraderinger og 4 arenaer
• Korte kister, dagligt hjul og øjeblikkelige belønninger
• Enfingerbetjening, ingen lang tutorial

Byg dit deck, level dine yndlingskrigere op, og lås nye arenaer op, mens din prestige vokser. Hver sejr giver kort, guld og kister – brug dem på helteniveauer, nye krigere og hurtigere kister.

Hvis du kan lide billard, turbaseret taktik, auto battlers, fysikpuslespil eller heltesamlinger, er denne ricochet-arena lavet til dig.

Download Smash Arena og vind din første chipkamp på 30 sekunder!
```

**Low-frequency keywords** (12):

`billard auto battler` · `turbaseret billard` · `billardkampspil` · `ricochet arena` · `fysik auto battler` · `chipkamp` · `heltesamlerspil` · `billardtaktik` · `studskamp` · `arena auto battler` · `diskkrigere` · `smash arena`

---

### 26. no-NO — Norwegian

**Title** (25/30): Smash Arena: Biljardduell

**Short description** (60/80):

```text
Biljard + auto battler: sikt, sprett og vinn på 30 sekunder.
```

**Full description** (1063/4000):

```text
Biljard møter auto battler i Smash Arena – et raskt turbasert PvP-spill der ett smart skudd kan snu hele kampen.

Sikt og skyt de runde krigerne dine over en svevende arena. Sprett mot veggene, kjede ricocheter og aktiver heltenes evner for å knuse motstanderlaget. Vinn på 15–30 sekunder, samle gull, kort og kister, og hopp rett inn i neste kamp.

• 10 helter med unike evner: tanker, snikskyttere, healere og lurendreiere
• Turbaserte kamper 2v2, 3v3 og 4v4
• Fysikkbaserte skudd: hver vinkel og sprett teller
• Deck med 4 helter, kortoppgraderinger og 4 arenaer
• Korte kister, daglig hjul og umiddelbare belønninger
• Enfingerkontroll, ingen lang opplæring

Bygg decket ditt, levle opp favorittkrigerne og lås opp nye arenaer etter hvert som prestisjen vokser. Hver seier gir kort, gull og kister – bruk dem på heltenivåer, nye krigere og raskere kister.

Hvis du liker biljard, turbasert taktikk, auto battlers, fysikkpuslespill eller heltesamlinger, er denne ricochet-arenaen laget for deg.

Last ned Smash Arena og vinn din første chipkamp på 30 sekunder!
```

**Low-frequency keywords** (12):

`biljard auto battler` · `turbasert biljard` · `biljardkampspill` · `ricochet arena` · `fysikk auto battler` · `chipkamp` · `heltesamlingsspill` · `biljardtaktikk` · `sprettkamp` · `arena auto battler` · `diskkrigere` · `smash arena`

---

### 27. fi-FI — Finnish

**Title** (29/30): Smash Arena: Biljarditaistelu

**Short description** (65/80):

```text
Biljardi + auto battler: tähtää, kimmoita ja voita 30 sekunnissa.
```

**Full description** (1198/4000):

```text
Biljardi kohtaa auto battlerin Smash Arenassa – nopeassa vuoropohjaisessa PvP-pelissä, jossa yksi älykäs laukaus voi kääntää koko ottelun.

Tähtää ja ammu pyöreät taistelijasi leijuvan areenan halki. Pomppaa seinistä, ketjuta ricochettejä ja käytä sankareiden kykyjä murskataksesi vastustajajoukkueen. Voita 15–30 sekunnissa, kerää kultaa, kortteja ja arkkoja ja hyppää suoraan seuraavaan taisteluun.

• 10 sankaria ainutlaatuisilla kyvyillä: tankit, tarkka-ampujat, parantajat ja huijarit
• Vuoropohjaiset taistelut 2v2, 3v3 ja 4v4
• Fysiikkapohjaiset laukaukset: jokainen kulma ja pomppu ratkaisee
• 4 sankarin pakka, korttipäivitykset ja 4 areenaa
• Lyhyet arkat, päivittäinen pyörä ja välittömät palkinnot
• Yhden sormen ohjaus, ei pitkää opasta

Rakenna pakkasi, kehitä suosikkitaistelijoitasi ja avaa uusia areenoita, kun maineesi kasvaa. Jokainen voitto tuo kortteja, kultaa ja arkkoja – käytä ne sankaritasoihin, uusiin taistelijoihin ja nopeampiin arkkoihin.

Jos pidät biljardista, vuoropohjaisesta taktiikasta, auto battlereista, fysiikkapulmatehtävistä tai sankareiden keräämisestä, tämä ricochet-areena on sinulle.

Lataa Smash Arena ja voita ensimmäinen chip-taistelusi 30 sekunnissa!
```

**Low-frequency keywords** (12):

`biljardi auto battler` · `vuoropohjainen biljardi` · `biljarditaistelupeli` · `ricochet areena` · `fysiikka auto battler` · `chip-taistelu` · `sankareiden keräilypelit` · `biljarditaktiikka` · `pompputaistelu` · `areena auto battler` · `kiekkojen taistelijat` · `smash arena`

---

### 28. cs-CZ — Czech

**Title** (29/30): Smash Arena: Kulečníkový duel

**Short description** (60/80):

```text
Kulečník + auto battler: miř, odrážej a vyhraj za 30 sekund.
```

**Full description** (1069/4000):

```text
Kulečník se potkává s auto battlerem ve Smash Areně – rychlé tahové PvP hře, kde jeden chytrý výstřel může obrátit celý zápas.

Zamiř a vystřel své kulaté bojovníky přes plovoucí arénu. Odrážej se od stěn, vytvářej řetězy ricochetů a spouštěj schopnosti hrdinů, abys rozdrtil soupeřův tým. Vyhraj za 15–30 sekund, posbírej zlato, karty a truhly a skoč rovnou do další bitvy.

• 10 hrdinů s jedinečnými schopnostmi: tanky, snipeři, léčitelé a trikaři
• Tahové bitvy 2v2, 3v3 a 4v4
• Výstřely na fyzice: záleží na každém úhlu i odrazu
• Balíček 4 hrdinů, vylepšování karet a 4 arény
• Krátké truhly, denní kolo a okamžité odměny
• Ovládání jedním prstem, žádný dlouhý tutoriál

Sestav balíček, vylepšuj oblíbené bojovníky a odemykej nové arény s rostoucí prestiží. Každé vítězství přináší karty, zlato a truhly – utrácej je za úrovně hrdinů, nové bojovníky a rychlejší truhly.

Pokud máš rád kulečník, tahovou taktiku, auto battlery, fyzikální hádanky nebo sbírání hrdinů, tahle aréna odrazů je pro tebe.

Stáhni Smash Arena a vyhraj svou první bitvu žetonů za 30 sekund!
```

**Low-frequency keywords** (12):

`kulečníkový auto battler` · `tahový kulečník` · `hra kulečníková bitva` · `aréna odrazů` · `fyzikální auto battler` · `bitva žetonů` · `hry se sbíráním hrdinů` · `kulečníková taktika` · `bitva odrazů` · `aréna auto battler` · `diskoví bojovníci` · `smash arena`

---

### 29. sk — Slovak

**Title** (29/30): Smash Arena: Biliardová bitka

**Short description** (60/80):

```text
Biliard + auto battler: mier, odrážaj a vyhraj za 30 sekúnd.
```

**Full description** (1097/4000):

```text
Biliard sa stretáva s auto battlerom v Smash Arene – rýchlej ťahovej PvP hre, kde jeden múdry výstrel môže obrátiť celý zápas.

Zamier a vystrel svojich okrúhlych bojovníkov cez plávajúcu arénu. Odrážaj sa od stien, vytváraj reťaze ricochetov a spúšťaj schopnosti hrdinov, aby si rozdrvil súperov tím. Vyhraj za 15–30 sekúnd, pozbieraj zlato, karty a truhly a skoč rovno do ďalšej bitky.

• 10 hrdinov s jedinečnými schopnosťami: tanky, sniperi, liečitelia a trikári
• Ťahové bitky 2v2, 3v3 a 4v4
• Výstrely na fyzike: záleží na každom uhle aj odraze
• Balíček 4 hrdinov, vylepšovanie kariet a 4 arény
• Krátke truhly, denné kolo a okamžité odmeny
• Ovládanie jedným prstom, žiadny dlhý tutorial

Zostav balíček, vylepšuj obľúbených bojovníkov a odomykaj nové arény s rastúcou prestížou. Každé víťazstvo prináša karty, zlato a truhly – min ich na úrovne hrdinov, nových bojovníkov a rýchlejšie truhly.

Ak máš rád biliard, ťahovú taktiku, auto battlery, fyzikálne hádanky alebo zbieranie hrdinov, táto aréna odrazov je pre teba.

Stiahni Smash Arena a vyhraj svoju prvú bitku žetónov za 30 sekúnd!
```

**Low-frequency keywords** (12):

`biliardový auto battler` · `ťahový biliard` · `hra biliardová bitka` · `aréna odrazov` · `fyzikálny auto battler` · `bitka žetónov` · `hry so zbieraním hrdinov` · `biliardová taktika` · `bitka odrazov` · `aréna auto battler` · `diskoví bojovníci` · `smash arena`

---

### 30. hu-HU — Hungarian

**Title** (26/30): Smash Arena: Biliárd csata

**Short description** (69/80):

```text
Biliárd + auto battler: célozz, pattints és nyerj 30 másodperc alatt.
```

**Full description** (1197/4000):

```text
A biliárd találkozik az auto battlerrel a Smash Arenában – egy gyors, körökre osztott PvP-játékban, ahol egyetlen okos lövés megfordíthatja az egész meccset.

Célozz és lődd ki kerek harcosaidat a lebegő arénán. Pattanj a falakról, fűzd össze a ricocheteket, és aktiváld a hősök képességeit az ellenfél csapatának szétzúzásához. Nyerj 15–30 másodperc alatt, gyűjts aranyat, kártyákat és ládákat, majd ugorj egyből a következő csatába.

• 10 hős egyedi képességekkel: tankok, mesterlövészek, gyógyítók és trükkösök
• Körökre osztott csaták 2v2, 3v3 és 4v4
• Fizikára épülő lövések: minden szög és pattanás számít
• 4 hősös pakli, kártyafejlesztések és 4 aréna
• Rövid ládák, napi kerék és azonnali jutalmak
• Egyujjas irányítás, hosszú tutorial nélkül

Építs paklit, fejleszd kedvenc harcosaidat, és nyisd meg az új arénákat, ahogy nő a presztízs. Minden győzelem kártyákat, aranyat és ládákat ad – költsd ezeket hősszintekre, új harcosokra és gyorsabb ládákra.

Ha szereted a biliárdot, a körökre osztott taktikát, az auto battlereket, a fizikai rejtvényeket vagy a hősgyűjtést, ez a ricochet-aréna neked készült.

Töltsd le a Smash Arena-t, és nyerd meg az első zsetoncsatádat 30 másodperc alatt!
```

**Low-frequency keywords** (12):

`biliárd auto battler` · `körökre osztott biliárd` · `biliárd csatajáték` · `ricochet aréna` · `fizikai auto battler` · `zsetoncsata` · `hősgyűjtős játékok` · `biliárd taktika` · `pattanó csata` · `aréna auto battler` · `korongharcosok` · `smash arena`

---

### 31. ro — Romanian

**Title** (24/30): Smash Arena: Biliard PvP

**Short description** (69/80):

```text
Biliard + auto battler: țintește, ricoșează și câștigă în 30 secunde.
```

**Full description** (1205/4000):

```text
Biliardul întâlnește auto battlerul în Smash Arena – un joc PvP rapid pe ture, în care o singură lovitură inteligentă poate întoarce tot meciul.

Țintește și lansează-ți luptătorii rotunzi pe o arenă plutitoare. Ricosează de pereți, înlănțuie ricoșeuri și activează abilitățile eroilor pentru a zdrobi echipa adversă. Câștigă în 15–30 de secunde, adună aur, cărți și cufere, apoi sari direct în următoarea bătălie.

• 10 eroi cu abilități unice: tancuri, lunetiști, vindecători și șmecheri
• Bătălii pe ture 2v2, 3v3 și 4v4
• Lovituri bazate pe fizică: fiecare unghi și ricoșeu contează
• Pachet de 4 eroi, upgrade-uri de cărți și 4 arene
• Cufere scurte, roata zilnică și recompense instantanee
• Control cu un deget, fără tutorial lung

Construiește-ți pachetul, crește-ți luptătorii preferați și deblochează arene noi pe măsură ce prestigiul crește. Fiecare victorie aduce cărți, aur și cufere – folosește-le pentru niveluri de eroi, luptători noi și cufere mai rapide.

Dacă îți plac biliardul, tactica pe ture, auto battlerele, puzzle-urile de fizică sau colecționarea de eroi, această arenă a ricoșeurilor este pentru tine.

Descarcă Smash Arena și câștigă prima bătălie de jetoane în 30 de secunde!
```

**Low-frequency keywords** (12):

`auto battler de biliard` · `biliard pe ture` · `joc bătălie de biliard` · `arenă de ricoșeuri` · `auto battler fizic` · `bătălie de jetoane` · `jocuri cu colecție de eroi` · `tactică de biliard` · `bătălie cu ricoșeuri` · `arenă auto battler` · `luptători pe disc` · `smash arena`

---

### 32. bg — Bulgarian

**Title** (27/30): Smash Arena: Билярдна битка

**Short description** (67/80):

```text
Билярд + авто батлър: прицели се, рикоширай и победи за 30 секунди.
```

**Full description** (1118/4000):

```text
Билярдът среща авто батлъра в Smash Arena – бърза PvP игра на ходове, в която един умен изстрел може да обърне целия мач.

Прицели се и изстреляй кръглите си бойци през летящата арена. Отскачай от стените, свързвай рикошети и задействай способностите на героите, за да смажеш противниковия отбор. Побеждавай за 15–30 секунди, събирай злато, карти и сандъци и скачай направо в следващата битка.

• 10 героя с уникални способности: танкове, снайперисти, лечители и хитреци
• Битки на ходове 2v2, 3v3 и 4v4
• Изстрели с физика: всеки ъгъл и отскок имат значение
• Тесте от 4 героя, ъпгрейди на карти и 4 арени
• Кратки сандъци, дневно колело и мигновени награди
• Управление с един пръст, без дълъг урок

Сглоби тесте, развивай любимите си бойци и отключвай нови арени с нарастването на престижа. Всяка победа носи карти, злато и сандъци – изразходвай ги за нива на героите, нови бойци и по-бързи сандъци.

Ако обичаш билярд, тактика на ходове, авто батлъри, физически пъзели или колекциониране на герои, тази арена на рикошетите е създадена за теб.

Изтегли Smash Arena и спечели първата си битка с чипове за 30 секунди!
```

**Low-frequency keywords** (12):

`билярден авто батлър` · `билярд на ходове` · `игра билярдна битка` · `арена на рикошетите` · `физически авто батлър` · `битка с чипове` · `игри с колекциониране на герои` · `билярдна тактика` · `битка с отскоци` · `арена авто батлър` · `дискови бойци` · `smash arena`

---

### 33. el-GR — Greek

**Title** (28/30): Smash Arena: Μάχη Μπιλιάρδου

**Short description** (65/80):

```text
Μπιλιάρδο + auto battler: σημάδεψε, αναπήδησε, νίκησε σε 30 δευτ.
```

**Full description** (1251/4000):

```text
Το μπιλιάρδο συναντά το auto battler στο Smash Arena – ένα γρήγορο turn-based PvP παιχνίδι όπου μία έξυπνη βολή μπορεί να ανατρέψει όλο τον αγώνα.

Σημάδεψε και εκτόξευσε τους στρογγυλούς μαχητές σου στην ιπτάμενη αρένα. Αναπήδησε από τους τοίχους, αλυσίδωσε ριμπάουντ και ενεργοποίησε τις ικανότητες των ηρώων για να διαλύσεις την αντίπαλη ομάδα. Νίκησε σε 15–30 δευτερόλεπτα, μάζεψε χρυσό, κάρτες και σεντούκια και πήδα κατευθείαν στην επόμενη μάχη.

• 10 ήρωες με μοναδικές ικανότητες: τανκ, ελεύθεροι σκοπευτές, θεραπευτές και πονηροί
• Μάχες με σειρά 2v2, 3v3 και 4v4
• Βολές με φυσική: κάθε γωνία και αναπήδηση μετράει
• Τράπουλα 4 ηρώων, αναβαθμίσεις καρτών και 4 αρένες
• Σύντομα σεντούκια, καθημερινός τροχός και άμεσες ανταμοιβές
• Έλεγχος με ένα δάχτυλο, χωρίς μεγάλο tutorial

Χτίσε την τράπουλά σου, ανέβασε επίπεδο τους αγαπημένους μαχητές και ξεκλείδωσε νέες αρένες καθώς μεγαλώνει το κύρος σου. Κάθε νίκη δίνει κάρτες, χρυσό και σεντούκια – ξόδεψέ τα σε επίπεδα ηρώων, νέους μαχητές και γρηγορότερα σεντούκια.

Αν σου αρέσουν το μπιλιάρδο, η τακτική με σειρά, τα auto battlers, τα φυσικά παζλ ή η συλλογή ηρώων, αυτή η αρένα αναπηδήσεων είναι για σένα.

Κατέβασε το Smash Arena και κέρδισε την πρώτη σου μάχη μαρκών σε 30 δευτερόλεπτα!
```

**Low-frequency keywords** (12):

`auto battler μπιλιάρδου` · `μπιλιάρδο με σειρά` · `παιχνίδι μάχης μπιλιάρδου` · `αρένα αναπηδήσεων` · `φυσικό auto battler` · `μάχη μαρκών` · `παιχνίδια συλλογής ηρώων` · `τακτική μπιλιάρδου` · `μάχη αναπηδήσεων` · `αρένα auto battler` · `μαχητές δίσκων` · `smash arena`

---

### 34. iw-IL — Hebrew

**Title** (24/30): Smash Arena: קרב ביליארד

**Short description** (50/80):

```text
ביליארד + אוטו-בטלר: כוון, הקפץ ונצח תוך 30 שניות.
```

**Full description** (896/4000):

```text
ביליארד פוגש אוטו-בטלר ב-Smash Arena – משחק PvP מהיר בתורות שבו זריקה חכמה אחת יכולה להפוך את כל הקרב.

כוון ושגר את הלוחמים העגולים שלך על פני זירה מרחפת. החזר מהקירות, שרשר ריקושטים והפעל יכולות גיבורים כדי לרסק את הקבוצה היריבה. נצח ב-15–30 שניות, אסוף זהב, קלפים ותיבות, וקפוץ ישר לקרב הבא.

• 10 גיבורים עם יכולות ייחודיות: טנקים, צלפים, מרפאים וערמומיים
• קרבות בתורות 2v2, 3v3 ו-4v4
• זריקות מבוססות פיזיקה: כל זווית והקפצה קובעות
• חפיסת 4 גיבורים, שדרוגי קלפים ו-4 זירות
• תיבות קצרות, גלגל יומי ופרסים מיידיים
• שליטה באצבע אחת, בלי מדריך ארוך

בנה חפיסה, שדרג את הלוחמים האהובים ופתח זירות חדשות כשהיוקרה שלך עולה. כל ניצחון מביא קלפים, זהב ותיבות – השקע אותם ברמות גיבורים, לוחמים חדשים ותיבות מהירות יותר.

אם אתה אוהב ביליארד, טקטיקה בתורות, אוטו-בטלרים, חידות פיזיקה או איסוף גיבורים, זירת הריקושט הזו נבנתה בשבילך.

הורד את Smash Arena ונצח את קרב האסימונים הראשון שלך ב-30 שניות!
```

**Low-frequency keywords** (12):

`אוטו-בטלר ביליארד` · `ביליארד בתורות` · `משחק קרב ביליארד` · `זירת ריקושט` · `אוטו-בטלר פיזיקלי` · `קרב אסימונים` · `משחקי איסוף גיבורים` · `טקטיקת ביליארד` · `קרב הקפצות` · `זירת אוטו-בטלר` · `לוחמי דיסק` · `smash arena`

---

### 35. fa-IR — Persian

**Title** (25/30): Smash Arena: نبرد بیلیارد

**Short description** (59/80):

```text
بیلیارد + اتوباتلر: نشانه بگیر، کمانه کن و در ۳۰ ثانیه ببر.
```

**Full description** (1023/4000):

```text
بیلیارد و اتوباتلر در Smash Arena به هم می‌رسند؛ یک بازی PvP نوبتی و سریع که یک ضربه هوشمند می‌تواند کل مسابقه را برگرداند.

نشانه بگیر و جنگنده‌های گردت را روی میدان شناور پرتاب کن. از دیوارها کمانه کن، ضربه‌های زنجیره‌ای بساز و توانایی قهرمان‌ها را فعال کن تا تیم حریف را خرد کنی. در ۱۵ تا ۳۰ ثانیه ببر، طلا، کارت و جعبه جمع کن و مستقیم به نبرد بعدی بپر.

• ۱۰ قهرمان با توانایی‌های منحصربه‌فرد: تانک، تک‌تیرانداز، درمانگر و حیله‌گر
• نبردهای نوبتی 2v2، 3v3 و 4v4
• ضربه‌های فیزیکی: هر زاویه و کمانه مهم است
• دسته ۴ قهرمانی، ارتقای کارت و ۴ میدان
• جعبه‌های کوتاه، گردونه روزانه و پاداش فوری
• کنترل با یک انگشت، بدون آموزش طولانی

دسته‌ات را بساز، جنگنده‌های محبوبت را ارتقا بده و با بالا رفتن اعتبار، میدان‌های جدید را باز کن. هر پیروزی کارت، طلا و جعبه می‌دهد — آن‌ها را خرج سطح قهرمان‌ها، جنگنده‌های جدید و جعبه‌های سریع‌تر کن.

اگر عاشق بیلیارد، تاکتیک نوبتی، اتوباتلر، معماهای فیزیکی یا جمع‌آوری قهرمان هستی، این میدان کمانه برای تو ساخته شده است.

Smash Arena را دانلود کن و اولین نبرد چیپ خود را در ۳۰ ثانیه ببر!
```

**Low-frequency keywords** (12):

`اتوباتلر بیلیارد` · `بیلیارد نوبتی` · `بازی نبرد بیلیارد` · `میدان کمانه` · `اتوباتلر فیزیکی` · `نبرد چیپ` · `بازی جمع‌آوری قهرمان` · `تاکتیک بیلیارد` · `نبرد کمانه` · `میدان اتوباتلر` · `جنگنده‌های دیسک` · `smash arena`

---

### 36. ur — Urdu

**Title** (23/30): Smash Arena: بلیئرڈ جنگ

**Short description** (53/80):

```text
بلیئرڈ + آٹو بیٹلر: نشانہ لگائیں، 30 سیکنڈ میں جیتیں!
```

**Full description** (1012/4000):

```text
Smash Arena میں بلیئرڈ اور آٹو بیٹلر ملتے ہیں — ایک تیز ٹرن بیسڈ PvP گیم، جہاں ایک ہوشیار شاٹ پورا مقابلہ پلٹ سکتا ہے۔

اپنے گول جنگجوؤں کو تیرتے ہوئے میدان میں نشانہ لگا کر چھوڑیں۔ دیواروں سے اچھالیں، ریکوشے کی زنجیریں بنائیں اور ہیروز کی صلاحیتیں چلا کر مخالف ٹیم کو کچلیں۔ 15–30 سیکنڈ میں جیتیں، سونا، کارڈز اور صندوق جمع کریں، پھر سیدھے اگلی لڑائی میں چھلانگ لگائیں۔

• منفرد صلاحیتوں والے 10 ہیرو: ٹینک، سنائپر، ہیلر اور چالاک
• 2v2، 3v3 اور 4v4 ٹرن بیسڈ لڑائیاں
• فزکس پر مبنی شاٹس: ہر زاویہ اور ریکوشے اہم ہے
• 4 ہیروز کا ڈیک، کارڈ اپ گریڈ اور 4 میدان
• مختصر صندوق، روزانہ پہیہ اور فوری انعامات
• ایک انگلی کا کنٹرول، لمبا ٹیوٹوریل نہیں

اپنا ڈیک بنائیں، پسندیدہ جنگجوؤں کو لیول اپ کریں اور وقار بڑھنے پر نئے میدان کھولیں۔ ہر جیت کارڈز، سونا اور صندوق دیتی ہے — انہیں ہیرو لیول، نئے جنگجو اور تیز صندوق پر خرچ کریں۔

اگر آپ کو بلیئرڈ، ٹرن بیسڈ ٹیکٹکس، آٹو بیٹلر، فزکس پہیلیاں یا ہیرو جمع کرنا پسند ہے، تو یہ ریکوشے میدان آپ کے لیے ہے۔

Smash Arena ڈاؤن لوڈ کریں اور 30 سیکنڈ میں اپنی پہلی چپ لڑائی جیتیں!
```

**Low-frequency keywords** (12):

`بلیئرڈ آٹو بیٹلر` · `ٹرن بیسڈ بلیئرڈ` · `بلیئرڈ جنگ گیم` · `ریکوشے میدان` · `فزکس آٹو بیٹلر` · `چپ لڑائی` · `ہیرو جمع کرنے کے گیمز` · `بلیئرڈ ٹیکٹکس` · `باؤنس لڑائی` · `میدان آٹو بیٹلر` · `ڈسک فائٹرز` · `smash arena`

---

### 37. bn-BD — Bengali (Bangladesh)

**Title** (29/30): Smash Arena: বিলিয়ার্ড যুদ্ধ

**Short description** (58/80):

```text
বিলিয়ার্ড + অটো ব্যাটলার: নিশানা করুন, ৩০ সেকেন্ডে জিতুন।
```

**Full description** (1062/4000):

```text
Smash Arena-তে বিলিয়ার্ড আর অটো ব্যাটলারের মিলন — দ্রুতগতির টার্ন-বেজড PvP গেম, যেখানে একটি বুদ্ধিমান শট পুরো লড়াই ঘুরিয়ে দিতে পারে।

আপনার গোলাকার যোদ্ধাদের ভাসমান অ্যারেনায় নিশানা করে ছুড়ে দিন। দেয়ালে লাফিয়ে রিকোশে তৈরি করুন, চেইন শট করুন এবং হিরোদের ক্ষমতা চালিয়ে শত্রু দলকে ভেঙে দিন। ১৫–৩০ সেকেন্ডে জিতুন, সোনা, কার্ড আর চেস্ট সংগ্রহ করুন, তারপর সরাসরি পরের লড়াইয়ে ঝাঁপ দিন।

• অনন্য ক্ষমতাসম্পন্ন ১০ হিরো: ট্যাংক, স্নাইপার, হিলার আর ধূর্ত
• 2v2, 3v3 আর 4v4 টার্ন-বেজড লড়াই
• ফিজিক্সভিত্তিক শট: প্রতিটি কোণ আর রিকোশে গুরুত্বপূর্ণ
• ৪ হিরোর ডেক, কার্ড আপগ্রেড আর ৪টি অ্যারেনা
• ছোট চেস্ট, দৈনিক চাকা আর তাৎক্ষণিক পুরস্কার
• এক আঙুলের নিয়ন্ত্রণ, লম্বা টিউটোরিয়াল নেই

ডেক সাজান, প্রিয় যোদ্ধাদের লেভেল আপ করুন আর প্রেস্টিজ বাড়ার সঙ্গে নতুন অ্যারেনা খুলুন। প্রতিটি জয় কার্ড, সোনা আর চেস্ট দেয় — হিরো লেভেল, নতুন যোদ্ধা আর দ্রুত চেস্ট খুলতে সেগুলো খরচ করুন।

বিলিয়ার্ড, টার্ন-বেজড ট্যাকটিক্স, অটো ব্যাটলার, ফিজিক্স পাজল বা হিরো সংগ্রহ ভালোবাসলে এই রিকোশে অ্যারেনা আপনার জন্য।

Smash Arena ডাউনলোড করুন আর ৩০ সেকেন্ডে আপনার প্রথম চিপ লড়াই জিতুন!
```

**Low-frequency keywords** (12):

`বিলিয়ার্ড অটো ব্যাটলার` · `টার্ন-বেজড বিলিয়ার্ড` · `বিলিয়ার্ড লড়াই গেম` · `রিকোশে অ্যারেনা` · `ফিজিক্স অটো ব্যাটলার` · `চিপ লড়াই` · `হিরো সংগ্রহ গেম` · `বিলিয়ার্ড ট্যাকটিক্স` · `বাউন্স লড়াই` · `অ্যারেনা অটো ব্যাটলার` · `ডিস্ক ফাইটার` · `smash arena`

---

### 38. ta-IN — Tamil

**Title** (29/30): Smash Arena: பில்லியர்டு போர்

**Short description** (62/80):

```text
பில்லியர்டு + ஆட்டோ பேட்டிலர்: குறிபார், 30 வினாடியில் வெற்றி!
```

**Full description** (1245/4000):

```text
பில்லியர்டும் ஆட்டோ பேட்டிலரும் Smash Arena-வில் சந்திக்கின்றன — ஒரு புத்திசாலித்தனமான ஷாட் முழுப் போரையும் திருப்பக்கூடிய வேகமான டர்ன்-பேஸ்டு PvP விளையாட்டு.

உங்கள் வட்ட வீரர்களை மிதக்கும் அரீனாவில் குறிபார்த்து ஏவுங்கள். சுவர்களில் எதிரொலித்து, தொடர் ரிக்கோஷேக்களை உருவாக்கி, ஹீரோ திறன்களை இயக்கி எதிரணியை நொறுக்குங்கள். 15–30 வினாடிகளில் வெற்றி பெறுங்கள், தங்கம், கார்டுகள், பெட்டிகளைச் சேகரித்து அடுத்த போருக்குள் பாயுங்கள்.

• தனித்துவமான திறன்களுடன் 10 ஹீரோக்கள்: டேங்க், ஸ்னைப்பர், ஹீலர் மற்றும் தந்திரக்காரர்
• 2v2, 3v3, 4v4 டர்ன்-பேஸ்டு போர்கள்
• இயற்பியல் அடிப்படையிலான ஷாட்கள்: ஒவ்வொரு கோணமும் ரிக்கோஷேயும் முக்கியம்
• 4 ஹீரோ டெக், கார்டு மேம்பாடுகள் மற்றும் 4 அரீனாக்கள்
• குறுகிய பெட்டிகள், தினசரி சக்கரம் மற்றும் உடனடி பரிசுகள்
• ஒரு விரல் கட்டுப்பாடு, நீண்ட டுடோரியல் இல்லை

டெக்கை உருவாக்கி, விருப்பமான வீரர்களை மேம்படுத்தி, மதிப்பு உயரும்போது புதிய அரீனாக்களைத் திறங்கள். ஒவ்வொரு வெற்றியும் கார்டுகள், தங்கம், பெட்டிகளைத் தரும் — அவற்றை ஹீரோ நிலைகள், புதிய வீரர்கள், வேகமான பெட்டிகளுக்குச் செலவிடுங்கள்.

பில்லியர்டு, டர்ன்-பேஸ்டு டேக்டிக்ஸ், ஆட்டோ பேட்டிலர், இயற்பியல் புதிர்கள் அல்லது ஹீரோ சேகரிப்பு பிடித்தால், இந்த ரிக்கோஷே அரீனா உங்களுக்கானது.

Smash Arena-ஐ பதிவிறக்கி 30 வினாடிகளில் உங்கள் முதல் சிப் போரில் வெல்லுங்கள்!
```

**Low-frequency keywords** (12):

`பில்லியர்டு ஆட்டோ பேட்டிலர்` · `டர்ன் பேஸ்டு பில்லியர்டு` · `பில்லியர்டு போர் விளையாட்டு` · `ரிக்கோஷே அரீனா` · `இயற்பியல் ஆட்டோ பேட்டிலர்` · `சிப் போர்` · `ஹீரோ சேகரிப்பு விளையாட்டு` · `பில்லியர்டு டேக்டிக்ஸ்` · `பவுன்ஸ் போர்` · `அரீனா ஆட்டோ பேட்டிலர்` · `டிஸ்க் ஃபைட்டர்கள்` · `smash arena`

---

### 39. te-IN — Telugu

**Title** (29/30): Smash Arena: బిలియర్డ్ యుద్ధం

**Short description** (65/80):

```text
బిలియర్డ్ + ఆటో బ్యాట్లర్: లక్ష్యంగా చూడండి, 30 సెకన్లలో గెలవండి!
```

**Full description** (1119/4000):

```text
బిలియర్డ్ మరియు ఆటో బ్యాట్లర్ Smash Arenaలో కలుస్తాయి — ఒక తెలివైన షాట్ మొత్తం పోరును తిప్పగలిగే వేగవంతమైన టర్న్-బేస్డ్ PvP గేమ్.

మీ గుండ్రని యోధులను తేలియాడే అరేనాలో లక్ష్యంగా చూసి ప్రయోగించండి. గోడలపై బౌన్స్ చేయించి, వరుస రికోషేలు సృష్టించి, హీరో సామర్థ్యాలను ప్రయోగించి ప్రత్యర్థి జట్టును చితకొట్టండి. 15–30 సెకన్లలో గెలవండి, బంగారం, కార్డులు, పెట్టెలు సేకరించి నేరుగా తదుపరి పోరుకు దిగండి.

• ప్రత్యేక సామర్థ్యాలున్న 10 హీరోలు: ట్యాంకులు, స్నైపర్లు, హీలర్లు, మాయాజాలగాళ్లు
• 2v2, 3v3, 4v4 టర్న్-బేస్డ్ పోరులు
• భౌతిక శాస్త్ర ఆధారిత షాట్లు: ప్రతి కోణం, బౌన్స్ ముఖ్యం
• 4 హీరోల డెక్, కార్డు అప్గ్రేడ్లు, 4 అరేనాలు
• చిన్న పెట్టెలు, రోజువారీ చక్రం, తక్షణ బహుమతులు
• ఒక వేలు నియంత్రణ, పొడవైన ట్యుటోరియల్ లేదు

డెక్ నిర్మించండి, ఇష్టమైన యోధులను లెవల్ అప్ చేయండి, ప్రతిష్ఠ పెరిగే కొద్దీ కొత్త అరేనాలు తెరవండి. ప్రతి విజయం కార్డులు, బంగారం, పెట్టెలు ఇస్తుంది — వాటిని హీరో లెవల్స్, కొత్త యోధులు, వేగవంతమైన పెట్టెలకు ఖర్చు చేయండి.

బిలియర్డ్, టర్న్-బేస్డ్ టాక్టిక్స్, ఆటో బ్యాట్లర్, ఫిజిక్స్ పజిల్స్ లేదా హీరో సేకరణ ఇష్టమైతే, ఈ రికోషే అరేనా మీ కోసమే.

Smash Arena డౌన్లోడ్ చేయండి, 30 సెకన్లలో మీ మొదటి చిప్ పోరులో గెలవండి!
```

**Low-frequency keywords** (12):

`బిలియర్డ్ ఆటో బ్యాట్లర్` · `టర్న్ బేస్డ్ బిలియర్డ్` · `బిలియర్డ్ పోరు గేమ్` · `రికోషే అరేనా` · `ఫిజిక్స్ ఆటో బ్యాట్లర్` · `చిప్ పోరు` · `హీరో సేకరణ గేమ్స్` · `బిలియర్డ్ టాక్టిక్స్` · `బౌన్స్ పోరు` · `అరేనా ఆటో బ్యాట్లర్` · `డిస్క్ ఫైటర్స్` · `smash arena`

---

### 40. sw — Swahili

**Title** (28/30): Smash Arena: Vita ya Biliadi

**Short description** (62/80):

```text
Biliadi + auto battler: lenga, ruka na ushinde kwa sekunde 30.
```

**Full description** (1216/4000):

```text
Biliadi inakutana na auto battler katika Smash Arena — mchezo wa haraka wa PvP wa zamu ambapo mpigo mmoja mahiri unaweza kubadilisha pambano zima.

Lenga na urushe wapiganaji wako wa mviringo kwenye uwanja unaoelea. Ruka kutoka kwenye kuta, unganisha ricochet na uwashe uwezo wa mashujaa ili kuvunja timu ya mpinzani. Shinda kwa sekunde 15–30, kusanya dhahabu, kadi na sanduku, kisha ruka moja kwa moja kwenye pambano linalofuata.

• Mashujaa 10 wenye uwezo wa kipekee: tanki, sniper, waponyaji na wajanja
• Mapambano ya zamu 2v2, 3v3 na 4v4
• Mapigo ya fizikia: kila pembe na mruko ni muhimu
• Deki ya mashujaa 4, uboreshaji wa kadi na uwanja 4
• Masanduku ya muda mfupi, gurudumu la kila siku na zawadi za papo hapo
• Udhibiti wa kidole kimoja, hakuna mafunzo marefu

Jenga deki, pandisha wapiganaji unaowapenda na fungua uwanja mpya kadri heshima yako inavyoongezeka. Kila ushindi huleta kadi, dhahabu na masanduku — zitumie kwa viwango vya mashujaa, wapiganaji wapya na masanduku ya haraka.

Ikiwa unapenda biliadi, mbinu za zamu, auto battler, mafumbo ya fizikia au kukusanya mashujaa, uwanja huu wa ricochet umeundwa kwa ajili yako.

Pakua Smash Arena na ushinde pambano lako la kwanza la chipu kwa sekunde 30!
```

**Low-frequency keywords** (12):

`auto battler ya biliadi` · `biliadi ya zamu` · `mchezo wa pambano la biliadi` · `uwanja wa ricochet` · `auto battler ya fizikia` · `pambano la chipu` · `michezo ya kukusanya mashujaa` · `mbinu za biliadi` · `pambano la mruko` · `uwanja wa auto battler` · `wapiganaji wa diski` · `smash arena`

---
