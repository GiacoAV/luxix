#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# NOVAX9 OWN CODE - written for NOVAX9, not taken from NOVA. Copyright (C) 2026 hoangphi01 and the NOVAX9 contributors.
# Published from the NOVAX9 source tree (developer/tools/gx9/ui_tokens.py); only its file paths were changed for this repository.
"""NOVAX9 on-device UI tokens -- the SINGLE source of truth for the GX9 menu look.

One table drives both sides so the HTML mockup and the C renderer can never drift again:
  - developer/gx9/payload/nova_style.h   (C:   NC_* colours, NS_* spacing, NL_* layout, NF_* font roles)
  - work/ui/tokens.css                   (CSS: :root vars, @font-face Barlow, .f-* font-role classes)
  - docs/re/UI_TOKENS.md                 (the human-readable UI STANDARD every menu follows: rules, building
                                          blocks, every define with its value and use)

Rules baked in (docs/re/STYLE_RULE.md + owner decisions 2026-12-12):
  - Canvas = the TRUE SHAPE of the rear-LCD glass: 740x493 SQUARE pixels (493 rows x 3:2). The LCD menu plane is
    864x493 (descriptor +0x18/+0x1c), whose pixels are 0.856 as wide as tall (HW-confirmed: a round circle drawn 1:1
    came out a tall oval). The renderer maps this canvas onto each plane by its display aspect (740 -> 864 on the LCD),
    so circles and letters are true on the glass. 1 mockup px == 1 glass px.
  - Palette LOCKED: one accent (wood gold). Brand hues for film boxes are DATA (nova_box_colors), not tokens.
  - Metro: flat, square corners (radius 2).
  - Geometry baseline = the on-device layout the owner reviewed (header row, tabs y48, grid y104, hint at the bottom).
  - Fonts = the GX9 Barlow bake (developer/gen/mkassets_gx9.py -> gx9_assets.c), five text roles (UI_TYPESCALE.md). Text is positioned by BASELINE on device;
    in CSS use top = baseline - px (each .f-* class sets line-height = the device glyph-box height, so the baseline
    lands at top + px exactly).

usage: python3 developer/tools/gx9/ui_tokens.py          (rewrites all three generated files)
       python3 developer/tools/gx9/ui_tokens.py --check  (exit 1 if either generated file is stale)
"""
import os, sys

ROOT = os.path.abspath(os.path.dirname(__file__))           # code/ui in the public repo
OUT_H = os.path.join(ROOT, "nova_style.h")
OUT_CSS = os.path.join(ROOT, "tokens.css")
OUT_MD = os.path.join(ROOT, "UI_TOKENS.md")    # the human-readable UI STANDARD (generated)

# ---------------------------------------------------------------- palette (name, hex RRGGBB, alpha, note)
COLORS = [
    # STYLE_RULE tokens
    ("background",   "19110B", 255, "--background / chrome-base"),
    ("card",         "1F1B16", 255, "--card: tiles, chip body"),
    ("accent",       "3B2A1C", 255, "--accent: scrollbar track, NONE strip"),
    ("accent_lift",  "493421", 255, "--accent-lift: RETIRED as a strip fill (SL-31 / RC4 B1: unfocused strips are --accent; RC6: the open quick-switch strip is --primary). Kept for the record; no user"),
    ("lut_flap",     "2E261C", 255, "custom-LUT flap body (was a raw hex in the mockup; SL-17 / review 35-4)"),
    ("border",       "4A331F", 255, "--border: 1px frames"),
    ("primary",      "C98A52", 255, "--primary wood gold: THE accent, focus, selection"),
    ("primary_fg",   "201308", 255, "--primary-foreground: text/icons on gold"),
    ("fg",           "F3EEE3", 255, "--foreground: main text"),
    ("muted_fg",     "ADA393", 255, "--muted-foreground: hint labels, sub-lines"),
    ("success",      "63D18F", 255, "--success: 'applies to saved photos'"),
    ("destructive",  "FF6467", 255, "--destructive: battery low"),
    ("chrome_glow",  "2D1A0B", 255, "backdrop gradient top-left"),
    ("chrome_deep",  "24160B", 255, "backdrop gradient middle (also the letterbox fill)"),
    ("chrome_base",  "19110B", 255, "backdrop gradient bottom-right"),
    # chrome values STYLE_RULE names in prose but that had no token
    ("sub",          "A89E90", 255, "inactive tab text, secondary text"),
    ("tab_text",     "18120C", 255, "active tab text on gold; active-look bar fill"),
    ("track",        "241E18", 255, "tab-bar track"),
    ("row_alt",      "C98A52",  12, "zebra stripe on every 2nd list row ON THE SCREEN BACKDROP: wood (--primary) overlay at 12/255 so the gradient shows through (+2.6..3.0 L* at every stop); 0x0C = the highest alpha that keeps disabled >= 3:1 on every list row (the bare glow corner gives 2.94; no row sits there) (owner 2026-12-18; --muted #2A2520 rejected as grey)"),
    ("row_alt_sheet","2B1D12", 255, "zebra stripe on cards / sheets / the live-view column (rows on --card): mix(primary 10%, background), the --accent-lift recipe; the overlay is too faint on card"),
    ("pill",         "2A221A", 255, "hint keycap fill"),
    ("version",      "A89A86", 255, "header version text"),
    ("detail",       "CFC3B2", 255, "breadcrumb / detail text"),
    ("disabled",     "756A5B", 255, "disabled icon + text + value (was 6E6355 = 2.92:1 on card; now >= 3:1 on card / deep / glow, owner 2026-12-16, SL-34)"),
    ("none_cell",    "1A1714", 255, "NONE grid cell fill"),
    ("none_icon",    "D6CCBD", 255, "NONE circle-slash glyph"),
    ("ink_dark",     "20160E", 255, "auto-contrast ink on light boxes (nova_ink_on)"),
    ("ink_light",    "F6F1E8", 255, "auto-contrast ink on dark boxes (nova_ink_on)"),
    ("flap_white",   "F4EFE6", 255, "film-flap white ink"),
    ("flap_dark",    "2A2018", 255, "film-flap dark ink"),
    ("mark_band",    "4A331F", 255, "film-flap mark band (star + applied dot always readable on any box colour)"),
    ("warning",      "EEB154", 255, "--warning: warning toast / not-found state (state colour, meaning only)"),
    ("scrim",        "0E0A06", 204, "sheet backdrop: dims the menu behind a sheet (the menu stays opaque; never live view)"),
]

