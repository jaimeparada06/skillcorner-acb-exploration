"""Slide style for the post carousels: dark and green theme, cut-corner cards, gradient text.

Everything is drawn on a single axes in pixels (1080 x 1350, y pointing down), so positions
read like a design file. The font is Bai Jamjuree (SIL Open Font License, see skc/fonts).
"""
from pathlib import Path as FilePath
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.font_manager import FontProperties
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from matplotlib.textpath import TextPath, text_to_path
from matplotlib.transforms import Affine2D

W, H, DPI = 1080, 1350, 200

# ---------- palette ----------
NEON, LIME, GREEN = '#2EF56C', '#C3FF5E', '#16A34A'     # GREEN is the accent on white backgrounds
BLACK, PANEL_DARK = '#0B0B0B', '#161616'
WHITE, CARD, CARD2, LINE, TRACK = '#FFFFFF', '#F3F3F3', '#FAFAFA', '#E2E2E2', '#E9E9E9'
INK, INK2, MUTED, BAR_GRAY = '#1D1D1D', '#595959', '#757575', '#C4C4C4'
VIOLET = '#8B7CFF'
GRAD = LinearSegmentedColormap.from_list('grad', [NEON, LIME])
GRAD_DARK = LinearSegmentedColormap.from_list('grad_dark', [INK, '#555555'])

FONTS = FilePath(__file__).resolve().parent / 'fonts'


def font(weight='Regular', size=24):
    return FontProperties(fname=str(FONTS / f'BaiJamjuree-{weight}.ttf'), size=size)


# ---------- canvas ----------
def canvas(bg=WHITE):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=DPI, facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.set_autoscale_on(False)
    return fig, ax


def sub_axes(fig, x, y, w, h):
    ax = fig.add_axes([x / W, 1 - (y + h) / H, w / W, h / H]); ax.patch.set_alpha(0); ax.axis('off')
    return ax


def image(ax, rgb, x=0, y=0, w=W, h=H, clip=None, zorder=1, alpha=None):
    im = ax.imshow(rgb, extent=[x, x + w, y + h, y], aspect='auto', interpolation='bilinear', zorder=zorder, alpha=alpha)
    ax.set_xlim(0, W); ax.set_ylim(H, 0)
    if clip is not None:
        im.set_clip_path(clip)
    return im


def ramp(cmap, horizontal=True, n=256):
    r = cmap(np.linspace(0, 1, n))[:, :3]
    return r[None, :, :] if horizontal else r[:, None, :]


def glow_background(ax, strength=1.0, seed=3):
    """Black to green to lime, lit from the top-right corner, with a little grain."""
    h, w = H, W
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot((w - xx) / w * 1.0, yy / h * 1.15)
    stops = [(0, '#C9F560'), (0.22, '#3CC258'), (0.45, '#1C8F42'), (0.75, '#17502B'), (1.05, '#142019'), (1.5, '#0E0E0E')]
    cm = LinearSegmentedColormap.from_list('glow', [(s / 1.5, c) for s, c in stops])
    rgb = cm(np.clip(d / 1.5, 0, 1))[..., :3]
    base = np.array(to_rgb('#0E0E0E'))
    rgb = base + (rgb - base) * strength
    rgb += np.random.default_rng(seed).normal(0, 0.011, (h, w, 1))
    image(ax, np.clip(rgb, 0, 1), zorder=0)


def dark_background(ax, seed=3):
    v = np.linspace(0x22, 0x08, H) / 255
    rgb = np.repeat(v[:, None], W, 1)[..., None].repeat(3, 2)
    rgb += np.random.default_rng(seed).normal(0, 0.006, (H, W, 1))
    image(ax, np.clip(rgb, 0, 1), zorder=0)


# ---------- shapes ----------
def cut_path(x, y, w, h, cut=26, r=6, tr=True, bl=True):
    """Rectangle with rounded corners and the top-right and bottom-left corners cut off."""
    M, L, Q = Path.MOVETO, Path.LINETO, Path.CURVE3
    v, c = [(x + r, y)], [M]
    if tr:
        v += [(x + w - cut, y), (x + w, y + cut)]; c += [L, L]
    else:
        v += [(x + w - r, y), (x + w, y), (x + w, y + r)]; c += [L, Q, Q]
    v += [(x + w, y + h - r), (x + w, y + h), (x + w - r, y + h)]; c += [L, Q, Q]
    if bl:
        v += [(x + cut, y + h), (x, y + h - cut)]; c += [L, L]
    else:
        v += [(x + r, y + h), (x, y + h), (x, y + h - r)]; c += [L, Q, Q]
    v += [(x, y + r), (x, y), (x + r, y)]; c += [L, Q, Q]
    return Path(v, c)


