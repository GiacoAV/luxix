# Localization - the NOVAX9 site

> **Name:** From 2026-12-23 the project is renamed LUXIX (written LuxIX on the web), with a direction focused on
> LUMIX: its own interface and bespoke features. This document keeps the name NOVAX9 as written. **On the site, write
> LuxIX in every language**; keep NOVAX9 only where the text names what a built camera shows (builds up to 0.3.1):
> the version label (NOVAX9 0.3.1, NOVAX9 0.3.x), the SETTINGS row About NOVAX9, quoted screen text.

> Status: living. Last reviewed: 2026-12-23.

This page is the single source for the site's languages: which languages exist, how a page is built in each, the
rules every translation follows, and the shared glossary. The camera's own menu languages are a separate track
(0.3.2: Vietnamese first, then Chinese + Japanese); they will reuse this glossary.

## 1. Languages

| Code | Name | Folder | `<html lang>` | Coverage | Translated by | Native review |
|---|---|---|---|---|---|---|
| `en` | English | `/` | `en` | source | the maintainer | - |
| `vi` | Tiếng Việt | `/vi/` | `vi` | every page | the maintainer | yes (the maintainer) |
| `ja` | 日本語 | `/ja/` | `ja` | every page; the changelog has the newest release only | AI, from the English, with the glossary below; closed-room audit 2026-12-18 | not yet - corrections welcome |
| `zh` | 简体中文 | `/zh/` | `zh-Hans` | every page; the changelog has the newest release only | AI, from the English, with the glossary below; closed-room audit 2026-12-18 | not yet - corrections welcome |
| `fr` | Français | `/fr/` | `fr` | every page; the changelog has the newest release only | AI, from the English, with the glossary below; closed-room review 2026-12-18 | not yet - corrections welcome |
| `it` | Italiano | `/it/` | `it` | every page; the changelog has the newest release only | AI, from the English, with the glossary below; closed-room review 2026-12-18 | not yet - corrections welcome |
| `ru` | Русский | `/ru/` | `ru` | every page; the changelog has the newest release only | AI, from the English, with the glossary below; closed-room review 2026-12-18 | not yet - corrections welcome |
| `uk` | Українська | `/uk/` | `uk` | every page; the changelog has the newest release only | AI, from the English, with the glossary below; closed-room review 2026-12-18 | not yet - corrections welcome |
| `es` | Español | `/es/` | `es` | every page; the changelog has the newest release only | AI, from the English, with the glossary below; closed-room review 2026-12-18 | not yet - corrections welcome |
| `de` | Deutsch | `/de/` | `de` | every page; the changelog has the newest release only | AI, from the English, with the glossary below | not yet - corrections welcome |

Menu order: English first, then each language by its own name (Deutsch, Español, Français, Italiano, Tiếng Việt, Русский,
Українська, 日本語, 简体中文; Latin names A-Z, then Cyrillic, then CJK). Simplified Chinese only (no Traditional yet). German addresses the reader as Sie and spells with ß; French
uses vous; Russian and Ukrainian use вы / ви (lowercase); Spanish uses usted. French and Italian were added for the largest audiences the site had no
language for (Analytics 2026-12-18: Italy 79, France 62 users); Russian for the size of the Russian-speaking market, Ukrainian and
Spanish (owner, 2026-12-18).

2026-12-23: the plain-language rewrite of the site (about 120 new or changed strings per language) was translated
from the English by AI in all nine languages, Vietnamese included, with the rules and the glossary below, then checked
with check-i18n, the site build and phone screenshots in each language. Corrections are welcome.

## 2. How a page is built

- Edit pages only in `site/`. Each page carries its text in `window.I18N = { en:{...}, vi:{...}, ..., ru:{...} }` (one block per language)
  next to the markup, so one fact is changed in every language in one place. Shared footer and menu strings live in
  `site/_foot.js`.
- `python3 tools/build-site.py` renders every page once per language into `_site/` (English at the root, the others
  in their folder; GitHub Actions publishes it), with the language menu, hreflang, canonical, `og:locale`, per-language JSON-LD and `sitemap.xml`.
  `--check` fails when a published file is stale or broken.