SPACING = [8, 12, 16, 24, 32]                     # the ONLY gaps/paddings (NS_1..NS_5)

# ---------------------------------------------------------------- layout (name, px, note). Device baseline.
LAYOUT = [
    ("W", 740, "canvas width in GLASS pixels (493 x 3:2); mapped to the 864-px LCD plane at draw time"),
    ("PLANE_LCD_W", 864, "rear-LCD menu plane active width (mirror +0x18 = 0x360)"),
    ("PLANE_LCD_H", 493, "rear-LCD menu plane scan height (descriptor 0x1ED; the mirror may report 480)"),
    ("LCD_DAR_N", 3, "rear-LCD glass aspect numerator (3:2)"),
    ("LCD_DAR_D", 2, "rear-LCD glass aspect denominator"),
    ("H", 493, "canvas height (= the plane scan height 0x1ED; rows map 1:1)"),
    ("MARGIN", 32, "content margin: header, bars, grids, scrollbar all align to it"),
    ("R", 2, "Metro corner radius (every rect/pill/tab)"),
    ("FRAME", 1, "resting 1px frame"),
    ("FOCUS", 5, "focus/selection frame thickness (owner: as thick as the stock LUMIX menu frame, ~5px)"),
    ("REC_FRAME", 4, "live-view red frame while recording, NC_DESTRUCTIVE (GX80 NOVA 4 px; VIDEO tile, design target 2026-12-18)"),
    ("FOCUS_KEY", 2, "dark keyline INSIDE the gold focus frame (tab_text): focus stays 6.4:1 on any box colour (Kodak tan 1.28:1 without it; review 2026-12-13)"),
    ("CHIP_FRAME", 3, "live-view chip gold frame (the proven chip; NOT the selection frame)"),
    # header (type scale v2, docs/re/UI_TYPESCALE.md)
    ("HDR_BASE", 36, "header text baseline (wordmark, version, breadcrumb, clock; NF_HDR 24 -> text top 12)"),
    ("BATT_Y", 18, "battery icon top"),
    ("BATT_W", 40, "battery icon footprint width"),
    ("BATT_H", 20, "battery icon height"),
    ("VER_GAP", 10, "wordmark -> version"),
    ("CLOCK_GAP", 14, "clock -> battery"),
    ("CRUMB_TRI_W", 10, "breadcrumb separator: filled right triangle width (drawn; Barlow has no triangle glyph)"),
    ("CRUMB_TRI_H", 12, "breadcrumb separator triangle height"),
    ("CRUMB_TRI_GAP", 10, "breadcrumb text <-> triangle gap, each side"),
    ("CRUMB_TRI_LIFT", 3, "triangle bottom above the header baseline (centres it on the cap height)"),
    # HOME
    ("BAR_Y", 56, "active-look bar top"),
    ("BAR_H", 44, "active-look bar height"),
    ("BAR_PAD", 16, "active-look bar inner padding"),
    ("BAR_CHIP_H", 32, "active-look bar: film chip height"),
    ("BAR_CHIP_FRAME", 2, "active-look bar: film chip frame thickness"),
    ("BAR_TEXT_GAP", 14, "active-look bar: chip -> state text"),
    ("TILES_Y", 116, "HOME tile grid top"),
    ("TILE_H", 155, "HOME tile height (2 rows end at 442, above the hint bar)"),
    ("TILE_GAP", 16, "HOME tile gap"),
    ("TILE_PAD", 18, "HOME tile inner padding"),
    ("ICON", 40, "tile glyph box"),
    ("TILE_LBL_BASE", 112, "HOME tile title baseline below the tile top (NF_NAME)"),
    ("TILE_SUB_BASE", 139, "HOME tile sub-line baseline below the tile top (NF_BODY)"),
    # FILM
    ("TAB_Y", 48, "tab-bar track top"),
    ("TAB_H", 44, "tab-bar track height (pills TAB_H - 2*TAB_INSET = 38)"),
    ("TAB_INSET", 3, "active pill inset inside the track"),
    ("TAB_PADX", 12, "tab text side padding (7 tabs incl. FAVS = 649 px of the 676 px row)"),
    ("TAB_GAP", 6, "gap between tabs"),
    ("TAB_BASE", 79, "tab text baseline (NF_NAME)"),
    ("GRID_Y", 104, "film grid top"),
    ("CELL_H", 105, "film cell height"),
    ("GRID_GAP", 12, "film grid gap"),
    ("SB_LANE", 16, "scrollbar lane reserved right of the grid"),
    ("SB_W", 4, "scrollbar width"),
    ("SB_MIN_THUMB", 24, "scrollbar thumb minimum height"),
    ("STREAK", 10, "film-flap top streak (owner: a bit thicker, 7 -> 10)"),
    ("FLAP_PAD", 14, "film-flap inner padding"),
    ("BRAND_BASE", 33, "film-flap brand line baseline below the cell top (NF_CAP)"),
    ("ISO_TOP", 15, "ISO/.CUBE tab top inside the flap: on the BRAND row, right-aligned at the mark band"),
    ("ISO_H", 24, "ISO/.CUBE tab height"),
    ("ISO_PADX", 8, "ISO/.CUBE tab text side padding"),
    ("ISO_BASE", 18, "ISO/.CUBE tab text baseline below the tab top (= BRAND_BASE on the cell)"),
    ("NAME_BASE", 70, "film name baseline (one line), UPPERCASE, NF_NAME"),
    ("NAME2_BASE", 62, "film name line-1 baseline when it wraps to two lines"),
    ("NAME_LEAD", 26, "two-line name leading (line 2 baseline = NAME2_BASE + NAME_LEAD = 88)"),
    ("NONE_CY", 37, "NONE cell: circle-slash centre below the cell top"),
    ("NONE_R", 17, "NONE cell: circle outer radius (34 px ring)"),
    ("NONE_BASE", 88, "NONE cell: label baseline below the cell top (NF_NAME)"),
    ("MARK_W", 20, "mark band visible width; the band spans [CW-MARK_W-FOCUS, CW] so the focus frame never narrows it"),
    ("MARK_STAR_Y", 10, "favourite star top inside the band (16px glyph)"),
    ("MARK_DOT_Y", 40, "applied-dot centre y inside the band (r6)"),
    ("DOT_R", 6, "applied dot radius"),
    # hint bar
    ("KEY_H", 32, "hint keycap height (keys y451..483)"),
    ("HINT_BOTTOM", 10, "keycap bottom = H - HINT_BOTTOM"),
    ("POP_LINES", 3, "DISP. info popup: text budget in NF_BODY lines (the 3rd shares its band with the key); owner rule A 2026-12-18"),
    ("POP_BLOCK", 72, "popup text block = POP_LINES x BODY_LEAD (line-1 cap top .. key bottom)"),
    ("POP_MIN_H", 104, "smallest popup = POP_BLOCK + 2 x NS_3; the box takes n = ceil((POP_MIN_H + gap) / pitch) whole slots of its list"),
    ("POP_PADX", 24, "popup text inset = ROW_PADX (text on the label column, ends on the value column)"),
    ("POP_KEY_INSET", 10, "[DISP. Close] group inset from the popup bottom AND right edges = HINT_BOTTOM (owner: hug the corner like the hint bar hugs the screen)"),
    ("KEY_LABEL_GAP", 10, "keycap -> its label"),
    ("HINT_GROUP_GAP", 24, "between hint groups"),
    ("KEY_PADX", 12, "text keycap (SET, HOLD SET) side padding"),
    ("KEY_W_DPAD", 44, "D-pad keycap width"),
    ("KEY_W_UPDOWN", 34, "up/down keycap width"),
    ("HINT_LR_W", 96, "min width of a <> hint group whose label changes with the focus (FINE-TUNE Adjust / Look): keycap + gap + the widest label, so the keys left of it never move (SL-46, RC7b re-audit N1)"),
    ("HINT_SET_LBL_W", 41, "min width of the SET hint LABEL on FINE-TUNE (Keep / Open: the widest, 0.3.1 audit H6): the SET group keeps ONE width on every FINE-TUNE state, so SET / DIAL / DISP. never move (SL-46)"),
    ("DETAIL_GAP", 16, "film screens: DETAIL line (left, NF_BODY, ellipsis) -> the right-aligned hints, minimum gap"),
    ("TXT_MID_CAP", 6, "NF_CAP baseline offset that centres caps on a box mid-line (cap height 12.6)"),
    ("TXT_MID_BODY", 7, "NF_BODY baseline offset that centres caps on a box mid-line (cap height 14)"),
    ("TXT_MID_HDR", 8, "NF_HDR baseline offset that centres caps on a box mid-line (cap height 16.8; SL-25)"),
    ("TXT_MID_NAME", 9, "NF_NAME baseline offset that centres caps on a box mid-line (cap height 18.9; SL-25)"),
    ("TXT_MID_ROW", 11, "NF_ROW baseline offset that centres caps on a box mid-line (cap height 21, half a pixel low like ROW_BASE; designer study 2026-12-18)"),
    # diagnostics (tester build, NOVA_GEOMTEST): menu panel + calibration figure, live-view readout under the chip
    ("GEO_PANEL_W", 220, "GEOMTEST menu panel width: its widest NF_CAP line (DAR 1.500 OUT 1536x1024 = 201 px) + 2 x NS_1"),
    ("GEO_LINE", 21, "GEOMTEST menu panel line pitch (NF_CAP)"),
    ("GEO_CAL_R", 54, "GEOMTEST calibration ring outer radius (beside a 2R square), placed right of the panel; 54 keeps the HOME ABOUT icon clear"),
    ("GEO_LIVE_BASE", 16, "GEOMTEST live readout: first NF_CAP baseline inside each chip-sized block"),
    ("GEO_LIVE_LINE", 17, "GEOMTEST live readout: line pitch (3 NF_CAP lines in the 56 px block; caps + digits only)"),
    ("GEO_LIVE_GAP", 4, "GEOMTEST live readout: gap between the stacked blocks"),
    ("GEO_BATT_W", 408, "BATTTEST menu panel width: its widest NF_CAP line (label + 4 x 8 hex digits, 41 chars = 385 px in the sim render) + 2 x NS_1, rounded up"),
    # content, lists and controls (SETTINGS, FINE-TUNE, CUSTOM LUTS options, ABOUT)
    ("CONTENT_Y", 64, "content top on a screen WITHOUT a tab bar (with tabs: NL_GRID_Y)"),
    ("ROW_H", 56, "list row height; label NF_ROW left, value NF_ROW right, one baseline ROW_TXT_BASE (owner 2026-12-18)"),
    ("ROW_PITCH", 64, "list row pitch = ROW_H + NS_1: 5 rows under a tab bar (104..416), 6 without (64..440)"),
    ("ROW_PADX", 24, "list row text inset left/right (NS_4)"),
    ("ROW_BASE", 38, "ABOUT info-row VALUE baseline below the row top (NF_NAME, optically centred); list rows use ROW_TXT_BASE"),
    ("ROW_VAL_BASE", 35, "ABOUT info-row LABEL baseline below the row top (NF_BODY, = ROW_H/2 + TXT_MID_BODY)"),
    ("ROW_TXT_BASE", 39, "list row label AND value baseline below the row top (NF_ROW, = ROW_H/2 + TXT_MID_ROW)"),
    ("RCARD_H", 72, "recipe card height (list of recipes)"),
    ("RCARD_PITCH", 84, "recipe card pitch = RCARD_H + NS_2 (frame 40: up to 3 cards; NEW RECIPE shows only below 3, so the list ends by 64 + 3 x 84 - NS_2)"),
    ("RCARD_PV_W", 66, "recipe card swatch width (2 x 2 graded patches: skin, sky, foliage, grey), inset NS_2"),
    ("RCARD_PV_H", 52, "recipe card swatch height, centred on RCARD_H"),
    ("RCARD_TX", 94, "recipe card text left = NS_2 + RCARD_PV_W + NS_3"),
    ("RCARD_NAME_BASE", 34, "recipe card name baseline below the card top (NF_NAME; name + sub-line boxes centred on RCARD_H)"),
    ("RCARD_SUB_BASE", 60, "recipe card sub-line baseline below the card top (NF_BODY)"),
    ("RCP_ART", 312, "recipe editor ART box side = 4 x ROW_PITCH + ROW_H (top GRID_Y, bottom = the 5th row's bottom, SL-29)"),
    ("RCP_COL_X", 368, "recipe editor row column left = MARGIN + RCP_ART + NS_4 (rows run to the right margin)"),
    # WHEEL = design D (owner-approved 2026-12-17, RC7c; work/ui/wheel-v2.html "41 FINAL b"): tapered spokes over a seamless
    # per-pixel hue halo, knobs joined by a faint line, no name in the centre. Sub-pixel widths are in 1/4 px (_Q4).
    ("RCP_SPOKE_R0", 52, "WHEEL: spoke start radius from the ART centre (design D: nothing inside it - no centre name)"),
    ("RCP_SPOKE_R1", 98, "WHEEL: spoke end at value 0 = the zero ring (sub, 2 x FRAME)"),
    ("RCP_SPOKE_STEP", 8, "WHEEL: spoke length per value step (+5 = 138, -5 = 58 > RCP_SPOKE_R0; RCP_WHEEL_MAX 5)"),
    ("RCP_SPOKE_W0", 4, "WHEEL: spoke width at RCP_SPOKE_R0 (one g_convex quad, data colour)"),
    ("RCP_SPOKE_W1", 10, "WHEEL: spoke width at the knob end (the taper 4 -> 10)"),
    ("RCP_SPOKE_ROOT", 2, "WHEEL: radius of the round disc at the spoke root (rounds the 4 px start)"),
    ("RCP_KNOB_R", 9, "WHEEL: knob radius at a spoke's end (data colour)"),
    ("RCP_HALO_R0", 52, "WHEEL halo inner radius (anti-aliased; EVEN - never faded to the centre)"),
    ("RCP_HALO_R1", 148, "WHEEL halo outer radius (anti-aliased, 8 px inside the ART box)"),
    ("RCP_HALO_A", 102, "WHEEL halo alpha out of 255 (40 %, owner) over tab_text; hue per pixel from the angle, between the 12 stops"),
    ("RCP_LINK_W_Q4", 6, "WHEEL: the line joining the 12 knobs, 1.5 px (1/4 px units), fg at RCP_LINK_A, drawn under the knobs"),
    ("RCP_LINK_A", 77, "WHEEL: the knob line's alpha out of 255 (30 %)"),
    ("RCP_FOCUS_W_Q4", 14, "WHEEL: the focused knob's fg ring, 3.5 px (1/4 px units) hugging the knob (r 9 .. 12.5)"),
    ("RCP_GOLD_GAP", 2, "WHEEL gold state (Hue row focused): tab_text gap between the knob and the gold ring"),
    ("RCP_GOLD_W", 3, "WHEEL gold state: the gold ring width (outer radius KNOB_R + GOLD_GAP + GOLD_W = 14)"),
    ("RCP_PAIR_R", 13, "WHEEL: \"Pairs with\" ring radius (FRAME wide, fg) on the opposite knob - a gap from the knob"),
    ("RCP_SWATCH", 21, "WHEEL Hue row: the hue swatch side = NF_ROW cap height (Barlow SemiBold 700/1000 x 30), bottom on ROW_TXT_BASE"),
    ("RCP_SWATCH_GAP", 10, "WHEEL Hue row: swatch -> hue name gap"),
    ("RCP_SW", 63, "HSL: band swatch cell = (RCP_ART - 5 x NS_2) / 4"),
    ("RCP_CURVE_W", 3, "CURVE: curve stroke width"),
    ("RCP_DOT_R", 5, "CURVE: point ring radius"),
    ("RCP_DOT_R_SEL", 10, "CURVE / WB: the focused point / the WB dot radius"),
    ("RCP_WB_STEP", 16, "WB: pad px per step (9 steps = 144 = RCP_ART/2 - NS_2)"),
    ("TOGGLE_W", 54, "on/off toggle width"),
    ("TOGGLE_H", 28, "on/off toggle height"),
    ("KNOB", 22, "toggle knob diameter"),
    ("GAUGE_H", 10, "value gauge track height"),
    ("GAUGE_KNOB", 20, "value gauge knob diameter"),
    ("GAUGE_W", 160, "value gauge drawn inside a row / sheet row (Strength, Opacity)"),
    ("RADIO", 20, "radio ring diameter in a picker sheet row (2 px ring, 10 px dot)"),
    ("BTN_H", 44, "button height (sheet buttons, DETAIL APPLY / FINE-TUNE); text NF_NAME"),
    ("BTN_W", 160, "button width"),
    # sheets and toasts (drawn over the menu; the menu behind is dimmed by NC_SCRIM)
    ("SHEET_W", 476, "sheet width (picker / adjust / confirm), centred on the canvas"),
    ("SHEET_Y", 112, "sheet top"),
    ("SHEET_PAD", 24, "sheet inner padding (NS_4)"),
    ("SHEET_TITLE_BASE", 44, "sheet title baseline below the sheet top (NF_NAME)"),
    ("TOAST_Y", 385, "toast top (ends 433, above the hint bar)"),
    ("TOAST_H", 48, "toast height; text NF_BODY"),
    ("TOAST_PADX", 24, "toast text side padding (NS_4)"),
    ("TOAST_STRIPE", 5, "toast state stripe on the left edge, inside the frame, in the kind's state colour (owner 2026-12-16; = FOCUS: one 5 px rhythm)"),
    ("TOAST_GLYPH", 20, "toast status glyph (disc + check / '!') size; frame 22 v3: success and warning differ by the glyph, not only the colour"),
    # film DETAIL (PLAY on a film): left = big flap + bars, right = tone curve + 24-patch chart, buttons at the bottom
    ("DET_FLAP_W", 212, "DETAIL: big flap width (= one film-grid column)"),
    ("DET_FLAP_H", 158, "DETAIL: big flap height"),
    ("DET_COL_X", 268, "DETAIL: right column left = MARGIN + DET_FLAP_W + NS_4"),
    ("DET_CURVE_W", 208, "DETAIL: tone-curve box width (film curve vs the camera Standard)"),
    ("DET_CURVE_H", 158, "DETAIL: tone-curve box height (= DET_FLAP_H)"),
    ("DET_PATCH", 28, "DETAIL: 24-patch chart cell (6 x 4, gap NS_1 -> 208 x 136)"),
    ("DET_BAR_W", 120, "DETAIL: Grain / Punch / Colour / Warmth bar track width"),
    ("DET_BAR_H", 8, "DETAIL: bar track height"),
    ("DET_BAR_PITCH", 32, "DETAIL: bar row pitch"),
    ("DET_BTN_Y", 381, "DETAIL: APPLY / FINE-TUNE button row top (ends 425)"),
    ("DET_STRIP_X", 208, "DETAIL: inline Strength value strip left = MARGIN + BTN_W + NS_3 (RC7b, kind-1 value row at BTN_H)"),
    ("DET_STRIP_W", 500, "DETAIL: Strength strip width = W - MARGIN - DET_STRIP_X"),
    # CUSTOM LUTS first screen (no LUTs yet) + the 2-page guide (convert / copy to the card)
    ("EMPTY_TITLE_BASE", 114, "first-screen title baseline = CONTENT_Y + NS_4 + 26 (NF_NAME in its 33 px box)"),
    ("EMPTY_LEAD_BASE", 149, "first-screen lead line-1 baseline = lead box top (title box bottom 121 + NS_1 = 129) + BODY_BOX_BASE (measured on frame 15)"),
    ("BODY_LEAD", 24, "NF_BODY line height for wrapped body text (= its box)"),
    ("BODY_BOX_BASE", 20, "NF_BODY baseline inside its 24 px line box (Barlow 20: ascent 20) - for text laid out by line boxes (lead, guide tree); TXT_MID_BODY is for caps centred on a mid-line"),
    ("CAP_BOX_BASE", 18, "NF_CAP baseline below its text top (Barlow 18 caps: ascent 18) - a caption placed by its top edge (recipe BEFORE / AFTER, WB pad G / M)"),
    ("EMPTY_BTN_Y", 201, "first-screen SHOW GUIDE button top = CONTENT_Y + NS_4 + name box 33 + NS_1 + 2 body lines 48 + NS_4"),
    ("GUIDE_STEPS_Y", 145, "guide step rows top = CONTENT_Y + NS_4 + NF_NAME box 33 + NS_4 (frames 26 / 27; rows KEY_H + NS_3 apart)"),
    ("GUIDE_COL_X", 452, "guide right column (card folder tree) left; steps column = MARGIN .. GUIDE_COL_X - NS_4"),
    # on-screen keyboard (RECIPE SAVE name)
    ("KPAD_W", 124, "name keypad key width (stock LUMIX multi-tap: ABC DEF / GHI JKL MNO / PQRS TUV WXYZ); 3 x 124 + 2 x NS_2 = 396"),
    ("KPAD_H", 64, "name keypad key height: 4 rows + 3 x NS_2 = 292, field + gap above, ends y424 < 441"),
    ("KPAD_SIDE_W", 264, "keypad action column (A/a, 1/&, SPACE, DELETE, OK): 676 - 396 - NS_3 = 264"),
    ("KPAD_Y", 132, "keypad top = CONTENT_Y + BTN_H (name field) + NS_4"),
    # live-view chip
    ("CHIP_W", 280, "chip buffer width"),
    ("CHIP_H", 56, "chip buffer height"),
    ("CHIP_PILL_Y", 6, "chip pill top inside the buffer"),
    ("CHIP_PILL_H", 42, "chip pill height"),
    ("CHIP_PADX", 22, "chip text side padding"),
    ("CHIP_BASE", 34, "chip text baseline inside the buffer = CHIP_PILL_Y + CHIP_PILL_H/2 + TXT_MID_BODY (NF_CHIP 20 caps centred on the pill; was 36 = 2 px low, owner fix 2026-12-16, SL-25)"),
    ("CHIP_Y", 70, "chip buffer top on the live plane (shipped; owner 75 -> 70)"),
    ("CHIP_H_OPEN", 64, "chip buffer height while the quick switch is OPEN: +8 rows for the L10 down-triangle tab (Down = adjust, owner 2026-12-16); ~9 KB .bss + 8 rows of VD clean"),
    ("CHIP_SRC_LCD", 233, "chip width in CANVAS px on the LCD (280 plane px x PAR 0.833; SL-26: the mockup uses this, never 280)"),
    ("QS_TAB_W", 196, "quick-switch tab under the open bar: FIXED width for the worst case 'RECENT 8/8 · 100%' + the down-triangle pinned right (RC6 audit: a content-sized tab made the triangle jump with every step)"),
    ("NAMEBAR_W", 320, "name bar (L10-style < name >) fixed width in a menu = 2 x BTN_W; arrows pinned (SL-27)"),
    ("PCOL_X", 264, "adjust screen parameter column left = MARGIN + DET_CURVE_W + NS_4"),
    ("ROW_ICON", 24, "parameter-row icon size (Lucide-style, like the L10 column)"),
    ("ADJ_CURVE_H", 160, "adjust screen curve box height: curve 160 + NS_3 + 6x4 patch chart 136 ends at 416 with the rows"),
]

