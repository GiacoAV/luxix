#!/usr/bin/env python3
"""lr.py - Lightroom / Adobe Camera Raw preset reader and an approximate Lightroom-like colour model.

Two halves, kept apart on purpose (the model is meant to be ported to a browser converter):
  * parsers: parse_lrtemplate_text(text) and parse_xmp_text(text) -> (settings dict, name or None).
    These are the only place text is handled; no file I/O happens in this module except load_preset(path).
  * model:   build_model(settings) -> (fn, warnings). fn is a pure numpy function rgb01 (...,3) -> rgb01 (...,3),
    display-referred sRGB 0..1, vectorised. No scipy, no I/O, no global state.

HONESTY NOTE. Adobe does not publish the math behind its sliders. This model is an approximation built from the
documented intent of each control (which tones / hues it targets, which direction it moves them) and tuned to look
plausible, not a reimplementation. It will not match Lightroom pixel for pixel. Spatial tools (clarity, texture,
dehaze, grain, vignette, sharpening, noise reduction, lens corrections) and embedded profile tables cannot be
expressed as a colour LUT at all; they are reported as warnings, never silently dropped.

Order of operations (the order a LUT applies them; documented in README.md):
  1. white balance shift  (IncrementalTemperature / IncrementalTint, linear light)
  2. exposure             (Exposure2012, linear light, soft highlight shoulder)
  3. tone                 (Contrast2012, Highlights/Shadows/Whites/Blacks2012, parametric curve, point curve
                           ToneCurvePV2012, then per-channel ToneCurvePV2012Red/Green/Blue) - one 1D curve per channel
  4. HSL                  (8 bands: hue / saturation / luminance)  - skipped in B&W mode, as in Lightroom
  5. grayscale            (ConvertToGrayscale + GrayMixer 8 bands)
  6. colour grading       (ColorGrade* shadows/midtones/highlights/global, or legacy SplitToning*)
  7. saturation / vibrance
"""
import re
import numpy as np

# ------------------------------------------------------------------------------------------------------------------
# errors
# ------------------------------------------------------------------------------------------------------------------
class PresetError(ValueError):
    """a preset file that cannot be read (bad syntax, no settings)"""


# ------------------------------------------------------------------------------------------------------------------
# value helpers
# ------------------------------------------------------------------------------------------------------------------
def _scalar(s):
    """XMP attribute / text -> bool, int, float or str ("+0.50" -> 0.5, "True" -> True)"""
    if not isinstance(s, str):
        return s
    t = s.strip()
    if t.lower() in ('true', 'false'):
        return t.lower() == 'true'
    try:
        if re.fullmatch(r'[+-]?\d+', t):
            return int(t)
        if re.fullmatch(r'[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?', t):
            return float(t)
    except ValueError:
        pass
    return t


def _num(settings, key, default=0.0):
    v = settings.get(key, default)
    if isinstance(v, bool):
        return float(v)
    if isinstance(v, (int, float)):
        return float(v)
    v = _scalar(v) if isinstance(v, str) else v
    return float(v) if isinstance(v, (int, float)) else default


def _truthy(v):
    if isinstance(v, str):
        v = _scalar(v)
    return bool(v) and v not in (0, 0.0, '', 'False', 'false')


def _curve_points(v):
    """a tone curve value in either form -> (k,2) float array in 0..255, or None.
    lrtemplate: flat list [x0, y0, x1, y1, ...]; xmp: list of "x, y" strings."""
    if v is None:
        return None
    if isinstance(v, dict):
        v = [v[k] for k in sorted(k for k in v if isinstance(k, int))]
    flat = []
    try:
        for item in v if isinstance(v, (list, tuple)) else [v]:
            if isinstance(item, str):
                flat += [float(x) for x in re.split(r'[,\s]+', item.strip()) if x]
            else:
                flat.append(float(item))
    except (TypeError, ValueError):                      # not a curve (a list of mask / gradient tables, text)
        return None
    if len(flat) < 4 or len(flat) % 2:
        return None
    p = np.array(flat, np.float64).reshape(-1, 2)
    return p


# ------------------------------------------------------------------------------------------------------------------
# .lrtemplate (Lua table constructor) parser
# ------------------------------------------------------------------------------------------------------------------
_LUA_TOKEN = re.compile(r'''
    (?P<ws>\s+) |
    (?P<comment>--\[(?P<ceq>=*)\[.*?\](?P=ceq)\]|--[^\n]*) |
    (?P<long>\[(?P<leq>=*)\[.*?\](?P=leq)\]) |
    (?P<str>"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*') |
    (?P<num>0[xX][0-9a-fA-F]+|(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?) |
    (?P<name>[A-Za-z_][A-Za-z0-9_]*) |
    (?P<op>[{}=,;\[\]\-+])
''', re.S | re.X)

_ESC = {'n': '\n', 't': '\t', 'r': '\r', '\\': '\\', '"': '"', "'": "'", '\n': '\n', 'a': '\a', 'b': '\b',
        'f': '\f', 'v': '\v'}