- Markup hooks: `data-i="key"` fills an element (a value with `<` is HTML, anything else text);
  `data-i-ATTR="key"` fills an attribute (`data-i-alt`, `data-i-aria-label`, `data-i-title`, `data-i-content`).
  `<title>`, the meta description and the social cards come from `meta-title` / `meta-desc` (`og-title` /
  `og-desc` when the social text is shorter).
- Only the changelog may be partial: a key a language lacks stays English and is marked `lang="en"`; the
  `cl-older` line says so. While more than half of it is English in a language, that language's changelog is
  `noindex` and out of hreflang and the sitemap (the build decides; translating it brings it back).
- Search snippets: `meta-title` at most 65 display width and naming the page, NOVAX9 and the GX9; `meta-desc` 110-160
  (CJK characters count 2); no release numbers in the home description. The build warns when a page is over.
  `og-image-alt` (in `site/_foot.js`) is the alt text of the share image in each language.
- No font is downloaded for Japanese or Chinese: kana and hanzi come from the reader's system fonts
  (`:lang(ja)` / `:lang(zh-Hans)` rules in `site/assets/css/site.css`), so the site works behind any firewall.
- Be Vietnam Pro has no Cyrillic. Russian and Ukrainian pages set `--serif` / `--sans` to the system sans (San Francisco, Segoe UI,
  Roboto, Noto Sans - all carry Cyrillic; `:root:is(:lang(ru),:lang(uk))` in `site.css`) instead of mixing two faces in one sentence;
  nothing is downloaded. The NOVAX9 wordmark keeps Be Vietnam Pro; small uppercase labels get less tracking; headings
  may hyphenate; the header labels stay on one line from 1100 px up.

## 3. Rules for every translation

1. **Keep what the reader types or sees on the camera.** Commands, file names (`GX9LDR.BIN`, `GX9__V15.bin`,
   `CUSTLUTS`), versions, numbers, links and everything inside `<code>` stay exactly as in English.
   `tools/check-i18n.py` fails when one changes.
2. **The camera's NOVAX9 screens are in English until 0.3.2.** Screen and button names written in capitals or bold
   in English (HOME, CUSTOM LUTS, SETTINGS, FAVORITES, MENU/SET, DISP., Fn1, AF/AE LOCK, PLAY) stay in Latin
   letters, so the reader finds them on the camera. A short gloss in brackets on first use is fine. Film and LUT
   names never change.
3. **Panasonic's own words for the camera** (glossary, section 4): readers know them from their menus and manuals.
4. **Same markup.** Every HTML tag and attribute of the English string comes back unchanged; only the text between
   tags is translated.
5. **No emoji, no em or en dash.** Japanese and Chinese use their own full-width punctuation (、。「」 / ，。“”；：)
   instead of the English " - "; brackets are full-width （）.
6. **Safety text keeps its strength.** A danger stays a danger (警告 / 警告); a warning is not softened into advice.
7. **Never "port".** NOVAX9 is its own firmware, inspired by NOVA and built on community GX9 research:
   ja 「NOVA に着想を得た」, zh 「灵感来自 NOVA」. Never 移植 / 移植版 / ポート. Credits are thanks:
   謝辞 / 致谢.
8. **Japanese:** です・ます prose, 〜してください for steps; labels and headings end in a noun. Loanwords keep the
   final long vowel as Panasonic writes them (シミュレーター, コンバーター, モニター, フォルダー); 切り換え, not
   切り替え; パソコン for computer. No typed space between Japanese and Latin text (the page spaces it). The body is
   named once per page as 「LUMIX GX9（日本名 DC-GX7MK3）」, then GX9.
9. **Simplified Chinese:** the reader is 您; steps begin with 请. A space between Chinese and Latin letters or
   digits (SD 卡, 0.3.0 版本). The body is 松下 LUMIX DC-GX9; mention once that the Japanese model is DC-GX7MK3.
