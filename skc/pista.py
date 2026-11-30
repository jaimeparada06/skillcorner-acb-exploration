"""Estilo común y dibujo de la pista FIBA en las coordenadas de SkillCorner.

Coordenadas SkillCorner: pies, origen en el centro de la pista, x a lo largo
(±45,93 ft), y a lo ancho (±24,6 ft). Normalizado para el equipo que ataca, el
aro de ataque está en x negativa (≈ −41,1 ft).
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Arc, Circle, Rectangle
from matplotlib.transforms import Affine2D

# ---------- medidas FIBA en pies ----------
LARGO, ANCHO = 45.93, 24.6          # medio largo y medio ancho
ARO_X = 41.1                        # |x| del aro
R_TRIPLE, Y_ESQUINA = 22.15, 21.65  # 6,75 m y esquina a 0,9 m de la banda
ZONA_ANCHO, ZONA_LARGO = 16.08, 19.03
R_CIRCULO = 5.9

# ---------- paleta (validada para daltonismo; ver README) ----------
SURF, INK, INK2, MUTED = '#fcfcfb', '#0b0b0b', '#52514e', '#898781'
GRID, BASE, PANEL = '#e1e0d9', '#c3c2b7', '#f3f2ee'
BLUE, ORANGE, AQUA, GRAY = '#2a78d6', '#eb6834', '#1baf7a', '#b4b2a9'
SECUENCIAL = LinearSegmentedColormap.from_list('azul', ['#eaf2fc', '#9cc3f0', '#2a78d6', '#0f3a73'])


def estilo():
    """Estilo sobrio para las figuras de la libreta."""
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


def _extremo(ax, s, color, lw, tr):
    """Líneas de un extremo de la pista; s = -1 (aro en x negativa) o +1."""
    L = LARGO
    ax.add_patch(Circle((s * ARO_X, 0), 0.75, fill=False, ec=INK2, lw=lw * 1.1, transform=tr))
    ax.plot([s * (L - 4)] * 2, [-3, 3], color=INK2, lw=lw * 1.4, transform=tr)
    x0 = s * L if s < 0 else L - ZONA_LARGO
    ax.add_patch(Rectangle((x0, -ZONA_ANCHO / 2), ZONA_LARGO, ZONA_ANCHO, fill=False, ec=color, lw=lw, transform=tr))
    xt = s * (L - ZONA_LARGO)
    ax.add_patch(Arc((xt, 0), 2 * R_CIRCULO, 2 * R_CIRCULO, theta1=-90 if s < 0 else 90,
                     theta2=90 if s < 0 else 270, ec=color, lw=lw, transform=tr))
    ang = np.degrees(np.arcsin(Y_ESQUINA / R_TRIPLE))
    xc = s * (ARO_X - R_TRIPLE * np.cos(np.radians(ang)))
    for yy in (-Y_ESQUINA, Y_ESQUINA):
        ax.plot([s * L, xc], [yy, yy], color=color, lw=lw, transform=tr)
    t1, t2 = (-ang, ang) if s < 0 else (180 - ang, 180 + ang)
    ax.add_patch(Arc((s * ARO_X, 0), 2 * R_TRIPLE, 2 * R_TRIPLE, theta1=t1, theta2=t2, ec=color, lw=lw, transform=tr))


def dibujar_pista(ax, media=False, color=GRID, lw=1.3):
    """Pista completa en horizontal (coordenadas SkillCorner tal cual).

    media=True dibuja media pista en vertical con el aro de ataque arriba; los
    puntos se pasan con `a_media_pista(x, y)`.
    """
    tr = (Affine2D(np.array([[0, -1, 0], [-1, 0, 0], [0, 0, 1]])) + ax.transData) if media else ax.transData
    ax.add_patch(Rectangle((-LARGO, -ANCHO), 2 * LARGO, 2 * ANCHO, fill=False, ec=color, lw=lw, transform=tr))
    ax.plot([0, 0], [-ANCHO, ANCHO], color=color, lw=lw, transform=tr)
    ax.add_patch(Circle((0, 0), R_CIRCULO, fill=False, ec=color, lw=lw, transform=tr))
    for s in ((-1,) if media else (-1, 1)):
        _extremo(ax, s, color, lw, tr)
    ax.set_aspect('equal'); ax.axis('off')
    if media:
        ax.set_xlim(-ANCHO - 0.6, ANCHO + 0.6); ax.set_ylim(-0.6, LARGO + 0.6)
    else:
        ax.set_xlim(-LARGO - 1, LARGO + 1); ax.set_ylim(-ANCHO - 1, ANCHO + 1)
    return ax


def a_media_pista(x, y, espejo=False):
    """Coordenadas SkillCorner -> media pista vertical con el aro arriba."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if espejo:
        x, y = -x, -y
    return -y, -x


def n_es(v, dec=0):
    """Número con formato español: 1.234,5"""
    s = f'{v:,.{dec}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')