# ---------------------------------------------------------------- font roles: role -> (device font, px, box h, css family, weight, tracking 1/16px)
FONTS = [   # role, device font, px, box h, css family, weight, tracking 1/16px, baked for GX9 (developer/gen/mkassets_gx9.py)
    ("cap",  "F_CAP18",  18, 22, "Barlow",           600, 0,  1),
    ("body", "F_MDB",    20, 24, "Barlow",           600, 0,  1),
    ("hdr",  "F_HDR24",  24, 29, "Barlow",           600, 0,  1),
    ("name", "F_NAME27", 27, 33, "Barlow Condensed", 600, 0,  1),
    ("row",  "F_ROW30",  30, 36, "Barlow",           600, 0,  1),
    ("chip", "F_MD",     20, 24, "Barlow",           500, 48, 1),
    ("xl",   "F_XL",     50, 60, "Barlow Condensed", 600, 0,  0),   # reserved: bake before use
    ("big",  "F_LBIG",   54, 65, "Barlow Condensed", 800, 0,  0),   # reserved: bake before use
]
FONT_USE = {
    "cap":  "smallest text (18 px, the floor): brand line, ISO/.CUBE tab, version, hint labels + keycap text",
    "body": "tile sub-lines, active-look bar text, the film DETAIL line, popup / sheet body text, ABOUT info-row labels",
    "hdr":  "header: wordmark, breadcrumb, clock",
    "name": "film names (grid flaps, DETAIL flap), tile titles, NONE, tab text, recipe card names, sheet titles, ABOUT values (Barlow Condensed: fits 88/96 names on one line)",
    "row":  "list rows only: label AND value on one baseline NL_ROW_TXT_BASE (SETTINGS, sheets, recipe editor, FINE-TUNE / VIDEO / PHOTO); a label that does not fit ends in an ellipsis, the DISP. box is the backup (owner 2026-12-18)",
    "chip": "live-view chip label only (3px tracking)",
    "xl":   "RESERVED (not baked): one big editor name (ORANGE, Highlights)",
    "big":  "RESERVED (not baked): hero values (+3, -30, 5300K) - digits and capitals only",
}
FONT_FILES = [  # (css family, weight, ttf) -- the same files mkassets.py bakes
    ("Barlow", 500, "Barlow-Medium.ttf"), ("Barlow", 600, "Barlow-SemiBold.ttf"),
    ("Barlow Condensed", 500, "BarlowCondensed-Medium.ttf"), ("Barlow Condensed", 600, "BarlowCondensed-SemiBold.ttf"),
    ("Barlow Condensed", 700, "BarlowCondensed-Bold.ttf"), ("Barlow Condensed", 800, "BarlowCondensed-ExtraBold.ttf"),
]