10. **Russian:** вы in lowercase; steps in the imperative (Вставьте, Нажмите); «ёлочки» quotes; ё written where it
    belongs (плёнка); a decimal comma (0,6 с) and a space before units; the house short dash ` - ` instead of the
    Russian em dash. NOVAX9 is «вдохновлённая NOVA», never порт / портирование. Memory the battery clears is
    «оперативная память (RAM)», never a bare «память». File names: «до 8 латинских букв или цифр» (the camera shows
    Cyrillic as ?). The header link to the FAQ is «FAQ» (as de / fr / it); the page itself says «Вопросы и ответы».
    NOVAX9 on its own is feminine, because it is a прошивка («NOVAX9 предназначена», «она загружается»); a sentence
    that calls it «проект» agrees with проект. In the danger texts the act of flashing is «перепрошивка» (a bare
    «прошивка» also means the firmware itself). The cursor keys are «кнопки курсора» (never джойстик or стрелки); their
    directions are written «Вверх / Вниз / Влево / Вправо», with the label printed on the key in brackets
    («Вправо (WB)»); labels printed on the camera (MENU/SET, DISP., Q.MENU, AF/AE LOCK, PLAY, SET) stay as printed.
    Half-press = «нажатие кнопки затвора наполовину» («нажатие наполовину» in short labels).
11. **Ukrainian:** real Ukrainian, not Russian with swapped letters (налаштування, оновлення, вимкніть, якщо, також;
    no russisms such as являється / слідуючий / на протязі). ви in lowercase; imperative steps (Вставте, Натисніть);
    the apostrophe is ’ (пам’ять); «ёлочки»; decimal comma; ` - ` for the dash. NOVAX9 is «натхненна NOVA», never
    порт / портування; memory = «оперативна пам’ять (RAM)». The header FAQ link is «FAQ». No «при» + condition
    (за яскравого світла, під час напівнатискання, якщо / коли ...). The card is «карта» on purpose (the community word,
    and what the pages have used from the start), although Panasonic's Ukrainian manuals write «картка пам’яті»: keep
    «карта» everywhere, no mixing. The cursor directions are written «Вгору / Вниз / Ліворуч / Праворуч», with the label
    printed on the key in brackets («Праворуч (WB)»); labels printed on the camera (MENU/SET, DISP., Q.MENU, AF/AE LOCK,
    PLAY, SET) stay as printed. The camera has no Ukrainian menu language (Panasonic's Ukrainian manuals quote the
    Russian menu), so the camera's menu and screen names stay in English. In the danger texts the act of flashing is
    «перепрошивка» (a bare «прошивка» also means the firmware); the cursor keys are «кнопки курсору», as Panasonic's
    Ukrainian manual writes them.
