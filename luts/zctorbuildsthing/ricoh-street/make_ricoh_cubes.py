#!/usr/bin/env python3
"""Ricoh GR III "Street Collection" JPEG recipes -> sRGB 33^3 .cube 3D LUTs.

Source of the recipes (camera settings, not LUTs):
  https://ricohrecipes.com/the-street-collection/  (GR III / GR IIIx)

These .cube files are an APPROXIMATION of the tone+colour of each recipe. A 3D
colour LUT can reproduce white balance, saturation, hue, contrast, highlight/
shadow contrast, high/low-key brightness and colour-tone bias. It CANNOT
reproduce the spatial / sensor parts of a recipe: Clarity, Sharpness, Grain,
Shading/vignetting, Peripheral Illumination, Highlight/Shadow dynamic-range
Correction, or High-ISO NR. Those are listed per recipe but not baked in.

Colour-pipeline building blocks reused from the Leica generator (same repo of
scratch tools). sRGB-gamma in/out, values in [0,1], fully vectorised.
"""
import numpy as np

N = 33  # grid size (33 = standard high quality, matches the Leica .cube set)

# ---- building blocks (sRGB-gamma, [0,1]) -----------------------------------
def luma(rgb):
    return rgb @ np.array([0.2126, 0.7152, 0.0722])

def wb(rgb, mult):
    return np.clip(rgb * np.asarray(mult), 0, 1)

def scurve(x, strength, pivot=0.5):
    t = x - pivot
    return np.clip(pivot + t * (1 + strength * (1 - np.abs(t) * 2)), 0, 1)

def highlight_rolloff(x, amount, knee=0.7):
    hi = knee + (x - knee) / (1 + amount * (x - knee) / (1 - knee))
    return np.where(x > knee, hi, x)

def region_contrast(x, amount, hi):
    """Push contrast in one tonal half. hi=True -> highlights (above 0.5),
    hi=False -> shadows (below 0.5). amount>0 harder, <0 softer. Monotonic."""
    if amount == 0:
        return x
    w = np.clip((x - 0.5) * 2, 0, 1) if hi else np.clip((0.5 - x) * 2, 0, 1)
    pivot = 0.75 if hi else 0.25
    t = x - pivot
    return np.clip(x + w * amount * t, 0, 1)

def key_shift(x, amount):
    """High/low key: lift or drop midtones, tapering to 0 at black/white."""
    if amount == 0:
        return x
    w = 1 - np.abs(x - 0.5) * 2          # 1 at mid, 0 at ends
    return np.clip(x + amount * np.clip(w, 0, 1), 0, 1)

def saturate(rgb, s):
    l = luma(rgb)[..., None]
    return np.clip(l + (rgb - l) * s, 0, 1)

def hue_rotate(rgb, degrees):
    """Luma-preserving hue rotation (standard YIQ-style rotation matrix)."""
    if degrees == 0:
        return rgb
    a = np.radians(degrees)
    c, s = np.cos(a), np.sin(a)
    # luma-preserving rotation about the grey axis (Graphics Gems)
    m = np.array([
        [0.213 + c*0.787 - s*0.213, 0.715 - c*0.715 - s*0.715, 0.072 - c*0.072 + s*0.928],
        [0.213 - c*0.213 + s*0.143, 0.715 + c*0.285 + s*0.140, 0.072 - c*0.072 - s*0.283],
        [0.213 - c*0.213 - s*0.787, 0.715 - c*0.715 + s*0.715, 0.072 + c*0.928 + s*0.072],
    ])
    return np.clip(rgb @ m.T, 0, 1)

def splittone(rgb, shadow, highlight):
    l = luma(rgb)[..., None]
    w_hi = np.clip((l - 0.5) * 2, 0, 1)
    w_lo = np.clip((0.5 - l) * 2, 0, 1)
    return np.clip(rgb + w_lo * np.asarray(shadow) + w_hi * np.asarray(highlight), 0, 1)

# ---- Ricoh-unit -> operation scale factors (approximation constants) --------
K_WB_WARM = 0.009   # per amber(+)/blue(-) unit: R up, B down
K_WB_TINT = 0.006   # per green(+)/magenta(-) unit: G up
K_SAT     = 0.11    # per saturation unit
K_HUE     = 3.0     # degrees per hue unit
K_CON     = 0.075   # overall-contrast scurve strength per unit
K_RCON    = 0.055   # highlight/shadow region-contrast per unit
K_KEY     = 0.016   # high/low-key midtone lift per unit

# base white-balance mode -> baseline multiplier (shift applied on top)
WB_BASE = {
    'Daylight':  (1.00, 1.00, 1.00),
    'Auto':      (1.00, 1.00, 1.00),
    'Shade':     (1.08, 1.00, 0.90),     # shade WB renders strongly warm (vs daylight)
    'CT5500K':   (1.00, 1.00, 1.00),
}

def wb_from_shift(shift):
    """shift dict like {'A':10,'G':4} or {'B':6,'G':4}. Returns RGB multiplier."""
    amber = shift.get('A', 0) - shift.get('B', 0)
    green = shift.get('G', 0) - shift.get('M', 0)
    r = 1 + K_WB_WARM * amber - 0.004 * green
    g = 1 + K_WB_TINT * green
    b = 1 - K_WB_WARM * amber - 0.004 * green
    return (r, g, b)

# base film-simulation character (applied before the recipe's own contrast/sat)
def base_positive_film(x):          # slide film: firm toe, soft shoulder, rich
    x = scurve(x, 0.12)
    x = highlight_rolloff(x, 0.07)
    return saturate(x, 1.06)

def base_standard(x):
    return scurve(x, 0.04)