def gen_h():
    L = ["/* GENERATED by developer/tools/gx9/ui_tokens.py -- DO NOT EDIT. Edit the table there and re-run. */",
         "/* One source for the on-device UI and the HTML mockup (work/ui/tokens.css). Palette LOCKED (STYLE_RULE). */",
         "#pragma once", ""]
    L.append("/* ---- colours (RGBA = 0xAARRGGBB, gfx.h) ---- */")
    for n, hx, a, note in COLORS:
        r, g, b = hx[0:2], hx[2:4], hx[4:6]
        L.append("#define NC_%-14s RGBA(0x%s, 0x%s, 0x%s, %3d)   /* %s */" % (n.upper(), r.lower(), g.lower(), b.lower(), a, note))
    deep = dict((n, hx) for n, hx, a, _ in COLORS)["chrome_deep"].lower()
    L.append("#define NC_BACKDROP_OSD 0x%sffu                    /* chrome-deep in OSD byte order 0xRRGGBBAA (letterbox fill) */" % deep)
    L += ["", "/* ---- spacing scale: the ONLY gaps/paddings ---- */"]
    for i, v in enumerate(SPACING, 1):
        L.append("#define NS_%d %d" % (i, v))
    L += ["", "/* ---- layout (glass px, 740x493 square-pixel canvas) ---- */"]
    for n, v, note in LAYOUT:
        L.append("#define NL_%-15s %4d   /* %s */" % (n, v, note))
    L += ["", "/* ---- font roles (GX9 bake: developer/gen/mkassets_gx9.py -> gx9_assets.c; type scale docs/re/UI_TYPESCALE.md) ---- */"]
    for role, f, px, h, fam, w, tr, baked in FONTS:
        if not baked:
            L.append("/* NF_%s (%s %s %d, %dpx) RESERVED: add it to mkassets_gx9.py SPECS + here before use */" % (role.upper(), f, fam, w, px))
            continue
        L.append("#define NF_%-8s (&%s)   /* %s %d, %dpx, box %dpx */" % (role.upper(), f, fam, w, px, h))
        if tr:
            L.append("#define NF_%s_TRACK %d  /* letter tracking in 1/16 px */" % (role.upper(), tr))
    L += ["", "#if defined(SCR_W) && (SCR_W != NL_W || SCR_H != NL_H)",
          "#error \"nova_style.h is authored for the GX9 740x493 glass canvas: build with -DSCR_W=740 -DSCR_H=493\"",
          "#endif", ""]
    return "\n".join(L)