12. **Spanish:** neutral Spanish for Spain and Latin America: usted, imperative steps (Inserte, Pulse); no vosotros,
    no ordenador / computadora (el PC, su equipo), no coger; ¿ ¡ always; ` - ` for the dash. NOVAX9 is "inspirado
    en NOVA", never portado; memory = "memoria RAM". The header FAQ link is "FAQ". Flashing is "flashear / flasheo"
    (never "grabar", which Panasonic's manuals use for recording photos and video); "actualización del firmware" stays
    for Panasonic's own update. The cursor directions are written "Arriba / Abajo / Izquierda / Derecha", with the label
    printed on the key in brackets ("Derecha (WB)"); labels printed on the camera (MENU/SET, DISP., Q.MENU, AF/AE LOCK,
    PLAY, SET) stay as printed. Hold = "mantenga pulsado"; half-press = "pulsar el botón del obturador hasta la mitad".
    "vídeo" with the accent, as Panasonic's Spanish manuals write it.
13. **Tone:** plain and factual, as the English; no hype words the English does not have.
14. **A button fits a phone.** A button label is one line (`.button` does not wrap), so with its icon it must fit a
    390 px screen. When a translation is longer, shorten the wording and keep the meaning; do not change the CSS. Shortened
    on 2026-12-19: the Safety verifier button (de «Flash-Prüfwerkzeug holen», it, ru), the Install FAQ button (ja) and
    one-time firmware button (fr), the Gallery Fotollection button (fr), the home Gallery button (it) and the Contribute
    guide button (ru).

## 4. Glossary

Sources: DC-GX7MK3 取扱説明書 活用ガイド (DVQP1461ZB) and DC-GX9 高级功能使用说明书 (DVQP1484ZA, panasonic.cn); German: Panasonic's usual German menu wording (not yet checked against the DC-GX9 Bedienungsanleitung);
LUT words from Panasonic's LUMIX S9 / G9M2 / LUMIX Lab material. Russian: Panasonic's usual Russian manual wording
(Фотостиль, воспроизведение, видоискатель, задний диск; not yet checked line by line against the DC-GX9 Russian
manual) and the words Russian photographers use (кастомная прошивка, плёночный стиль). Ukrainian: the same Panasonic terms
in Ukrainian (Фотостиль, відтворення, видошукач, задній диск, диск вибору режиму), checked against Panasonic's Ukrainian DMC-GX80 manual (there is no Ukrainian DC-GX9 manual). Spanish: Panasonic's Spanish menu words (Fotoestilo,
reproducción, visor, disco trasero, [Vis. versión], botón [Borrar]), checked against Panasonic's Spanish DC-G9 and DC-GX800
manuals of the same menu generation (no Spanish DC-GX9 advanced manual was found).

| English | 日本語 | 简体中文 | Deutsch | Français | Italiano | Русский | Українська | Español |
|---|---|---|---|---|---|---|---|---|
| LuxIX (the project; NOVAX9 only for what builds up to 0.3.1 show) | LuxIX | LuxIX | LuxIX | LuxIX | LuxIX | LuxIX | LuxIX | LuxIX |
| custom firmware | カスタムファームウェア | 自定义固件 | Custom-Firmware | firmware personnalisé | firmware personalizzato | кастомная прошивка | кастомна прошивка | firmware personalizado |
| mod (loads from the SD card) | MOD（SDカードから読み込む拡張） | MOD（从 SD 卡加载的扩展） | Mod (wird von der SD-Karte geladen) | mod (chargé depuis la carte SD) | mod (caricata dalla scheda SD) | мод (загружается с карты SD) | мод (завантажується з карти SD) | mod (se carga desde la tarjeta SD) |
| film look / look | フィルムルック / ルック | 胶片风格 / 风格 | Filmlook / Look | rendu argentique / rendu | look pellicola / look | плёночный стиль / стиль | плівковий стиль / стиль | look de película / look |
| film (one built-in look) | フィルム | 胶卷 | Film | pellicule | pellicola | плёнка | плівка | película |
| custom LUT | カスタムLUT | 自定义 LUT | eigene LUT (Bildschirm: CUSTOM LUTS) | LUT personnalisée (écran : CUSTOM LUTS) | LUT personalizzata (schermata: CUSTOM LUTS) | пользовательская LUT (экран: CUSTOM LUTS) | користувацька LUT (екран: CUSTOM LUTS) | LUT personalizada (pantalla: CUSTOM LUTS) |
| strength | 濃度 | 浓度 | Stärke | intensité | intensità | интенсивность | інтенсивність | intensidad |
| recipe | レシピ | 配方 | Rezept | recette | ricetta | рецепт | рецепт | receta |
| favourites | お気に入り | 收藏 | Favoriten | favoris | preferiti | избранное | обране | favoritos |
| quick switch | クイック切り換え | 快速切换 | Schnellwechsel | changement rapide | cambio rapido | быстрое переключение | швидке перемикання | cambio rápido |
| fine-tune | 微調整 | 微调 | Feinabstimmung | réglage fin | regolazione fine | точная настройка | точне налаштування | ajuste fino |
| grain | 粒状 | 颗粒 | Körnung | grain | grana | зерно | зерно | grano |
| Photo Style | フォトスタイル | 照片格调 | Bildstil | Style photo | Stile foto | Фотостиль | Фотостиль | Fotoestilo |
| live view | ライブビュー | 实时取景 | Live-View | visée en direct | live view | Live View | Live View | visión en directo (live view) |
| playback | 再生 | 回放 | Wiedergabe | lecture (mode Lecture) | riproduzione | воспроизведение | відтворення | reproducción |
| viewfinder (LVF) / rear screen | ファインダー / モニター | 取景器 / 显示屏 | Sucher / Monitor | viseur / écran | mirino / monitor | видоискатель / монитор | видошукач / монітор | visor / monitor |
| SD memory card | SDメモリーカード / SDカード | SD 卡（记忆卡） | SD-Speicherkarte / SD-Karte | carte mémoire SD / carte SD | scheda di memoria SD / scheda SD | карта памяти SD / карта SD | карта пам’яті SD / карта SD (on purpose; Panasonic writes картка, see rule 11) | tarjeta de memoria SD / tarjeta SD |
| format (card) | フォーマット | 格式化 | formatieren | formater | formattare | форматировать | форматувати | formatear |
| firmware / firmware update | ファームウェア / ファームウェアアップデート | 固件 / 固件更新 | Firmware / Firmware-Update | firmware / mise à jour du firmware | firmware / aggiornamento firmware | прошивка / обновление прошивки | прошивка / оновлення прошивки | firmware / actualización del firmware |
| the one-time firmware step | 初回のみのファームウェアアップデート | 仅需一次的固件更新 | der einmalige Firmware-Schritt | l'étape firmware unique | il passaggio firmware una tantum | однократный шаг с прошивкой | одноразовий крок із прошивкою | el paso único de firmware |
| version | バージョン | 版本 | Version | version | versione | версия | версія | versión |
| service mode | サービスモード | 工程模式 | Service-Modus | mode service | modalità di servizio | сервисный режим | сервісний режим | modo de servicio |
| cold boot (battery out) | コールドブート（バッテリーを抜いて入れ直す） | 冷启动（取出电池再装回） | Kaltstart (Akku heraus- und wieder einsetzen) | démarrage à froid (retirer puis remettre la batterie) | avvio a freddo (togli e reinserisci la batteria) | холодный старт (вынуть и снова вставить аккумулятор) | холодний старт (вийняти й знову вставити акумулятор) | arranque en frío (quitar y volver a colocar la batería) |
| stock camera / card out = stock | 純正状態 / カードを抜けば純正状態 | 原厂状态 / 拔卡即原厂 | Originalzustand / Karte raus = Originalzustand | état d'origine / carte retirée = état d'origine | fotocamera di serie / senza scheda = GX9 di serie | заводское состояние / без карты = заводская камера | заводський стан / без карти = заводська камера | estado de fábrica / sin tarjeta = cámara de fábrica |
| brick / recovery | 文鎮化 / 復旧 | 变砖 / 恢复 | Brick / Wiederherstellung | brick / récupération | brick / ripristino | «кирпич» (окирпичить) / восстановление | «цеглина» / відновлення | brick (cámara inutilizada) / recuperación |
| install | インストール | 安装 | installieren / Installation | installer / installation | installare / installazione | установить / установка | встановити / встановлення | instalar / instalación |
| white balance / saturation / contrast | ホワイトバランス / 彩度 / コントラスト | 白平衡 / 饱和度 / 对比度 | Weißabgleich / Sättigung / Kontrast | balance des blancs / saturation / contraste | bilanciamento del bianco / saturazione / contrasto | баланс белого / насыщенность / контрастность | баланс білого / насиченість / контрастність | balance de blancos / saturación / contraste |
| shutter button / cursor buttons / rear dial | シャッターボタン / カーソルボタン / 後ダイヤル | 快门钮 / 光标按钮 / 后转盘 | Auslöser / Cursortasten / hinteres Einstellrad | déclencheur / touches de curseur / molette arrière | pulsante di scatto / pulsanti cursore / selettore posteriore | кнопка затвора / кнопки курсора / задний диск | кнопка затвора / кнопки курсору / задній диск | botón del obturador / botones de cursor / disco trasero (front: disco frontal) |
| status chip (the SETTINGS row: the look's name in live view) | Status chip | Status chip（状态标签） | Status chip | Status chip (étiquette d'état) | Status chip (etichetta di stato) | плашка стиля (Status chip, once) | мітка стану | Status chip (etiqueta de estado) |
| flash (the act of writing the firmware) | ファームウェアの書き込み | 刷写固件 | Firmware-Flash | flash du firmware | scrittura del firmware | перепрошивка | перепрошивка | flashear / flasheo |
| film box (one cell of the FILMS grid) | フィルム箱 | 胶卷盒 | Filmschachtel | boîte de pellicule | confezione di pellicola | коробка плёнки | коробка плівки (the HOME squares are плитки) | caja de película |
| mode dial | モードダイヤル | 模式转盘 | Moduswahlrad | molette de mode | ghiera di selezione modalità | диск режимов | диск вибору режиму | disco de modo |
| Version Disp. (Setup menu) | ［セットアップ］ -> ［バージョン表示］ | ［设置］ -> ［版本显示］ | Setup-Menü -> Versionsanzeige | menu Configuration -> Affichage version | menu Setup -> Visualizz. versione | Setup -> Version Disp. | Setup -> Version Disp. | menú [Conf.] -> [Vis. versión] |
| Delete (trash) button | 消去ボタン | 删除按钮 | Löschtaste | Trash (corbeille) | Cestino | Trash (корзина) | Trash (кошик) | botón [Borrar] (papelera) |
| video | 動画 | 视频 | Video | vidéo | video | видео | відео | vídeo |
| battery | バッテリー | 电池 | Akku | batterie | batteria | аккумулятор | акумулятор | batería |
| camera memory that the battery clears (never just "memory") | メモリー（RAM） / RAM | 内存（RAM） | Arbeitsspeicher (RAM) | mémoire vive (RAM) / RAM | memoria RAM / RAM | оперативная память (RAM) / RAM | оперативна пам’ять (RAM) / RAM | memoria RAM / RAM |
| the protected setting store (the unlock) | EEPROM | EEPROM | EEPROM | EEPROM | EEPROM | EEPROM | EEPROM | EEPROM |
| simulator | シミュレーター | 模拟器 | Simulator | simulateur | simulatore | симулятор | симулятор | simulador |
| LUT converter | LUTコンバーター | LUT 转换器 | LUT-Konverter | convertisseur de LUT | convertitore LUT | конвертер LUT | конвертер LUT | conversor de LUT |
| Get started / Install / Guide | はじめに / インストール / ガイド | 快速上手 / 安装 / 使用指南 | Erste Schritte / Installation / Anleitung | Premiers pas / Installation / Guide | Per iniziare / Installazione / Guida | Начало работы / Установка / Руководство | Початок роботи / Встановлення / Посібник | Primeros pasos / Instalación / Guía |
| FAQ / Documentation / Changelog | よくあるご質問 / ドキュメント / 更新履歴 | 常见问题 / 文档 / 更新日志 | FAQ / Dokumentation / Änderungsprotokoll | FAQ / Documentation / Journal des modifications | FAQ / Documentazione / Registro modifiche | FAQ (Вопросы и ответы) / Документация / Журнал изменений | FAQ (Питання та відповіді) / Документація / Журнал змін | FAQ (Preguntas frecuentes) / Documentación / Registro de cambios |
| Safety / Limitations | 安全 / 制限事項 | 安全 / 已知限制 | Sicherheit / Einschränkungen | Sécurité / Limitations | Sicurezza / Limitazioni | Безопасность / Ограничения | Безпека / Обмеження | Seguridad / Limitaciones |
| Contribute / Gallery / Tribute | 参加・協力 / ギャラリー / 謝辞 | 参与贡献 / 样片 / 致谢 | Mitmachen / Galerie / Danksagung | Contribuer / Galerie / Remerciements | Contribuisci / Galleria / Ringraziamenti | Участие / Галерея / Благодарности | Долучитися / Галерея / Подяки | Contribuir / Galería / Agradecimientos |
| open source, free | オープンソース・無料 | 开源、免费 | Open Source, kostenlos | open source, gratuit | open source, gratuito | открытый исходный код, бесплатно | відкритий вихідний код, безкоштовно | código abierto, gratuito |

## 5. Adding or changing a language

1. Add the language to `LANGS` in `tools/build-site.py` and `tools/check-i18n.py`, and its `:lang()` type rules (check
   the font has the script; if not, a system stack as for ru / ja / zh). The private helpers in `developer/tools/site/`
   carry the Tribute array order (`export.py` ORDER, `merge.py` order) - append the code there too.
2. Add a `xx:{...}` block to every page in `site/` and to `site/_foot.js`, and the contributor lines in
   `site/pages/tribute.html` (and the code to `LANGS` there).
3. `python3 tools/check-i18n.py` and `python3 tools/build-site.py --check` must pass; look at the pages at desktop and
   phone width.
4. Update the table in section 1.