def _lua_unescape(body):
    out = []; i = 0
    while i < len(body):
        c = body[i]
        if c == '\\' and i + 1 < len(body):
            n = body[i + 1]
            if n.isdigit():
                m = re.match(r'\d{1,3}', body[i + 1:]).group(0)
                out.append(chr(int(m) & 0xff)); i += 1 + len(m); continue
            out.append(_ESC.get(n, n)); i += 2; continue
        out.append(c); i += 1
    return ''.join(out)


def _lua_tokens(text):
    pos = 0; toks = []
    while pos < len(text):
        m = _LUA_TOKEN.match(text, pos)
        if not m:
            line = text.count('\n', 0, pos) + 1
            raise PresetError('lrtemplate: unexpected character %r at line %d' % (text[pos], line))
        pos = m.end()
        if m.group('ws') is not None or m.group('comment') is not None:
            continue
        if m.group('long') is not None:
            s = m.group('long'); n = len(m.group('leq')) + 2
            body = s[n:-n]
            if body.startswith('\n'):
                body = body[1:]
            toks.append(('str', body))
        elif m.group('str') is not None:
            toks.append(('str', _lua_unescape(m.group('str')[1:-1])))
        elif m.group('num') is not None:
            t = m.group('num')
            toks.append(('num', int(t, 16) if t[:2].lower() == '0x' else (float(t) if re.search(r'[.eE]', t) else int(t))))
        elif m.group('name') is not None:
            toks.append(('name', m.group('name')))
        else:
            toks.append(('op', m.group('op')))
    return toks


class _LuaParser:
    def __init__(self, toks):
        self.t = toks; self.i = 0

    def peek(self, k=0):
        j = self.i + k
        return self.t[j] if j < len(self.t) else ('eof', None)

    def take(self, kind=None, val=None):
        tok = self.peek()
        if (kind and tok[0] != kind) or (val is not None and tok[1] != val):
            raise PresetError('lrtemplate: expected %s, got %r' % (val or kind, tok[1]))
        self.i += 1
        return tok

    def value(self):
        k, v = self.peek()
        if k == 'op' and v == '{':
            return self.table()
        if k == 'op' and v in '-+':
            self.i += 1
            k2, v2 = self.take('num')
            return -v2 if v == '-' else v2
        if k in ('num', 'str'):
            self.i += 1
            return v
        if k == 'name':
            self.i += 1
            if v == 'true': return True
            if v == 'false': return False
            if v == 'nil': return None
            if v in ('ZSTR', 'LOC'):                      # localised string: ZSTR "$$$/key=Default"
                s = self.value()
                if isinstance(s, str) and s.startswith('$$$/') and '=' in s:
                    s = s.split('=', 1)[1]
                return s
            return v                                     # bare identifier: keep as text
        raise PresetError('lrtemplate: unexpected token %r' % (v,))

    def table(self):
        self.take('op', '{')
        keyed = {}; pos = []
        while True:
            k, v = self.peek()
            if k == 'op' and v == '}':
                self.i += 1; break
            if k == 'eof':
                raise PresetError('lrtemplate: unterminated table')
            if k == 'name' and self.peek(1) == ('op', '='):
                self.i += 2; keyed[v] = self.value()
            elif k == 'op' and v == '[':
                self.i += 1; key = self.value(); self.take('op', ']'); self.take('op', '=')
                keyed[key] = self.value()
            else:
                pos.append(self.value())
            k, v = self.peek()
            if k == 'op' and v in (',', ';'):
                self.i += 1
            elif not (k == 'op' and v == '}'):
                raise PresetError('lrtemplate: expected "," or "}", got %r' % (v,))
        if keyed and pos:
            for n, x in enumerate(pos, 1):
                keyed.setdefault(n, x)
            return keyed
        return keyed if keyed else pos


def _find_key(obj, key):
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for v in obj.values():
            r = _find_key(v, key)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = _find_key(v, key)
            if r is not None:
                return r
    return None


def parse_lrtemplate_text(text):
    """Lightroom Classic .lrtemplate text -> (settings dict, title or None)"""
    toks = _lua_tokens(text)
    p = _LuaParser(toks)
    # the root is `s = { ... }` or `return { ... }`: skip to the first table constructor
    while p.peek()[0] != 'eof' and p.peek() != ('op', '{'):
        p.i += 1
    if p.peek()[0] == 'eof':
        raise PresetError('lrtemplate: no table found')
    root = p.table()
    settings = _find_key(root, 'settings')
    if not isinstance(settings, dict) or not settings:
        raise PresetError('lrtemplate: no "settings = { ... }" block found')
    title = root.get('title') if isinstance(root, dict) else None
    if not isinstance(title, str):
        title = _find_key(root, 'title')
    if isinstance(title, str) and title.startswith('$$$/') and '=' in title:
        title = title.split('=', 1)[1]
    clean = {}
    for k, v in settings.items():
        if isinstance(k, str):
            clean[k] = v
    return clean, (title if isinstance(title, str) and title.strip() else None)