def gen_css():
    L = ["/* GENERATED by developer/tools/gx9/ui_tokens.py -- DO NOT EDIT. Same table as developer/gx9/payload/nova_style.h. */",
         "/* Canvas 740x493 = the true shape of the GX9 LCD glass (square px): 1 mockup px == 1 glass px. Text: top = baseline - px. */", ""]
    for fam, w, ttf in FONT_FILES:
        L.append("@font-face{font-family:'%s';font-weight:%d;font-style:normal;src:url('fonts/%s') format('truetype')}" % (fam, w, ttf))
    L += ["", ":root{"]
    for n, hx, a, _ in COLORS:
        if a == 255:
            L.append("  --c-%s:#%s;" % (n.replace("_", "-"), hx))
        else:
            L.append("  --c-%s:#%s%02X;" % (n.replace("_", "-"), hx, a))
    for i, v in enumerate(SPACING, 1):
        L.append("  --s%d:%dpx;" % (i, v))
    for n, v, _ in LAYOUT:
        L.append("  --%s:%dpx;" % (n.lower().replace("_", "-"), v))
    L.append("}")
    L.append("")
    for role, f, px, h, fam, w, tr, baked in FONTS:
        ls = ("letter-spacing:%gpx;" % (tr / 16.0)) if tr else ""
        L.append(".f-%s{font-family:'%s';font-weight:%d;font-size:%dpx;line-height:%dpx;%s}   /* %s */" % (role, fam, w, px, h, ls, f))
    L.append("")
    return "\n".join(L)


