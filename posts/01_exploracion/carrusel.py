"""Genera el carrusel de LinkedIn del post 01 a partir de las cifras de la libreta 01.

Uso (desde la raíz del repositorio, después de ejecutar notebooks/01_extraccion_y_exploracion.ipynb):
    python posts/01_exploracion/carrusel.py

Salida en posts/01_exploracion/:
    imagenes/01..06_*.png   (2160x2700, formato 4:5 de LinkedIn a doble resolución)
    carrusel.pdf            (las seis como documento de LinkedIn)
"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch
from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ))
from skc.pista import (dibujar_pista, a_media_pista, n_es, LARGO,
                       SURF, INK, INK2, MUTED, GRID, BASE, PANEL, BLUE, ORANGE, AQUA, GRAY)

D = json.load(open(RAIZ / 'figuras' / '01' / 'cifras.json', encoding='utf-8'))
T, EV = D['tracking'], D['eventos']
IMG = AQUI / 'imagenes'; IMG.mkdir(exist_ok=True)

AUTOR = 'Jaime Parada'
REPO = 'github.com/USUARIO/REPO'   # <- cambiar por la URL del repositorio antes de generar la versión final
TOTAL = 6

plt.rcParams.update({'font.family': 'Inter', 'font.size': 14, 'text.color': INK})
W_IN, H_IN, DPI = 10.8, 13.5, 200


# ---------- piezas comunes ----------
def lienzo(n):
    fig = plt.figure(figsize=(W_IN, H_IN), dpi=DPI, facecolor=SURF)
    fig.text(0.065, 0.958, f'TRACKING ABIERTO DE LA LIGA ACB  ·  {n}/{TOTAL}', fontsize=12, color=MUTED, weight=600)
    return fig


def titulo(fig, t, sub, y=0.935, gap=None):
    fig.text(0.065, y, t, fontsize=33, weight=700, va='top', linespacing=1.12, color=INK)
    nl = t.count('\n') + 1
    fig.text(0.065, y - (gap or 0.05 * nl + 0.018), sub, fontsize=15.5, color=INK2, va='top', linespacing=1.5)


def pie(fig):
    fig.add_artist(plt.Line2D([0.065, 0.935], [0.058, 0.058], color=GRID, lw=1, transform=fig.transFigure))
    fig.text(0.065, 0.035, 'Datos: SkillCorner Open Data (licencia MIT)  ·  github.com/SkillCorner/opendata-basketball',
             fontsize=10.5, color=MUTED, va='center')
    fig.text(0.935, 0.035, AUTOR, fontsize=11, color=INK2, va='center', ha='right', weight=600)


def panel(fig, x, y, w, h, color=PANEL):
    fig.add_artist(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.014',
                                  fc=color, ec='none', transform=fig.transFigure, zorder=-5))


def punto(fig, x, y, col, r=0.0075, hueco=False):
    fig.add_artist(Circle((x, y), r, fc='none' if hueco else col, ec=col if hueco else 'none', lw=2,
                          transform=fig.transFigure))


def guardar(fig, nombre):
    p = IMG / nombre
    fig.savefig(p, facecolor=SURF, dpi=DPI); plt.close(fig)
    print('->', p.relative_to(RAIZ))
    return p


# ---------- 1. portada ----------
def fig_portada():
    fig = lienzo(1)
    titulo(fig, 'Por fin, tracking abierto\nde baloncesto fuera\nde la NBA',
           'SkillCorner ha liberado datos de posición de 10 partidos de la Liga ACB\n2025-26, sacados del vídeo de la '
           'televisión, con licencia MIT.\nEsto es lo que he encontrado en una primera exploración.', gap=0.185)
    tiles = [(str(T['partidos']), 'partidos con tracking\ncompleto a 25 fps'),
             (n_es(T['posiciones'] / 1e6, 1) + ' M', 'posiciones de jugador,\ncada una con su fiabilidad'),
             (n_es(EV['picks'] + EV['off_ball_screens'] + EV['drives'] + EV['handoffs'] + EV['isolations'] + EV['posts'] + EV['closeouts']),
              'acciones etiquetadas\ncon su frame exacto'),
             ('293', 'partidos de la temporada\nen los agregados')]
    for i, (v, t) in enumerate(tiles):
        x = 0.065 + (i % 2) * 0.44; y = 0.405 - (i // 2) * 0.2
        panel(fig, x, y, 0.42, 0.18)
        fig.text(x + 0.03, y + 0.115, v, fontsize=46, weight=700, va='center', color=BLUE if i == 0 else INK)
        fig.text(x + 0.03, y + 0.048, t, fontsize=14, color=INK2, va='center', linespacing=1.4)
    fig.text(0.065, 0.115, 'Gracias a SkillCorner por aportar datos así al estado del arte.',
             fontsize=16, weight=600, color=INK, va='center')
    pie(fig)
    return guardar(fig, '01_portada.png')


# ---------- 2. qué contiene ----------
def fig_contenido():
    fig = lienzo(2)
    titulo(fig, 'Qué hay en el repositorio',
           'Tres capas, cada una sacada de la anterior. Todo enlazado por el mismo\nnúmero de frame, así que cualquier evento se puede ver en el tracking.')
    cols_agg = sum(a['columnas'] for a in D['agregados'].values())

    def tarjeta(y, h, num, titulo_c, cifra, unidad, texto=None):
        top = y + h
        panel(fig, 0.065, y, 0.87, h)
        fig.add_artist(Circle((0.103, top - 0.036), 0.016, fc=BLUE, ec='none', transform=fig.transFigure))
        fig.text(0.103, top - 0.036, num, fontsize=14, color='white', weight=700, ha='center', va='center')
        fig.text(0.135, top - 0.036, titulo_c, fontsize=19, weight=700, va='center')
        fig.text(0.09, top - 0.105, cifra, fontsize=42, weight=700, va='center')
        fig.text(0.09, top - 0.148, unidad, fontsize=13, color=INK2, va='center')
        if texto:
            fig.text(0.44, top - 0.078, texto, fontsize=14, color=INK, va='top', linespacing=1.5)
        return top

    tarjeta(0.585, 0.205, '1', 'Tracking', n_es(T['posiciones'] / 1e6, 1) + ' M', 'posiciones de jugador',
            f'{T["partidos"]} partidos completos a 25 fps: x/y de\nlos 10 jugadores y x/y/z del balón, en pies.\n'
            f'El {n_es(T["pct_detectadas"])}% de las posiciones las ve la cámara;\nel resto se estiman y quedan marcadas.')
    top2 = tarjeta(0.28, 0.285, '2', 'Eventos con su frame exacto', '20', 'tablas por partido')
    fig.text(0.09, top2 - 0.19, 'Tiros, pases, botes, rebotes,\nfaltas… y jugadas con nombre,\ncon quién defendía a quién.',
             fontsize=12.5, color=INK2, va='top', linespacing=1.5)
    acciones = [('Pick and roll', 'picks'), ('Bloqueo indirecto', 'off_ball_screens'), ('Penetración', 'drives'),
                ('Closeout', 'closeouts'), ('Mano a mano', 'handoffs'), ('Aclarado', 'isolations'), ('Juego al poste', 'posts')]
    ax = fig.add_axes([0.62, 0.305, 0.25, 0.185]); ax.patch.set_alpha(0)
    vals = [EV[k] for _, k in acciones]; ys = np.arange(len(acciones))[::-1]
    ax.barh(ys, vals, height=0.56, color=BLUE)
    for yy, (lab, _), v in zip(ys, acciones, vals):
        ax.text(-max(vals) * 0.05, yy, lab, ha='right', va='center', fontsize=13, color=INK)
        ax.text(v + max(vals) * 0.03, yy, n_es(v), va='center', fontsize=13, color=INK, weight=600)
    ax.set_xlim(0, max(vals) * 1.25); ax.set_ylim(-0.6, len(acciones) - 0.4); ax.axis('off')
    ax.axvline(0, color=BASE, lw=1)
    fig.text(0.91, top2 - 0.036, 'jugadas etiquetadas en los 10 partidos', fontsize=12, color=INK2, va='center', ha='right')
    tarjeta(0.09, 0.17, '3', 'Agregados de temporada', '293', 'partidos de la ACB 2025-26',
            f'Tiros, penetraciones y pick and roll por jugador:\n3 CSV con {n_es(cols_agg)} columnas, desglosadas por\nzona, tipo de tiro y cobertura defensiva.')
    pie(fig)
    return guardar(fig, '02_que_contiene.png')


# ---------- 3. incertidumbre en un frame ----------
def fig_incertidumbre():
    fig = lienzo(3)
    titulo(fig, 'Cada posición dice\ncuánto fiarse de ella',
           'La cámara de televisión no ve siempre a los diez. Cuando un jugador sale de\nplano, su posición se '
           'estima y el dato lo marca, junto con su margen de error.\nPara entrenar modelos, es información muy valiosa.')
    E = D['ejemplo']
    ax = fig.add_axes([0.065, 0.255, 0.87, 0.47]); dibujar_pista(ax, media=True, lw=1.6)
    ax.set_ylim(4, LARGO + 0.6)
    js = sorted(E['jugadores'], key=lambda j: -j['err'])
    for j in js:
        x, y = j['xy']; col = BLUE if j['ataque'] else ORANGE; r = max(j['err'], 0)
        ax.add_patch(Circle((x, y), r, fc=col, alpha=0.10 if j['det'] else 0.16, ec='none', zorder=2))
        if not j['det']:
            ax.add_patch(Circle((x, y), r, fc='none', ec=col, lw=1.4, alpha=0.7, zorder=2))
        ax.scatter(x, y, s=330, color=col if j['det'] else SURF, ec=col if not j['det'] else SURF,
                   lw=2.6 if not j['det'] else 2, zorder=5)
        ax.text(x, y, j['dorsal'], ha='center', va='center', fontsize=10.5, weight=700,
                color='white' if j['det'] else col, zorder=6)
    bx, by = E['balon']
    ax.scatter(bx, by, s=90, color=INK, ec=SURF, lw=1.5, zorder=7)
    ax.annotate('balón', xy=(bx, by), xytext=(bx - 1.4, by + 0.6), fontsize=12, color=INK2, ha='right', va='bottom')
    peor = js[0]; px, py = peor['xy']; r = peor['err']
    tx = max(-24, px - 11) if px < 0 else min(24, px + 11)
    ax.annotate(f'Fuera de plano: posición estimada,\nmargen de ±{n_es(r, 1)} ft (≈ {n_es(r * 0.3048, 1)} m)',
                xy=(px, py + r), xytext=(tx, py + r + 1.6), fontsize=13, color=INK, ha='left' if px < 0 else 'right',
                va='bottom', linespacing=1.4, bbox=dict(boxstyle='square,pad=0.15', fc=SURF, ec='none'),
                arrowprops=dict(arrowstyle='-', color=INK2, lw=1, shrinkA=0, shrinkB=0))
    lx, ly = 0.065, 0.225
    for i, (c, t) in enumerate([(BLUE, f'Ataque · {E["ataque"]}'), (ORANGE, f'Defensa · {E["defensa"]}')]):
        punto(fig, lx + 0.008 + i * 0.36, ly, c)
        fig.text(lx + 0.024 + i * 0.36, ly, t, fontsize=13, va='center', color=INK)
    punto(fig, lx + 0.008, ly - 0.03, INK2, r=0.0072, hueco=True)
    fig.text(lx + 0.024, ly - 0.03, 'Hueco = posición estimada  ·  halo = margen de error (90%), a escala',
             fontsize=13, va='center', color=INK2)
    fig.add_artist(plt.Line2D([0.065, 0.935], [0.168, 0.168], color=GRID, lw=1, transform=fig.transFigure))
    fig.text(0.065, 0.152, f'En los {T["partidos"]} partidos', fontsize=12, color=MUTED, va='center', weight=600)
    tiles = [(n_es(T['pct_detectadas'], 1) + '%', 'de las posiciones las\nve la cámara'),
             (n_es(T['err_detectada'], 1) + ' ft', 'error medio cuando\nse ve (≈ ' + n_es(T['err_detectada'] * 30.48) + ' cm)'),
             (n_es(T['err_estimada'], 1) + ' ft', 'error medio cuando\nse estima (≈ ' + n_es(T['err_estimada'] * 0.3048, 1) + ' m)')]
    for i, (v, t) in enumerate(tiles):
        x = 0.065 + i * 0.3
        fig.text(x, 0.118, v, fontsize=28, weight=700, va='center')
        fig.text(x, 0.08, t, fontsize=12, color=INK2, va='center', linespacing=1.35)
    fig.text(0.935, 0.152, f'Real Madrid vs Lenovo Tenerife · frame {E["frame"]}', fontsize=11, color=MUTED, va='center', ha='right')
    pie(fig)
    return guardar(fig, '03_fiabilidad_posicion.png')


# ---------- 4. la cámara sigue al balón ----------
def fig_camara():
    fig = lienzo(4)
    titulo(fig, 'La cámara sigue al balón',
           'Cuanto más lejos del balón está un jugador, más probable es que se quede\nfuera de plano y su posición '
           'sea estimada. Es lo esperable en una retransmisión,\ny conviene tenerlo en cuenta al entrenar modelos.')
    tramos = D['deteccion_por_distancia']
    ax = fig.add_axes([0.11, 0.25, 0.825, 0.45])
    xs = np.arange(len(tramos)); vals = [t['pct'] for t in tramos]
    ax.bar(xs, vals, width=0.62, color=BLUE)
    for x, v in zip(xs, vals):
        ax.text(x, v + 1.8, f'{n_es(v)}%', ha='center', fontsize=17, weight=700, color=INK)
    ax.set_xticks(xs, [t['tramo'].replace('más de ', '> ') for t in tramos], fontsize=14, color=INK2)
    ax.set_ylim(0, 100); ax.set_yticks([0, 25, 50, 75, 100], ['0%', '25%', '50%', '75%', '100%'], fontsize=12, color=MUTED)
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(BASE); ax.tick_params(length=0)
    ax.grid(axis='y', color=GRID, lw=1); ax.set_axisbelow(True); ax.patch.set_alpha(0)
    ax.set_xlabel('distancia del jugador al balón, en pies (1 ft ≈ 30 cm)', fontsize=13, color=INK2, labelpad=12)
    fig.text(0.065, 0.728, '% de posiciones que ve la cámara', fontsize=13, color=INK2, va='center')
    panel(fig, 0.065, 0.082, 0.87, 0.105)
    fig.text(0.09, 0.1345, 'Cerca del balón, la cámara ve a casi 9 de cada 10 jugadores.\n'
             'A más de 50 pies (≈ 15 m), a uno de cada cuatro: el resto se estima.',
             fontsize=15, color=INK, va='center', linespacing=1.5, weight=600)
    pie(fig)
    return guardar(fig, '04_camara_sigue_al_balon.png')


# ---------- 5. mapa de pick and roll ----------
def fig_picks():
    fig = lienzo(5)
    P = D['picks']['loc']; n = len(P)
    titulo(fig, f'{n_es(n)} pick and roll etiquetados,\ncon su cobertura defensiva',
           'Dónde se pone el bloqueo y cómo lo defiende el defensor del balón. Cada uno\ntrae su frame exacto y sus cuatro '
           'protagonistas: material etiquetado para\nentrenar y evaluar modelos de reconocimiento de jugadas.')
    ax = fig.add_axes([0.065, 0.165, 0.87, 0.53]); dibujar_pista(ax, media=True, lw=1.6)
    ax.set_ylim(4, LARGO + 0.6)
    cats = [('over', BLUE, 'Por encima (over)'), ('under', ORANGE, 'Por debajo (under)'), ('switch', AQUA, 'Cambio (switch)')]
    otros = [p for p in P if p[2] not in ('over', 'under', 'switch')]
    x, y = a_media_pista([p[0] for p in otros], [p[1] for p in otros])
    ax.scatter(x, y, s=34, color=GRAY, ec=SURF, lw=0.8, zorder=3)
    for c, col, _ in cats[::-1]:
        sel = [p for p in P if p[2] == c]
        x, y = a_media_pista([p[0] for p in sel], [p[1] for p in sel])
        ax.scatter(x, y, s=34, color=col, ec=SURF, lw=0.8, zorder=4, alpha=0.9)
    ly = 0.128
    for (c, col, t), xl in zip(cats + [(None, GRAY, 'Ice o blitz')], [0.065, 0.30, 0.55, 0.77]):
        cnt = sum(p[2] == c for p in P) if c else len(otros)
        punto(fig, xl + 0.008, ly, col)
        fig.text(xl + 0.024, ly + 0.002, t, fontsize=13, va='center', color=INK)
        fig.text(xl + 0.024, ly - 0.024, f'{n_es(cnt)}  ·  {n_es(100 * cnt / n)}%', fontsize=12.5, va='center', color=INK2, weight=600)
    fig.text(0.065, 0.077, 'Aro de ataque arriba. Todas las jugadas orientadas hacia el mismo aro.', fontsize=12, color=MUTED, va='center')
    pie(fig)
    return guardar(fig, '05_mapa_pick_and_roll.png')


# ---------- 6. por qué importa ----------
def fig_por_que():
    fig = lienzo(6)
    titulo(fig, 'Por qué importa para\nla investigación', 'Lo que aporta un repositorio así al estado del arte.')
    puntos = [
        ('Una segunda fuente pública', 'Casi toda la investigación con tracking de baloncesto se ha\nhecho con los datos '
         'de SportVU de la NBA 2015-16. Ahora se\npuede comprobar si lo aprendido funciona fuera de la NBA.'),
        ('Etiquetas al frame', f'{n_es(EV["picks"])} pick and roll, {n_es(EV["off_ball_screens"])} bloqueos indirectos, '
         f'{n_es(EV["drives"])} penetraciones…\ncon roles y coberturas. La base para entrenar y evaluar\nmodelos de reconocimiento de jugadas.'),
        ('Incertidumbre explícita', 'Cada posición dice si se ve o se estima, y con qué error.\nPermite ponderar los datos en lugar de fiarse de todos por igual.'),
        ('Reproducible', 'Licencia MIT y una documentación clara, que avisa de sus propias\nlimitaciones. Cualquiera puede repetir y '
         'contrastar los resultados.'),
    ]
    y = 0.745
    for i, (t, d) in enumerate(puntos):
        fig.add_artist(Circle((0.083, y), 0.016, fc=BLUE, ec='none', transform=fig.transFigure))
        fig.text(0.083, y, str(i + 1), fontsize=14, color='white', weight=700, ha='center', va='center')
        fig.text(0.115, y, t, fontsize=19, weight=700, va='center')
        fig.text(0.115, y - 0.028, d, fontsize=14, color=INK2, va='top', linespacing=1.5)
        y -= 0.075 + 0.0215 * (d.count(chr(10)) + 1)
    panel(fig, 0.065, 0.082, 0.87, 0.105)
    fig.text(0.09, 0.1345, f'He dejado una libreta con la extracción y esta exploración\npara quien quiera empezar: {REPO}',
             fontsize=15, color=INK, va='center', linespacing=1.5, weight=600)
    pie(fig)
    return guardar(fig, '06_por_que_importa.png')


if __name__ == '__main__':
    pngs = [fig_portada(), fig_contenido(), fig_incertidumbre(), fig_camara(), fig_picks(), fig_por_que()]
    ims = [Image.open(p).convert('RGB') for p in pngs]
    pdf = AQUI / 'carrusel.pdf'
    ims[0].save(pdf, save_all=True, append_images=ims[1:], resolution=DPI)
    print('->', pdf.relative_to(RAIZ))
    if 'USUARIO' in REPO:
        print('AVISO: falta poner la URL del repositorio en REPO')