def shape(ax, path, fc='none', ec='none', lw=1, alpha=None, zorder=2):
    p = PathPatch(path, fc=fc, ec=ec, lw=lw, alpha=alpha, zorder=zorder); ax.add_patch(p)
    return p


def grad_shape(ax, path, cmap=GRAD, zorder=3, horizontal=True):
    p = shape(ax, path, zorder=zorder)
    b = path.get_extents()
    image(ax, ramp(cmap, horizontal), b.x0, b.y0, b.width, b.height, clip=p, zorder=zorder)


def card(ax, x, y, w, h, cut=34, fc=CARD, band=CARD2, ec='#EAEAEA', zorder=2):
    """Light card with a soft diagonal band."""
    p = shape(ax, cut_path(x, y, w, h, cut), fc=fc, ec=ec, lw=1.2, zorder=zorder)
    if band:
        d = shape(ax, Path([(x + w, y), (x + w, y + h), (x + w * .15, y + h), (x + w, y)]), fc=band, zorder=zorder)
        d.set_clip_path(p)
    return p


def dark_panel(ax, x, y, w, h, cut=34, zorder=2):
    return shape(ax, cut_path(x, y, w, h, cut), fc=PANEL_DARK, zorder=zorder)


def glass(ax, x, y, w, h, cut=34, zorder=2):
    shape(ax, cut_path(x, y, w, h, cut), fc='#FFFFFF', alpha=0.08, zorder=zorder)
    shape(ax, cut_path(x, y, w, h, cut), ec='#FFFFFF', lw=0.9, alpha=0.38, zorder=zorder)


def rule(ax, x0, x1, y, color=LINE, lw=1.2, zorder=3):
    ax.plot([x0, x1], [y, y], color=color, lw=lw, zorder=zorder, solid_capstyle='butt')


# ---------- text ----------
def text_width(s, size, weight='Regular', tracking=0):
    w = text_to_path.get_text_width_height_descent(s, font(weight, size), False)[0]
    return w + tracking * len(s)


def text(ax, x, y, s, size=24, weight='Regular', color=INK, ha='left', tracking=0, cmap=None,
         leading=1.4, max_width=None, zorder=6):
    """Text with its first baseline at y. `cmap` fills it with a gradient. Returns the width of the widest line."""
    if max_width:
        widest = max(text_width(l, size, weight, tracking) for l in s.split('\n'))
        size *= min(1, max_width / widest)
    out = 0
    for i, line in enumerate(s.split('\n')):
        wd = text_width(line, size, weight, tracking); out = max(out, wd)
        x0 = x - {'left': 0, 'center': wd / 2, 'right': wd}[ha]
        yb = y + i * size * leading
        runs = [(0, line)]
        if tracking:
            runs, adv = [], 0
            for ch in line:
                runs.append((adv, ch)); adv += text_width(ch, size, weight) + tracking
        paths = []
        for dx, r in runs:
            if r.strip():
                paths.append(Affine2D().scale(1, -1).translate(x0 + dx, yb)
                             .transform_path(TextPath((0, 0), r, prop=font(weight, size))))
        if not paths:
            continue
        path = Path.make_compound_path(*paths)
        if cmap is not None:
            grad_shape(ax, path, cmap, zorder)
        else:
            shape(ax, path, fc=color, zorder=zorder)
    return out


def rich(ax, x, y, parts, size=24, **kw):
    """Several runs on one line: [(string, weight, color), ...]."""
    for s, weight, color in parts:
        text(ax, x, y, s, size, weight, color, **kw)
        x += text_width(s, size, weight)


def dot(ax, x, y, color, r=9, hollow=False, zorder=6):
    from matplotlib.patches import Circle
    ax.add_patch(Circle((x, y), r, fc='none' if hollow else color, ec=color, lw=1.8 if hollow else 0, zorder=zorder))