def base_cross_process(x):          # low-contrast, lifted blacks, teal/yellow
    x = scurve(x, -0.08)
    x = np.clip(x + 0.03 * (1 - x), 0, 1)                 # lift blacks
    x = splittone(x, shadow=(-0.02, 0.03, 0.05),         # teal shadows
                     highlight=(0.04, 0.03, -0.05))      # yellow-green highs
    return x

BASES = {'Positive Film': base_positive_film,
         'Standard': base_standard,
         'Cross Process': base_cross_process}

# ---- generic recipe renderer ----------------------------------------------
def render(rgb, r):
    x = wb(rgb, WB_BASE[r['wb']])                       # 1. base WB
    x = wb(x, wb_from_shift(r['shift']))                # 2. WB shift
    x = BASES[r['base']](x)                             # 3. film-sim base
    x = scurve(x, K_CON * r['contrast'])                # 4. overall contrast
    x = region_contrast(x, K_RCON * r['chi'], hi=True)  # 5. highlight contrast
    x = region_contrast(x, K_RCON * r['cshad'], hi=False)  #    shadow contrast
    x = key_shift(x, K_KEY * r['key'])                  # 6. high/low key
    x = saturate(x, 1 + K_SAT * r['sat'])               # 7. saturation
    x = hue_rotate(x, K_HUE * r['hue'])                 # 8. hue
    if r.get('tone') == 'Blue':                         # 9. colour tone bias
        x = splittone(x, shadow=(-0.01, 0.0, 0.03), highlight=(-0.01, 0.0, 0.02))
    return np.clip(x, 0, 1)

# ---- the five Street-Collection recipes ------------------------------------
# (parameters verbatim from ricohrecipes.com/the-street-collection/)
RECIPES = [
    dict(name='Ricoh_Kodak_Chrome', title='Ricoh GR - Kodak Chrome',
         base='Positive Film', sat=+3, hue=-1, key=-2, contrast=-2, chi=+2, cshad=-4,
         wb='Daylight', shift={'A':10, 'G':4},
         note='Classic Kodak slide aesthetic. Clarity +2, Sharpness +1 (not in LUT).'),
    dict(name='Ricoh_Color_Film', title='Ricoh GR - Color Film',
         base='Standard', sat=+1, hue=+1, key=+1, contrast=+1, chi=+2, cshad=-4,
         wb='Auto', shift={'A':9, 'G':2},
         note='Generic colour-film look. Clarity -1, Sharpness +1 (not in LUT).'),
    dict(name='Ricoh_Royal_Supra', title='Ricoh GR - Royal Supra',
         base='Positive Film', sat=+2, hue=-4, key=+1, contrast=+4, chi=-4, cshad=-3,
         wb='Shade', shift={'B':6, 'G':4},
         note='Kodak Royal Supra / Royal Gold negative. Clarity +4, Sharpness +1 (not in LUT).'),
    dict(name='Ricoh_Natural_Negative', title='Ricoh GR - Natural Negative',
         base='Positive Film', sat=-2, hue=+2, key=-1, contrast=-2, chi=+3, cshad=-4,
         wb='Daylight', shift={'A':8, 'G':2},
         note='Subdued natural print-film colour. Clarity +2, Sharpness +1, Shading -1 (not in LUT).'),
    dict(name='Ricoh_Xpro_Teal', title='Ricoh GR - Xpro Teal',
         base='Cross Process', sat=+2, hue=-2, key=-2, contrast=-4, chi=-4, cshad=-4,
         wb='CT5500K', shift={'A':5, 'G':1}, tone='Blue',
         note='Cross-process; blues shift to teal. Clarity -2, Sharpness -1 (not in LUT).'),
]

# ---- grid + .cube writer (spec: R fastest, then G, then B) -----------------
def build_grid():
    axis = np.linspace(0, 1, N)
    b, g, r = np.meshgrid(axis, axis, axis, indexing='ij')
    return np.stack([r, g, b], axis=-1).reshape(-1, 3)

def write_cube(path, title, fn):
    grid = build_grid()
    out = fn(grid.copy())
    assert out.shape == grid.shape
    with open(path, 'w') as f:
        f.write(f'TITLE "{title}"\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        for rr, gg, bb in out:
            f.write(f'{rr:.6f} {gg:.6f} {bb:.6f}\n')
    return out

def selftest():
    grid = build_grid()
    ident = write_cube('/tmp/_id_ricoh.cube', 't', lambda x: x)
    assert np.allclose(ident, grid), 'identity/order broken'
    probe = np.array([[0.0,0,0],[1.0,1,1],[0.5,0.5,0.5]])
    for r in RECIPES:
        o = render(probe.copy(), r)
        # monotonic sanity: white stays bright, midtone stays mid, output in range.
        assert o[1].min() > 0.80, f'{r["name"]}: white crushed'
        assert 0.30 < luma(o[2:3])[0] < 0.70, f'{r["name"]}: midtone drifted'
        assert (o >= 0).all() and (o <= 1).all(), f'{r["name"]}: out of range'
        # black: most recipes keep blacks low; cross-process lifts them on purpose.
        cap = 0.18 if r['base'] == 'Cross Process' else 0.06
        assert o[0].max() < cap, f'{r["name"]}: black lifted too much ({o[0].max():.3f})'
    # warm recipe (Kodak Chrome, A:10) must be warmer than neutral grey:
    k = render(np.array([[0.5,0.5,0.5]]), RECIPES[0])[0]
    assert k[0] > k[2], 'amber WB not applied (R should exceed B)'
    print('selftest OK')

if __name__ == '__main__':
    import sys
    selftest()
    outdir = sys.argv[1] if len(sys.argv) > 1 else '.'
    for r in RECIPES:
        p = f'{outdir}/{r["name"]}.cube'
        write_cube(p, r['title'], lambda x, r=r: render(x, r))
        print('wrote', p)
