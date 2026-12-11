"""Shared style and FIBA court drawing in SkillCorner coordinates.

SkillCorner coordinates: feet, origin at center court, x along the length
(±45.93 ft), y across the width (±24.6 ft). Normalized to the attacking team,
the offensive hoop is at negative x (≈ −41.1 ft).
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Arc, Circle, Rectangle
from matplotlib.transforms import Affine2D

# ---------- FIBA dimensions in feet ----------
HALF_LENGTH, HALF_WIDTH = 45.93, 24.6
HOOP_X = 41.1                           # |x| of the hoop
R_THREE, Y_CORNER = 22.15, 21.65        # 6.75 m arc; corner line 0.9 m from the sideline
LANE_WIDTH, LANE_LENGTH = 16.08, 19.03
R_CIRCLE = 5.9

# ---------- palette (color-blind safe, checked with a CVD validator) ----------
SURF, INK, INK2, MUTED = '#fcfcfb', '#0b0b0b', '#52514e', '#898781'
GRID, BASE, PANEL = '#e1e0d9', '#c3c2b7', '#f3f2ee'
BLUE, ORANGE, AQUA, GRAY = '#2a78d6', '#eb6834', '#1baf7a', '#b4b2a9'
SEQUENTIAL = LinearSegmentedColormap.from_list('blue', ['#eaf2fc', '#9cc3f0', '#2a78d6', '#0f3a73'])


def style():
    """Clean matplotlib style for the notebook figures."""
    plt.rcParams.update({
        'figure.facecolor': SURF, 'axes.facecolor': SURF, 'savefig.facecolor': SURF,
        'font.size': 11, 'text.color': INK, 'axes.labelcolor': INK2,
        'axes.edgecolor': BASE, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8,
        'axes.spines.top': False, 'axes.spines.right': False,
        'xtick.color': INK2, 'ytick.color': INK2, 'axes.titleweight': 'bold', 'axes.titlesize': 13,
        'axes.titlelocation': 'left', 'legend.frameon': False, 'figure.dpi': 110,
    })
    try:
        from matplotlib import font_manager
        if any(f.name == 'Inter' for f in font_manager.fontManager.ttflist):
            plt.rcParams['font.family'] = 'Inter'
    except Exception:
        pass


def _court_end(ax, s, color, lw, tr, hoop=INK2):
    """Lines of one end of the court; s = -1 (hoop at negative x) or +1."""
    L = HALF_LENGTH
    ax.add_patch(Circle((s * HOOP_X, 0), 0.75, fill=False, ec=hoop, lw=lw * 1.1, transform=tr))
    ax.plot([s * (L - 4)] * 2, [-3, 3], color=hoop, lw=lw * 1.4, transform=tr)
    x0 = s * L if s < 0 else L - LANE_LENGTH
    ax.add_patch(Rectangle((x0, -LANE_WIDTH / 2), LANE_LENGTH, LANE_WIDTH, fill=False, ec=color, lw=lw, transform=tr))
    xt = s * (L - LANE_LENGTH)
    ax.add_patch(Arc((xt, 0), 2 * R_CIRCLE, 2 * R_CIRCLE, theta1=-90 if s < 0 else 90,
                     theta2=90 if s < 0 else 270, ec=color, lw=lw, transform=tr))
    ang = np.degrees(np.arcsin(Y_CORNER / R_THREE))
    xc = s * (HOOP_X - R_THREE * np.cos(np.radians(ang)))
    for yy in (-Y_CORNER, Y_CORNER):
        ax.plot([s * L, xc], [yy, yy], color=color, lw=lw, transform=tr)
    t1, t2 = (-ang, ang) if s < 0 else (180 - ang, 180 + ang)
    ax.add_patch(Arc((s * HOOP_X, 0), 2 * R_THREE, 2 * R_THREE, theta1=t1, theta2=t2, ec=color, lw=lw, transform=tr))


def draw_court(ax, half=False, color=GRID, lw=1.3, hoop=INK2):
    """Full court, horizontal, in raw SkillCorner coordinates.

    half=True draws a vertical half court with the offensive hoop at the top;
    pass points through `to_half_court(x, y)`.
    """
    tr = (Affine2D(np.array([[0, -1, 0], [-1, 0, 0], [0, 0, 1]])) + ax.transData) if half else ax.transData
    ax.add_patch(Rectangle((-HALF_LENGTH, -HALF_WIDTH), 2 * HALF_LENGTH, 2 * HALF_WIDTH, fill=False, ec=color, lw=lw, transform=tr))
    ax.plot([0, 0], [-HALF_WIDTH, HALF_WIDTH], color=color, lw=lw, transform=tr)
    ax.add_patch(Circle((0, 0), R_CIRCLE, fill=False, ec=color, lw=lw, transform=tr))
    for s in ((-1,) if half else (-1, 1)):
        _court_end(ax, s, color, lw, tr, hoop)
    ax.set_aspect('equal'); ax.axis('off')
    if half:
        ax.set_xlim(-HALF_WIDTH - 0.6, HALF_WIDTH + 0.6); ax.set_ylim(-0.6, HALF_LENGTH + 0.6)
    else:
        ax.set_xlim(-HALF_LENGTH - 1, HALF_LENGTH + 1); ax.set_ylim(-HALF_WIDTH - 1, HALF_WIDTH + 1)
    return ax


def to_half_court(x, y, mirror=False):
    """SkillCorner coordinates -> vertical half court with the hoop at the top."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if mirror:
        x, y = -x, -y
    return -y, -x


def fmt(v, dec=0):
    """Number with thousands separator: 1,234.5"""
    return f'{v:,.{dec}f}'