LAYOUT_GROUPS = [
    ("Canvas and display planes", lambda n: n in ("W", "H") or n.startswith(("PLANE_", "LCD_"))),
    ("Global shape", lambda n: n in ("MARGIN", "R", "FRAME", "FOCUS", "CHIP_FRAME")),
    ("Header", lambda n: n in ("HDR_BASE", "BATT_Y", "BATT_W", "BATT_H", "VER_GAP", "CLOCK_GAP") or n.startswith("CRUMB_")),
    ("HOME hub", lambda n: n.startswith(("BAR_", "TILE", "ICON"))),
    ("Tab bar", lambda n: n.startswith("TAB_")),
    ("Film grid and flaps", lambda n: n.startswith(("GRID_", "CELL_", "SB_", "STREAK", "FLAP_", "MARK_", "NAME", "ISO_", "BRAND_", "NONE_", "DOT_"))),
    ("Hint bar", lambda n: n.startswith(("KEY_", "HINT_", "DETAIL_", "TXT_MID"))),
    ("Content, lists and controls", lambda n: n == "CONTENT_Y" or n.startswith(("ROW_", "RCARD_", "RCP_", "TOGGLE_", "KNOB", "GAUGE_", "BTN_", "RADIO"))),
    ("Sheets and toasts", lambda n: n.startswith(("SHEET_", "TOAST_"))),
    ("Film detail", lambda n: n.startswith("DET_")),
    ("Keyboard", lambda n: n.startswith("KPAD_")),
    ("Live-view chip", lambda n: n.startswith("CHIP_")),
    ("Diagnostics (tester build)", lambda n: n.startswith("GEO_")),
]