# ------------------------------------------------------------------------------------------------------------------
# .xmp (Adobe Camera Raw / Lightroom preset) parser
# ------------------------------------------------------------------------------------------------------------------
NS = {'x': 'adobe:ns:meta/', 'rdf': 'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
      'crs': 'http://ns.adobe.com/camera-raw-settings/1.0/', 'dc': 'http://purl.org/dc/elements/1.1/',
      'xmp': 'http://ns.adobe.com/xap/1.0/', 'tiff': 'http://ns.adobe.com/tiff/1.0/',
      'exif': 'http://ns.adobe.com/exif/1.0/', 'photoshop': 'http://ns.adobe.com/photoshop/1.0/',
      'xml': 'http://www.w3.org/XML/1998/namespace'}
_RDF = '{%s}' % NS['rdf']; _CRS = '{%s}' % NS['crs']


def _fix_namespaces(text):
    """declare well-known prefixes that are used but not declared (hand-edited presets), so the XML parses"""
    m = re.search(r'<(?![?!])([A-Za-z_][\w.:-]*)', text)
    if not m:
        return text
    missing = []
    for pfx, uri in NS.items():
        if pfx == 'xml':
            continue
        if re.search(r'[<\s/]%s:' % pfx, text) and ('xmlns:%s=' % pfx) not in text:
            missing.append(' xmlns:%s="%s"' % (pfx, uri))
    if not missing:
        return text
    return text[:m.end()] + ''.join(missing) + text[m.end():]


def _local(tag):
    return tag.split('}', 1)[1] if '}' in tag else tag.split(':')[-1]


def _xmp_value(el):
    """child element of a Description -> python value (Seq/Bag -> list, Alt -> first item, nested Description -> dict)"""
    for coll in ('Seq', 'Bag'):
        c = el.find(_RDF + coll)
        if c is not None:
            return [(li.text or '').strip() for li in c.findall(_RDF + 'li')]
    a = el.find(_RDF + 'Alt')
    if a is not None:
        lis = a.findall(_RDF + 'li')
        for li in lis:
            if li.get('{%s}lang' % NS['xml']) == 'x-default':
                return (li.text or '').strip()
        return (lis[0].text or '').strip() if lis else ''
    d = el.find(_RDF + 'Description')
    if d is not None:
        return _xmp_desc(d)
    if el.get(_RDF + 'parseType') == 'Resource' or len(el):
        return _xmp_desc(el)
    return _scalar(el.text or '')


def _xmp_desc(desc):
    out = {}
    for k, v in desc.attrib.items():
        if k.startswith(_CRS):
            out[_local(k)] = _scalar(v)
    for ch in desc:
        if isinstance(ch.tag, str) and ch.tag.startswith(_CRS):
            out[_local(ch.tag)] = _xmp_value(ch)
    return out


def parse_xmp_text(text):
    """Camera Raw / Lightroom .xmp text -> (settings dict, name or None)"""
    import xml.etree.ElementTree as ET
    if '<!ENTITY' in text or '<!DOCTYPE' in text:
        raise PresetError('xmp: DOCTYPE / ENTITY declarations are not allowed in a preset')
    try:
        root = ET.fromstring(_fix_namespaces(text))
    except ET.ParseError as e:
        raise PresetError('xmp: not well-formed XML (%s)' % e)
    settings = {}
    descs = []
    for rdf in ([root] if root.tag == _RDF + 'RDF' else []) + list(root.iter(_RDF + 'RDF')):
        for d in rdf.findall(_RDF + 'Description'):
            if d not in descs:
                descs.append(d)
    if not descs:                                        # no rdf:RDF wrapper: accept any Description
        descs = list(root.iter(_RDF + 'Description'))[:1]
    for d in descs:
        settings.update(_xmp_desc(d))
    if not settings:
        raise PresetError('xmp: no Camera Raw (crs:) settings found')
    name = settings.pop('Name', None)
    if isinstance(name, dict):
        name = None
    return settings, (name.strip() if isinstance(name, str) and name.strip() else None)


def load_preset(path):
    """read a .lrtemplate or .xmp file -> (settings, name or None)"""
    with open(path, 'rb') as f:
        raw = f.read(8 * 1024 * 1024 + 1)
    if len(raw) > 8 * 1024 * 1024:
        raise PresetError('%s: preset file is larger than 8 MB' % path)
    text = raw.decode('utf-8-sig', errors='replace')
    low = path.lower()
    if low.endswith('.lrtemplate'):
        return parse_lrtemplate_text(text)
    if low.endswith('.xmp'):
        return parse_xmp_text(text)
    raise PresetError('%s: unknown preset format (expected .xmp or .lrtemplate)' % path)


# ------------------------------------------------------------------------------------------------------------------
# colour helpers (pure numpy)
# ------------------------------------------------------------------------------------------------------------------
LUMA = np.array([0.299, 0.587, 0.114])                  # BT.601, the camera's YCbCr matrix
LUMA709 = np.array([0.2126, 0.7152, 0.0722])            # for linear-light gains


