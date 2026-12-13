#!/usr/bin/env python3
"""Generate Leica-style .cube 3D LUTs (sRGB in/out, 33^3).

A homage to the Leica rendering signature, NOT Leica's proprietary colour science:
neutral-cool white balance, firm S-curve with rolled-off highlights and deep blacks,
measured saturation (restrained, natural reds/skin), a subtle cool-shadow / warm-highlight
split-tone ("Leica glow"). Plus a Leica Monochrom look.

Works in Lightroom / Capture One / DaVinci / Premiere now; same files load in-camera
once NOVAX9 ships user-.cube support (currently 'planned').
"""
import numpy as np

N = 33  # grid size (33 = standard high-quality)

# --- building blocks (operate on sRGB-gamma values in [0,1], vectorised) ---
def scurve(x, strength, pivot=0.5):
    # smooth contrast S-curve around pivot; strength 0=none
    t = (x - pivot)
    return np.clip(pivot + t * (1 + strength * (1 - np.abs(t) * 2)), 0, 1)

def highlight_rolloff(x, amount):
    # gentle compressive knee above 0.7: reduces highlight slope (rolled-off look)
    # while keeping white near white (x=1 -> ~0.97 at amount=0.12). Monotonic.
    knee = 0.7
    hi = knee + (x - knee) / (1 + amount * (x - knee) / (1 - knee))
    return np.where(x > knee, hi, x)

def luma(rgb):
    return rgb @ np.array([0.2126, 0.7152, 0.0722])

def saturate(rgb, s):
    l = luma(rgb)[..., None]
    return np.clip(l + (rgb - l) * s, 0, 1)

def splittone(rgb, shadow, highlight):
    # shadow/highlight are RGB nudges; luma-weighted
    l = luma(rgb)[..., None]
    w_hi = np.clip((l - 0.5) * 2, 0, 1)
    w_lo = np.clip((0.5 - l) * 2, 0, 1)
    return np.clip(rgb + w_lo * shadow + w_hi * highlight, 0, 1)

def wb(rgb, mult):
    return np.clip(rgb * mult, 0, 1)

# --- the looks ---
def leica_color(rgb):
    x = wb(rgb, np.array([0.985, 1.0, 1.015]))          # slight cool
    x = scurve(x, 0.28)                                  # firm contrast
    x = highlight_rolloff(x, 0.12)                        # soft highlights
    x = np.clip(x - 0.012, 0, 1)                          # deep blacks
    x = saturate(x, 1.10)                                 # restrained richness
    # Leica reds a touch deeper, greens a touch calmer
    x[..., 0] = np.clip(x[..., 0] * 1.03, 0, 1)
    x[..., 1] = np.clip(x[..., 1] * 0.985, 0, 1)
    x = splittone(x, shadow=np.array([-0.004, 0.004, 0.012]),   # cool/teal shadows
                     highlight=np.array([0.010, 0.004, -0.008])) # warm highlights
    return np.clip(x, 0, 1)

def leica_standard(rgb):  # punchier everyday
    x = wb(rgb, np.array([0.99, 1.0, 1.005]))
    x = scurve(x, 0.38)
    x = highlight_rolloff(x, 0.08)
    x = np.clip(x - 0.015, 0, 1)
    x = saturate(x, 1.18)
    x[..., 0] = np.clip(x[..., 0] * 1.04, 0, 1)
    x = splittone(x, shadow=np.array([-0.006, 0.002, 0.010]),
                     highlight=np.array([0.012, 0.006, -0.006]))
    return np.clip(x, 0, 1)

def leica_monochrom(rgb):  # deep B&W, strong micro-contrast
    l = luma(rgb)
    l = scurve(l, 0.42)
    l = np.clip(l - 0.02, 0, 1)                           # deep blacks
    l = l - 0.06 * np.clip((l - 0.75) / 0.25, 0, 1) ** 2  # highlight shoulder
    g = np.clip(l, 0, 1)[..., None]
    tone = np.array([0.997, 1.0, 1.004])                  # whisper-cool neutral
    return np.clip(g * tone, 0, 1)

# --- grid + .cube writer (spec: R fastest, then G, then B) ---
def build_grid():
    axis = np.linspace(0, 1, N)
    b, g, r = np.meshgrid(axis, axis, axis, indexing='ij')  # b outer, r inner
    return np.stack([r, g, b], axis=-1).reshape(-1, 3)      # rows ordered R-fastest

def write_cube(path, title, fn):
    grid = build_grid()
    out = fn(grid.copy())
    assert out.shape == grid.shape
    with open(path, 'w') as f:
        f.write(f'TITLE "{title}"\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        for r, g, b in out:
            f.write(f'{r:.6f} {g:.6f} {b:.6f}\n')
    return out

def selftest():
    # identity LUT round-trips; ordering correct
    grid = build_grid()
    ident = write_cube('/tmp/_id.cube', 't', lambda x: x)
    assert np.allclose(ident, grid), 'identity/order broken'
    # Leica look: black stays near black, white near white, mid stays mid-ish
    for fn in (leica_color, leica_standard, leica_monochrom):
        o = fn(np.array([[0.0,0,0],[1.0,1,1],[0.5,0.5,0.5]]))
        assert o[0].max() < 0.05, 'black lifted too much'
        assert o[1].min() > 0.90, 'white crushed'
        assert 0.35 < luma(o[2:3])[0] < 0.65, 'midtone drifted'
    # monochrom is grayscale
    mo = leica_monochrom(np.array([[0.8,0.2,0.2]]))
    assert abs(mo[0,0]-mo[0,2]) < 0.02, 'mono not neutral'
    print('selftest OK')

if __name__ == '__main__':
    import sys
    selftest()
    outdir = sys.argv[1] if len(sys.argv) > 1 else '.'
    looks = [('Leica Classic Color', 'Leica_Classic_Color', leica_color),
             ('Leica Standard', 'Leica_Standard', leica_standard),
             ('Leica Monochrom', 'Leica_Monochrom', leica_monochrom)]
    for title, name, fn in looks:
        p = f'{outdir}/{name}.cube'
        write_cube(p, title, fn)
        print('wrote', p)