def gen_md():
    L = ["# NOVAX9 on-device UI standard (GENERATED - do not edit)", "",
         "Generated by `developer/tools/gx9/ui_tokens.py` from the same table as the C header",
         "`developer/gx9/payload/nova_style.h` and the mockup's `work/ui/tokens.css`. To change a value, edit the table in",
         "`ui_tokens.py` and re-run it; `ui_tokens.py --check` fails if this file, the header or the CSS is stale.",
         "Every on-device menu - current and future (favourites, custom LUTs, recipes, settings, editors) - uses these",
         "defines and nothing else for sizes, spacing, colours and fonts.", "",
         "## Rules for every screen", "",
         "1. **Canvas = the glass.** Draw on the %dx%d square-pixel canvas (the true 3:2 shape of the rear LCD). The renderer"
         % (dict((n, v) for n, v, _ in LAYOUT)["W"], dict((n, v) for n, v, _ in LAYOUT)["H"]),
         "   maps it onto each display plane by that plane's aspect (rear LCD: 740 -> 864 px wide), so circles stay round.",
         "   Never draw in plane pixels.",
         "2. **No literal numbers or colours** in screen code: colours `NC_*`, spacing `NS_*`, geometry `NL_*`, fonts `NF_*`.",
         "   A missing value is added to the table first, then used.",
         "3. **Spacing** comes only from the scale NS_1..NS_5 (%s px) plus NL_MARGIN for the outer margin."
         % "/".join(str(v) for v in SPACING),
         "4. **Shape:** flat Metro, corners NL_R; resting frame NL_FRAME in NC_BORDER; focus/selection NL_FOCUS in NC_PRIMARY",
         "   (gold is the ONLY accent - palette locked, docs/re/STYLE_RULE.md). Brand box colours are data, never chrome.",
         "5. **Text** is placed by BASELINE with a font ROLE (table below), never a raw font. Five text roles: NF_CAP 18,",
         "   NF_BODY 20, NF_HDR 24, NF_NAME 27 (Barlow Condensed), NF_ROW 30 (list rows: label and value) - all SemiBold, nothing below 18 px",
         "   (docs/re/UI_TYPESCALE.md: why, the fit check, the KB budget). A new face goes into developer/gen/mkassets_gx9.py.",
         "   In the mockup CSS: top = baseline - px (each `.f-*` class sets line-height to the device glyph box).",
         "6. **Same skeleton on every screen:** header (`nova_ui_header`), optional tab bar (`nova_tab_bar`, track at",
         "   NL_TAB_Y), content from NL_GRID_Y (or y64 without tabs), hint bar (`nova_hintbar`) at the bottom.",
         "7. **Prove it:** add/update the frame in `work/ui/gx9-ui-roadmap.html`, render with `developer/tools/gx9/ui_shots.py`,",
         "   and keep `developer/gx9/emu/gx9emu_uidiff.py` (mockup vs simulator glass view) and the roundness gate green.", "",
         "## Building blocks (C, developer/gx9/payload/nova_gfx_glue.c)", "",
         "| Need | Use |", "|---|---|",
         "| backdrop, header + breadcrumb | `nova_scene_backdrop()`, `nova_ui_header(crumb)` |",
         "| tab bar (+ zone ring) | `nova_tab_bar(tabs, n, active)` |",
         "| 3-column grid cells | `nova_grid3()` with `struct nrect` |",
         "| film / LUT flap, NONE cell | `nova_film_flap()`, `nova_flap()`, `nova_none_cell()` |",
         "| HOME tile + icon | `nova_home_tile()`, `nova_tile_icon()` |",
         "| focus frame, applied dot, mark band x | `nova_cell_frame()`, `nova_applied_dot()`, `nova_mark_x()` |",
         "| hint bar (+ film-screen DETAIL line), keycaps | `nova_hintbar(items, n, detail)`, `nova_keycap()`, `nova_dpad_glyph()` |",
         "| filled triangles (breadcrumb separator, keycap arrows) | `nova_tri()` (anti-aliased, SVG polygon geometry) |",
         "| anti-aliased strokes / rings | `nova_aaline()` (butt or round caps), `nova_ring()` |",
         "| text helpers | `nova_name_fit()` (one line / two lines / cut; gate: gx9emu_namefit.py), `nova_cat()`, `nova_cat_up()`, `nova_utoa()` |",
         "| read-only info rows (ABOUT, 0.2.3) | `nova_about_scene()` pattern: rows from NL_CONTENT_Y at NL_ROW_PITCH (max 6), width SCR_W - 2*NL_MARGIN - NL_SB_LANE; LABEL NF_BODY NC_MUTED_FG on NL_ROW_VAL_BASE, VALUE NF_NAME NC_FG right-aligned on NL_ROW_BASE, inset NL_ROW_PADX; NL_FRAME rule in NC_TRACK at the row bottom; missing state NC_WARNING. Row content rule: docs/DOCS_GUIDE.md \"ABOUT (info) screen rule\" |",
         "| sheet / editor rows: label + value, value strip | `nova_sheet_row_text()` (label + value NF_ROW on NL_ROW_TXT_BASE; the label is ellipsized to the room the value leaves, NS_2 gap), `nova_focus_frame()`, `nova_value_row(x, y, w, lab, val, kind, v, vmax, focus)` (kind 0 plain, 1 fill-from-left, 2 centre-zero + tick; focused = NC_ACCENT surface + NC_PRIMARY fill + two clipped text passes; unfocused fill NC_ACCENT, never lighter than the focused row, SL-31) |",
         "| recipe card / recipe editor (0.3.0) | `nova_rcp_card()` (swatch, name NC_FG, sub-line, applied dot; NEW = stroked plus icon), `nova_rcp_edit_scene()` (tab bar + ART box + `nova_value_row` column; an art marker is gold only while its selector row has focus); WHEEL design D (RC7c): `nova_rcp_wheel_art()` over `nova_rcp_halo()` (per-pixel 40 % hue field, RCP_ATAN), Hue row `nova_rcp_hue_row()` (RCP_SWATCH before the name) |",
         "| HOME tile states | focused + enabled = solid NC_PRIMARY; enabled = icon NC_PRIMARY, label NC_FG, sub NC_MUTED_FG (mockup `.tile.en`); disabled = NC_DISABLED with the gold focus outline when focused |", ""]
    L += ["## Colours (NC_*)", "", "| Define | Value | Use |", "|---|---|---|"]
    for n, hx, a, note in COLORS:
        L.append("| `NC_%s` | `#%s`%s | %s |" % (n.upper(), hx, "" if a == 255 else " alpha %d" % a, note))
    L += ["", "## Spacing scale (NS_*)", "", "| Define | px |", "|---|---|"]
    for i, v in enumerate(SPACING, 1):
        L.append("| `NS_%d` | %d |" % (i, v))
    L += ["", "## Layout (NL_*, glass px)", ""]
    done = set()
    for title, pred in LAYOUT_GROUPS:
        rows = [(n, v, note) for n, v, note in LAYOUT if pred(n) and n not in done]
        if not rows: continue
        L += ["### " + title, "", "| Define | px | Rule |", "|---|---|---|"]
        for n, v, note in rows:
            L.append("| `NL_%s` | %d | %s |" % (n, v, note)); done.add(n)
        L.append("")
    rest = [(n, v, note) for n, v, note in LAYOUT if n not in done]
    if rest:
        L += ["### Other", "", "| Define | px | Rule |", "|---|---|---|"] + ["| `NL_%s` | %d | %s |" % r for r in rest] + [""]
    L += ["## Font roles (NF_*)", "", "| Role | Device font | Face | px (glyph box) | Use |", "|---|---|---|---|---|"]
    for role, f, px, h, fam, w, tr, baked in FONTS:
        extra = (", tracking %g px" % (tr / 16.0)) if tr else ""
        L.append("| `NF_%s` | `%s` | %s %d | %d (%d)%s | %s |" % (role.upper(), f, fam, w, px, h, extra, FONT_USE.get(role, "")))
    L.append("")
    return "\n".join(L)

def main():
    want = {OUT_H: gen_h(), OUT_CSS: gen_css(), OUT_MD: gen_md()}
    if "--check" in sys.argv:
        stale = [p for p, txt in want.items() if not os.path.exists(p) or open(p).read() != txt]
        for p in stale: print("STALE:", os.path.relpath(p, ROOT))
        sys.exit(1 if stale else 0)
    for p, txt in want.items():
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(txt)
        print("wrote", os.path.relpath(p, ROOT))

if __name__ == "__main__":
    main()
