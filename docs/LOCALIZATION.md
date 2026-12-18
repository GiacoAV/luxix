# Localization - the NOVAX9 site

> Status: living. Last reviewed: 2026-12-17.

This page is the single source for the site's languages: which languages exist, how a page is built in each, the
rules every translation follows, and the shared glossary. The camera's own menu languages are a separate track
(0.3.1 Vietnamese, 0.3.2 Chinese + Japanese); they will reuse this glossary.

## 1. Languages

| Code | Name | Folder | `<html lang>` | Coverage | Translated by | Native review |
|---|---|---|---|---|---|---|
| `en` | English | `/` | `en` | source | the maintainer | - |
| `vi` | Tiếng Việt | `/vi/` | `vi` | every page | the maintainer | yes (the maintainer) |
| `ja` | 日本語 | `/ja/` | `ja` | every page; the changelog has the newest release only | AI, from the English, with the glossary below; closed-room audit 2026-12-18 | not yet - corrections welcome |
| `zh` | 简体中文 | `/zh/` | `zh-Hans` | every page; the changelog has the newest release only | AI, from the English, with the glossary below; closed-room audit 2026-12-18 | not yet - corrections welcome |
| `de` | Deutsch | `/de/` | `de` | every page; the changelog has the newest release only | AI, from the English, with the glossary below | not yet - corrections welcome |

Menu order: English first, then each language by its own name (Deutsch, Tiếng Việt, 日本語, 简体中文). Simplified Chinese
only (no Traditional yet). German addresses the reader as Sie and spells with ß.

## 2. How a page is built

- Edit pages only in `site/`. Each page carries its text in `window.I18N = { en:{...}, vi:{...}, ja:{...}, zh:{...}, de:{...} }`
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
10. **Tone:** plain and factual, as the English; no hype words the English does not have.

## 4. Glossary

Sources: DC-GX7MK3 取扱説明書 活用ガイド (DVQP1461ZB) and DC-GX9 高级功能使用说明书 (DVQP1484ZA, panasonic.cn); German: Panasonic's usual German menu wording (not yet checked against the DC-GX9 Bedienungsanleitung);
LUT words from Panasonic's LUMIX S9 / G9M2 / LUMIX Lab material.

| English | 日本語 | 简体中文 | Deutsch |
|---|---|---|---|
| NOVAX9 (the project) | NOVAX9 | NOVAX9 | NOVAX9 |
| custom firmware | カスタムファームウェア | 自定义固件 | Custom-Firmware |
| mod (loads from the SD card) | MOD（SDカードから読み込む拡張） | MOD（从 SD 卡加载的扩展） | Mod (wird von der SD-Karte geladen) |
| film look / look | フィルムルック / ルック | 胶片风格 / 风格 | Filmlook / Look |
| film (one built-in look) | フィルム | 胶卷 | Film |
| custom LUT | カスタムLUT | 自定义 LUT | eigene LUT (Bildschirm: CUSTOM LUTS) |
| strength | 濃度 | 浓度 | Stärke |
| recipe | レシピ | 配方 | Rezept |
| favourites | お気に入り | 收藏 | Favoriten |
| quick switch | クイック切り換え | 快速切换 | Schnellwechsel |
| fine-tune | 微調整 | 微调 | Feinabstimmung |
| grain | 粒状 | 颗粒 | Körnung |
| Photo Style | フォトスタイル | 照片格调 | Bildstil |
| live view | ライブビュー | 实时取景 | Live-View |
| playback | 再生 | 回放 | Wiedergabe |
| viewfinder (LVF) / rear screen | ファインダー / モニター | 取景器 / 显示屏 | Sucher / Monitor |
| SD memory card | SDメモリーカード / SDカード | SD 卡（记忆卡） | SD-Speicherkarte / SD-Karte |
| format (card) | フォーマット | 格式化 | formatieren |
| firmware / firmware update | ファームウェア / ファームウェアアップデート | 固件 / 固件更新 | Firmware / Firmware-Update |
| the one-time firmware step | 初回のみのファームウェアアップデート | 仅需一次的固件更新 | der einmalige Firmware-Schritt |
| version | バージョン | 版本 | Version |
| service mode | サービスモード | 工程模式 | Service-Modus |
| cold boot (battery out) | コールドブート（バッテリーを抜いて入れ直す） | 冷启动（取出电池再装回） | Kaltstart (Akku heraus- und wieder einsetzen) |
| stock camera / card out = stock | 純正状態 / カードを抜けば純正状態 | 原厂状态 / 拔卡即原厂 | Originalzustand / Karte raus = Originalzustand |
| brick / recovery | 文鎮化 / 復旧 | 变砖 / 恢复 | Brick / Wiederherstellung |
| install | インストール | 安装 | installieren / Installation |
| white balance / saturation / contrast | ホワイトバランス / 彩度 / コントラスト | 白平衡 / 饱和度 / 对比度 | Weißabgleich / Sättigung / Kontrast |
| shutter button / cursor buttons / rear dial | シャッターボタン / カーソルボタン / 後ダイヤル | 快门钮 / 光标按钮 / 后转盘 | Auslöser / Cursortasten / hinteres Einstellrad |
| battery | バッテリー | 电池 | Akku |
| camera memory that the battery clears (never just "memory") | メモリー（RAM） / RAM | 内存（RAM） | Arbeitsspeicher (RAM) |
| the protected setting store (the unlock) | EEPROM | EEPROM | EEPROM |
| simulator | シミュレーター | 模拟器 | Simulator |
| LUT converter | LUTコンバーター | LUT 转换器 | LUT-Konverter |
| Get started / Install / Guide | はじめに / インストール / ガイド | 快速上手 / 安装 / 使用指南 | Erste Schritte / Installation / Anleitung |
| FAQ / Documentation / Changelog | よくあるご質問 / ドキュメント / 更新履歴 | 常见问题 / 文档 / 更新日志 | FAQ / Dokumentation / Änderungsprotokoll |
| Safety / Limitations | 安全 / 制限事項 | 安全 / 已知限制 | Sicherheit / Einschränkungen |
| Contribute / Gallery / Tribute | 参加・協力 / ギャラリー / 謝辞 | 参与贡献 / 样片 / 致谢 | Mitmachen / Galerie / Danksagung |
| open source, free | オープンソース・無料 | 开源、免费 | Open Source, kostenlos |

## 5. Adding or changing a language

1. Add the language to `LANGS` in `tools/build-site.py` and `tools/check-i18n.py`, and its `:lang()` type rules.
2. Add a `xx:{...}` block to every page in `site/` and to `site/_foot.js`, and the contributor lines in
   `site/pages/tribute.html` (and the code to `LANGS` there).
3. `python3 tools/check-i18n.py` and `python3 tools/build-site.py --check` must pass; look at the pages at desktop and
   phone width.
4. Update the table in section 1.