def srgb_to_linear(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(l, 1 / 2.4) - 0.055)


def luma(rgb):
    return rgb @ LUMA


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def hsv_hue_sat(rgb):
    """HSV hue (degrees 0..360) and saturation (0..1) of rgb (...,3)"""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = np.max(rgb, -1); mn = np.min(rgb, -1); c = mx - mn
    safe = np.where(c > 1e-12, c, 1.0)
    h = np.where(mx == r, ((g - b) / safe) % 6, np.where(mx == g, (b - r) / safe + 2, (r - g) / safe + 4)) * 60.0
    h = np.where(c > 1e-12, h, 0.0)
    s = np.where(mx > 1e-12, c / np.where(mx > 1e-12, mx, 1.0), 0.0)
    return h % 360.0, s


def hue_rgb(h_deg):
    """fully saturated colour of HSV hue h (scalar degrees) -> (3,) rgb"""
    h = (h_deg % 360.0) / 60.0
    x = 1 - abs(h % 2 - 1)
    i = int(h) % 6
    return np.array([(1, x, 0), (x, 1, 0), (0, 1, x), (0, x, 1), (x, 0, 1), (1, 0, x)][i], np.float64)


def chroma_dir(h_deg):
    """unit-luma-free tint direction for hue h: the saturated colour minus its own luma, normalised"""
    c = hue_rgb(h_deg)
    d = c - c @ LUMA
    return d / max(np.abs(d).max(), 1e-9)


def rotate_hue(rgb, deg):
    """rotate colours about the grey axis by deg (array or scalar); positive = towards higher HSV hue"""
    th = np.radians(deg)[..., None] if np.ndim(deg) else np.radians(deg)
    u = np.ones(3) / np.sqrt(3.0)
    cos, sin = np.cos(th), np.sin(th)
    cross = np.cross(np.broadcast_to(u, rgb.shape), rgb)
    return rgb * cos + cross * sin + u * (rgb @ u)[..., None] * (1 - cos)


def monotone_hermite(xs, ys):
    """monotone cubic Hermite interpolant through (xs, ys) (Fritsch-Carlson limiter).
    Returns f(v) clamped to the end values outside the range. Pure numpy; duplicate x are merged."""
    x = np.asarray(xs, np.float64); y = np.asarray(ys, np.float64)
    o = np.argsort(x, kind='stable'); x = x[o]; y = y[o]
    keep = np.concatenate([[True], np.diff(x) > 1e-9])
    x = x[keep]; y = y[keep]
    k = len(x)
    if k < 2:
        c = float(y[0]) if k else None
        return (lambda v: np.asarray(v, np.float64)) if c is None else (lambda v: np.full_like(np.asarray(v, np.float64), c))
    d = np.diff(y) / np.diff(x)
    m = np.empty(k); m[0] = d[0]; m[-1] = d[-1]
    if k > 2:
        m[1:-1] = (d[:-1] + d[1:]) / 2
        m[1:-1] = np.where(d[:-1] * d[1:] <= 0, 0.0, m[1:-1])
    for i in range(k - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0; continue
        a, bb = m[i] / d[i], m[i + 1] / d[i]; t = a * a + bb * bb
        if t > 9:
            s = 3 / np.sqrt(t); m[i] = s * a * d[i]; m[i + 1] = s * bb * d[i]

    def f(v):
        v = np.asarray(v, np.float64)
        i = np.clip(np.searchsorted(x, v, side='right') - 1, 0, k - 2)
        h = x[i + 1] - x[i]; t = (v - x[i]) / h
        h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t; h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
        out = h00 * y[i] + h10 * h * m[i] + h01 * y[i + 1] + h11 * h * m[i + 1]
        return np.where(v < x[0], y[0], np.where(v > x[-1], y[-1], out))
    return f


# ------------------------------------------------------------------------------------------------------------------
# the model
# ------------------------------------------------------------------------------------------------------------------
BANDS = ['Red', 'Orange', 'Yellow', 'Green', 'Aqua', 'Blue', 'Purple', 'Magenta']
BAND_HUE = np.array([0.0, 30.0, 60.0, 120.0, 180.0, 240.0, 270.0, 300.0])    # HSV hue centres (approximate)

# keys the model reads (anything else is checked against the lists below)
_TONE_KEYS = ['Exposure2012', 'Contrast2012', 'Highlights2012', 'Shadows2012', 'Whites2012', 'Blacks2012',
              'ParametricShadows', 'ParametricDarks', 'ParametricLights', 'ParametricHighlights',
              'ParametricShadowSplit', 'ParametricMidtoneSplit', 'ParametricHighlightSplit',
              'ToneCurvePV2012', 'ToneCurvePV2012Red', 'ToneCurvePV2012Green', 'ToneCurvePV2012Blue']
_GRADE_KEYS = ['SplitToningShadowHue', 'SplitToningShadowSaturation', 'SplitToningHighlightHue',
               'SplitToningHighlightSaturation', 'SplitToningBalance', 'ColorGradeBlending', 'ColorGradeBalance'] + \
    ['ColorGrade%s%s' % (z, p) for z in ('Shadow', 'Midtone', 'Highlight', 'Global') for p in ('Hue', 'Sat', 'Lum')]
SUPPORTED = set(_TONE_KEYS + _GRADE_KEYS + ['IncrementalTemperature', 'IncrementalTint', 'Saturation', 'Vibrance',
                'ConvertToGrayscale'] + ['%sAdjustment%s' % (p, b) for p in ('Hue', 'Saturation', 'Luminance') for b in BANDS]
                + ['GrayMixer%s' % b for b in BANDS])

# metadata / bookkeeping keys: never a look change, never warned about
_META = set('''ProcessVersion Version PresetType UUID SupportsAmount SupportsAmount2 SupportsColor SupportsMonochrome
SupportsHighDynamicRange SupportsNormalDynamicRange SupportsSceneReferred SupportsOutputReferred CameraModelRestriction
Copyright ContactInfo Group Name ShortName SortName Description HasSettings ToneCurveName ToneCurveName2012
AlreadyApplied Cluster WhiteBalance RawFileName HasCrop OverrideLookVignette AutoTone AutoWhiteVersion
CompatibleVersion RequiresRGBTables Amount PresetType ToneMapStrength ConvertToGrayscaleSet LookTable
MaskGroupBasedCorrections GrainSeed CameraProfileDigest'''.split())

# spatial / optical tools: no LUT can do them -> warned when they hold a non-default value
_SPATIAL_PREFIX = ('Clarity', 'Texture', 'Dehaze', 'Grain', 'PostCropVignette', 'VignetteAmount', 'VignetteMidpoint',
                   'Sharpness', 'Sharpen', 'LuminanceSmoothing', 'LuminanceNoise', 'ColorNoiseReduction',
                   'Lens', 'AutoLateralCA', 'Defringe', 'Perspective', 'Upright', 'Crop', 'ChromaticAberration',
                   'CircularGradient', 'GradientBased', 'PaintBased', 'Retouch', 'RedEye', 'Enhance', 'Vignette')

# PV2012 defaults that a preset may store explicitly (only differences matter)
_DEFAULTS = {'ParametricShadowSplit': 25.0, 'ParametricMidtoneSplit': 50.0, 'ParametricHighlightSplit': 75.0,
             'ColorGradeBlending': 50.0, 'SharpenRadius': 1.0, 'SharpenDetail': 25.0, 'SharpenEdgeMasking': 0.0,
             'LuminanceNoiseReductionDetail': 50.0, 'LuminanceNoiseReductionContrast': 0.0,
             'ColorNoiseReductionDetail': 50.0, 'ColorNoiseReductionSmoothness': 50.0, 'GrainSize': 25.0,
             'GrainFrequency': 50.0, 'PostCropVignetteMidpoint': 50.0, 'PostCropVignetteFeather': 50.0,
             'PostCropVignetteRoundness': 0.0, 'PostCropVignetteStyle': 1.0, 'PostCropVignetteHighlightContrast': 0.0,
             'VignetteMidpoint': 50.0, 'CropRight': 1.0, 'CropBottom': 1.0, 'CropLeft': 0.0, 'CropTop': 0.0,
             'PerspectiveScale': 100.0, 'PerspectiveUpright': 0.0, 'LensManualDistortionAmount': 0.0,
             'DefringePurpleHueLo': 30.0, 'DefringePurpleHueHi': 70.0, 'DefringeGreenHueLo': 40.0,
             'DefringeGreenHueHi': 60.0, 'LensProfileDistortionScale': 100.0, 'LensProfileVignettingScale': 100.0,
             'LensProfileChromaticAberrationScale': 100.0, 'UprightCenterNormX': 0.5, 'UprightCenterNormY': 0.5,
             'UprightFocalLength35mm': 35.0, 'UprightPreview': 0.0, 'UprightTransformCount': 6.0,
             'UprightCenterMode': 0.0, 'UprightFocalMode': 0.0, 'UprightVersion': 151388160.0,
             'PerspectiveAspect': 0.0, 'PerspectiveX': 0.0, 'PerspectiveY': 0.0, 'Sharpness': 0.0}

_IDENTITY_CURVE = [[0.0, 0.0], [255.0, 255.0]]


def _is_default(key, v):
    if v is None:
        return True
    if isinstance(v, bool):
        return not v
    if isinstance(v, (int, float)):
        return float(v) == _DEFAULTS.get(key, 0.0)
    if isinstance(v, str):
        sv = _scalar(v)
        if isinstance(sv, (int, float, bool)):
            return _is_default(key, sv)
        return True                                      # free text (setup names etc.) is not a look change
    if isinstance(v, (list, tuple)):
        p = _curve_points(v) if v else None
        if p is not None and p.tolist() == _IDENTITY_CURVE:
            return True
        return len(v) == 0
    if isinstance(v, dict):
        return len(v) == 0
    return False


def _fmt(v):
    if isinstance(v, float):
        return '%+g' % v
    if isinstance(v, (list, tuple, dict)):
        return '<%d values>' % len(v)
    return str(v)


def warning_codes(settings):
    """the settings the model does not apply, as (code, key) pairs - the web converter translates these.
    codes: abs-wb (absolute Temperature / Tint), table (embedded look / profile table), profile (CameraProfile),
    spatial (a tool no colour LUT can do), unknown (a setting the model does not know), bw-hsl (HSL ignored in B&W)."""
    out = []; unknown = []
    for k in sorted(settings):
        v = settings[k]
        if k in SUPPORTED or k in _META:
            continue
        if k in ('Temperature', 'Tint'):
            if not _is_default('', v):
                out.append(('abs-wb', k))
            continue
        if k in ('Look', 'RGBTable', 'RGBTables', 'Table'):
            out.append(('table', k)); continue
        if k == 'CameraProfile':
            if isinstance(v, str) and v.strip() and v.strip() not in ('Embedded', 'Adobe Standard'):
                out.append(('profile', k))
            continue
        if k.startswith(_SPATIAL_PREFIX):
            if not _is_default(k, v):
                out.append(('spatial', k))
            continue
        if not _is_default(k, v):
            unknown.append(('unknown', k))
    out += unknown
    if _truthy(settings.get('ConvertToGrayscale')) and any(
            _num(settings, '%sAdjustment%s' % (p, b)) for p in ('Hue', 'Saturation', 'Luminance') for b in BANDS):
        out.append(('bw-hsl', ''))
    return out


def collect_warnings(settings):
    """every setting the model does not apply, as human-readable lines (never silently dropped)"""
    w = []; unknown = []
    for k in sorted(settings):
        v = settings[k]
        if k in SUPPORTED or k in _META:
            continue
        if k in ('Temperature', 'Tint'):
            if not _is_default('', v):
                w.append('%s=%s: absolute white balance needs the raw file; ignored (use IncrementalTemperature/'
                         'IncrementalTint for a relative shift)' % (k, _fmt(v)))
            continue
        if k in ('Look', 'RGBTable', 'RGBTables', 'Table'):
            nm = v.get('Name') if isinstance(v, dict) else None
            w.append('%s%s: embedded profile/look table is not applied (Adobe table data is not decoded)'
                     % (k, " '%s'" % nm if isinstance(nm, str) else ''))
            continue
        if k == 'CameraProfile':
            if isinstance(v, str) and v.strip() and v.strip() not in ('Embedded', 'Adobe Standard'):
                w.append("CameraProfile='%s': camera profiles are not applied (the GX9 picture style is the base)" % v)
            continue
        if k.startswith(_SPATIAL_PREFIX):
            if not _is_default(k, v):
                w.append('%s=%s: spatial/optical tool, cannot be a colour LUT; not applied' % (k, _fmt(v)))
            continue
        if not _is_default(k, v):
            unknown.append('%s=%s' % (k, _fmt(v)))
    if unknown:
        w.append('unrecognised settings ignored: ' + ', '.join(unknown))
    if _truthy(settings.get('ConvertToGrayscale')) and any(
            _num(settings, '%sAdjustment%s' % (p, b)) for p in ('Hue', 'Saturation', 'Luminance') for b in BANDS):
        w.append('HSL colour adjustments are ignored in B&W mode (as in Lightroom); GrayMixer is used instead')
    return w


def _band_weights(h):
    """smooth partition of unity over the 8 hue bands: (..., 8) weights, cosine cross-fade between neighbours"""
    h = np.asarray(h, np.float64) % 360.0
    cen = np.concatenate([BAND_HUE, [360.0]])
    i = np.clip(np.searchsorted(cen, h, side='right') - 1, 0, 7)
    t = (h - cen[i]) / (cen[i + 1] - cen[i])
    a = 0.5 + 0.5 * np.cos(np.pi * t)
    w = np.zeros(h.shape + (8,))
    np.put_along_axis(w, i[..., None], a[..., None], -1)
    j = (i + 1) % 8
    wj = np.take_along_axis(w, j[..., None], -1) + (1 - a)[..., None]
    np.put_along_axis(w, j[..., None], wj, -1)
    return w


def _bump(x, c, hw):
    """raised-cosine window centred at c, half-width hw (zero outside)"""
    t = np.clip((x - c) / hw, -1, 1)
    return 0.5 + 0.5 * np.cos(np.pi * t)


def tone_curves(settings, n=1024):
    """the tone stage as 1D lookup tables on an n-point grid of sRGB-encoded 0..1: (grid, master, [r, g, b])"""
    x = np.linspace(0, 1, n)
    y = x.copy()
    env = smoothstep(0.0, 0.04, x) * smoothstep(0.0, 0.04, 1 - x)    # keep pure black / white anchored
    # contrast: S-curve around mid grey
    c = _num(settings, 'Contrast2012') / 100.0
    y = y - c * 0.06 * np.sin(2 * np.pi * y)
    # basic tone zones (global approximations of Lightroom's local-adaptive sliders)
    zones = (('Blacks2012', 0.08, 0.10, 0.08), ('Shadows2012', 0.27, 0.25, 0.12),
             ('Highlights2012', 0.73, 0.25, 0.12), ('Whites2012', 0.92, 0.10, 0.08))
    d = np.zeros_like(y)
    for key, cen, hw, amp in zones:
        a = _num(settings, key) / 100.0
        if a:
            d += a * amp * _bump(y, cen, hw)
    y = y + d * env
    # parametric curve: four regions split at ShadowSplit / MidtoneSplit / HighlightSplit
    s1 = _num(settings, 'ParametricShadowSplit', 25.0) / 100.0
    s2 = _num(settings, 'ParametricMidtoneSplit', 50.0) / 100.0
    s3 = _num(settings, 'ParametricHighlightSplit', 75.0) / 100.0
    s1, s2, s3 = np.clip(sorted([s1, s2, s3]), 0.02, 0.98)
    edges = [0.0, s1, s2, s3, 1.0]
    d = np.zeros_like(y)
    for r, key in enumerate(('ParametricShadows', 'ParametricDarks', 'ParametricLights', 'ParametricHighlights')):
        a = _num(settings, key) / 100.0
        if a:
            lo, hi = edges[r], edges[r + 1]
            d += a * 0.12 * _bump(y, (lo + hi) / 2, max(hi - lo, 0.05))
    y = y + d * env
    y = np.maximum.accumulate(np.clip(y, 0, 1))          # monotone by construction
    # point curve (applies to all channels), then per-channel curves
    p = _curve_points(settings.get('ToneCurvePV2012'))
    if p is not None:
        y = np.clip(monotone_hermite(p[:, 0] / 255.0, p[:, 1] / 255.0)(y), 0, 1)
    chans = []
    for ch in ('Red', 'Green', 'Blue'):
        pc = _curve_points(settings.get('ToneCurvePV2012' + ch))
        chans.append(np.clip(monotone_hermite(pc[:, 0] / 255.0, pc[:, 1] / 255.0)(y), 0, 1) if pc is not None else y)
    return x, y, chans


def build_model(settings):
    """settings dict -> (fn, warnings). fn(rgb01 (...,3)) -> rgb01 (...,3); pure, vectorised, deterministic."""
    S = dict(settings)
    warnings = collect_warnings(S)
    temp = _num(S, 'IncrementalTemperature') / 100.0
    tint = _num(S, 'IncrementalTint') / 100.0
    ev = _num(S, 'Exposure2012')
    gains = np.array([2.0 ** (0.5 * temp), 2.0 ** (-0.4 * tint), 2.0 ** (-0.5 * temp)])
    gains = gains / (gains @ LUMA709) * (2.0 ** ev)        # WB keeps brightness; exposure scales it
    lin_stage = bool(temp or tint or ev)
    grid, master, chans = tone_curves(S)
    hsl = np.array([[_num(S, '%sAdjustment%s' % (p, b)) / 100.0 for b in BANDS]
                    for p in ('Hue', 'Saturation', 'Luminance')])           # (3, 8)
    gray = _truthy(S.get('ConvertToGrayscale'))
    mixer = np.array([_num(S, 'GrayMixer%s' % b) / 100.0 for b in BANDS])
    sat = _num(S, 'Saturation') / 100.0
    vib = _num(S, 'Vibrance') / 100.0

    # colour grading: ColorGrade* wins over the legacy SplitToning* names for the same control (never both)
    def pick(*keys, default=0.0):
        for k in keys:
            if k in S:
                return _num(S, k, default)
        return default
    zones = {}
    for z, legacy in (('Shadow', 'SplitToningShadow'), ('Highlight', 'SplitToningHighlight'),
                      ('Midtone', None), ('Global', None)):
        hue = pick('ColorGrade%sHue' % z, *(['%sHue' % legacy] if legacy else []))
        sa = pick('ColorGrade%sSat' % z, *(['%sSaturation' % legacy] if legacy else [])) / 100.0
        lu = pick('ColorGrade%sLum' % z) / 100.0
        zones[z] = (hue, sa, lu)
    balance = pick('ColorGradeBalance', 'SplitToningBalance') / 100.0
    blending = pick('ColorGradeBlending', default=50.0) / 100.0
    grading = any(sa or lu for _, sa, lu in zones.values())

    def fn(rgb01):
        rgb = np.clip(np.asarray(rgb01, np.float64), 0, 1)
        # 1-2. white balance + exposure, in linear light, soft shoulder above 0.8 linear
        if lin_stage:
            lin = srgb_to_linear(rgb) * gains
            k = 0.8
            lin = np.where(lin > k, k + (1 - k) * (1 - np.exp(-(lin - k) / (1 - k))), lin)
            rgb = linear_to_srgb(lin)
        # 3. tone: one monotone 1D curve per channel
        rgb = np.stack([np.interp(rgb[..., i], grid, chans[i]) for i in range(3)], -1)
        # 4. HSL (colour mode only)
        if not gray and np.any(hsl):
            h, s = hsv_hue_sat(rgb)
            w = _band_weights(h)                                         # (..., 8)
            dh = (w @ hsl[0]) * 30.0                                     # degrees
            ks = np.clip(1.0 + w @ hsl[1], 0.0, 2.0)
            kl = 1.0 + (w @ hsl[2]) * 0.5 * s
            if np.any(hsl[0]):
                rgb = rotate_hue(rgb, dh)
            y = luma(rgb)[..., None]
            rgb = y + (rgb - y) * ks[..., None]
            rgb = rgb * kl[..., None]
            rgb = np.clip(rgb, 0, 1)
        # 5. grayscale
        if gray:
            h, s = hsv_hue_sat(rgb)
            y = luma(rgb)
            if np.any(mixer):
                y = y * (1.0 + (_band_weights(h) @ mixer) * 0.6 * s)
            rgb = np.repeat(np.clip(y, 0, 1)[..., None], 3, -1)
        # 6. colour grading / split toning
        if grading:
            L = luma(rgb)
            p = np.clip(0.5 - 0.25 * balance, 0.1, 0.9)                  # balance + => highlights reach lower
            t = np.clip(L, 1e-6, 1) ** (np.log(0.5) / np.log(p))         # t(p) = 0.5
            g = 1.0 + (0.5 - blending) * 1.6                             # blending 0 => hard zones, 100 => soft
            t = np.clip(0.5 + (t - 0.5) * g, 0, 1)
            wz = {'Shadow': (1 - t) ** 2, 'Midtone': 2 * t * (1 - t), 'Highlight': t ** 2, 'Global': np.ones_like(t)}
            env = np.clip(L * (1 - L) * 6.0, 0, 1)                       # pure black / white stay put
            add = np.zeros_like(rgb)
            for z, (hue, sa, lu) in zones.items():
                if sa:
                    add += (wz[z] * sa * 0.30 * env)[..., None] * chroma_dir(hue)
                if lu:
                    add += (wz[z] * lu * 0.15 * env)[..., None]
            rgb = np.clip(rgb + add, 0, 1)
        # 7. saturation / vibrance
        if sat or vib:
            y = luma(rgb)[..., None]
            k = 1.0 + sat
            if vib:
                h, s = hsv_hue_sat(rgb)
                skin = np.exp(-(((h - 25.0 + 180) % 360 - 180) / 20.0) ** 2)    # protect skin tones
                k = k * (1.0 + vib * (1 - s) ** 1.5 * (1 - 0.5 * skin))
                k = k[..., None]
            rgb = y + (rgb - y) * k
        return np.clip(rgb, 0, 1)

    return fn, warnings


# ------------------------------------------------------------------------------------------------------------------
# preset -> .cube (the web converter's path: the cube then goes through the normal .cube -> .CUB / .S5L conversion)
# ------------------------------------------------------------------------------------------------------------------
CUBE_N = 33


def preset_settings(raw, file_name):
    """preset file bytes + its name -> (settings, title or None); refuses like load_preset"""
    if len(raw) > 8 * 1024 * 1024:
        raise PresetError('preset file is larger than 8 MB')
    text = raw.decode('utf-8-sig', errors='replace')
    low = file_name.lower()
    if low.endswith('.lrtemplate'):
        return parse_lrtemplate_text(text)
    if low.endswith('.xmp'):
        return parse_xmp_text(text)
    raise PresetError('unknown preset format (expected .xmp or .lrtemplate)')


def preset_cube(raw, file_name, n=CUBE_N):
    """an APPROXIMATE .cube of a Lightroom / Camera Raw preset: the model sampled on an n^3 grid.
    Returns (cube bytes, title, warning codes). TITLE = the preset's name, else the file name without extension."""
    settings, title = preset_settings(raw, file_name)
    fn, _ = build_model(settings)
    if not title:
        title = re.sub(r'\.(xmp|lrtemplate)$', '', file_name.replace('\\', '/').split('/')[-1], flags=re.I)
    title = title.replace('"', "'").replace('\r', ' ').replace('\n', ' ').strip() or 'Preset'
    k = np.arange(n) / (n - 1.0)
    b, g, r = np.meshgrid(k, k, k, indexing='ij')                    # r fastest, then g, then b (the .cube order)
    rgb = np.stack([r.ravel(), g.ravel(), b.ravel()], -1)
    out = np.clip(fn(rgb), 0, 1)
    lines = ['TITLE "%s"' % title, '# approximate: a Lightroom preset modelled by NOVAX9 (Adobe slider maths unpublished)',
             'LUT_3D_SIZE %d' % n]
    lines += ['%.6f %.6f %.6f' % tuple(v) for v in out]
    return ('\n'.join(lines) + '\n').encode('utf-8'), title, warning_codes(settings)
