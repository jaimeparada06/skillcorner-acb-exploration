"""Builds the LinkedIn carousel for post 01 from the numbers produced by notebook 01.

Usage (from the repository root, after running notebooks/01_extraction_and_exploration.ipynb):
    python posts/01_exploration/carousel.py

Output in posts/01_exploration/:
    images/01..06_*.png   (2160x2700, LinkedIn 4:5 format at 2x)
    SkillCorner_Data_Carousel.pdf  (all six as a LinkedIn document)
"""
import gzip, json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import to_rgba
from matplotlib.patches import Circle
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from skc.court import (draw_court, to_half_court, fmt, HALF_LENGTH, HALF_WIDTH, HOOP_X, R_THREE, Y_CORNER,
                       LANE_WIDTH, LANE_LENGTH, R_CIRCLE)
from skc.slides import (W, DPI, NEON, LIME, GREEN, WHITE, TRACK, INK, INK2, MUTED, BAR_GRAY, VIOLET, BLACK,
                        PANEL_DARK, GRAD, GRAD_DARK, canvas, sub_axes, font, glow_background, dark_background, cut_path,
                        shape, grad_shape, card, dark_panel, glass, rule, text, rich, text_width, dot)

D = json.load(open(ROOT / 'figures' / '01' / 'numbers.json', encoding='utf-8'))
T, EV = D['tracking'], D['events']
IMG = HERE / 'images'; IMG.mkdir(exist_ok=True)

AUTHOR = 'JAIME PARADA'
REPO = 'github.com/jaimeparada06/skillcorner-acb-exploration'
X0, X1 = 56, W - 56          # side margins
BODY = '#333333'
COURT_LINE, COURT_HOOP = '#5E5E5E', '#C8C8C8'


# ---------- shared pieces ----------
def header(ax, dark=False):
    a, b, c = (WHITE, '#D8D8D8', WHITE) if dark else (MUTED, MUTED, BAR_GRAY)
    rich(ax, X0, 66, [('LIGA ACB ', 'Bold', a), ('OPEN TRACKING DATA', 'Regular', b)], size=22)
    xa = X0 + text_width('LIGA ACB ', 22, 'Bold') + text_width('OPEN TRACKING DATA', 22) + 16
    xb = X1 - text_width(AUTHOR, 22, 'Bold') - 16
    rule(ax, xa, xb, 59, c, lw=0.9)
    text(ax, X1, 66, AUTHOR, 22, 'Bold', a, ha='right')


def footer(ax, n, dark=False):
    col = '#B4B4B4' if dark else MUTED
    text(ax, X0, 1312, 'Data: SkillCorner Open Data (MIT license) · github.com/SkillCorner/opendata-basketball', 18, color=col)
    text(ax, X1, 1312, f'{n:02d}', 22, 'Bold', '#D0D0D0' if dark else INK2, ha='right')


def section(ax, num, title, kicker, intro):
    """Gradient number, uppercase title, spaced kicker and a short intro."""
    text(ax, X0, 176, str(num), 92, 'SemiBold', cmap=GRAD)
    xt = X0 + text_width(str(num), 92, 'SemiBold') + 26
    text(ax, xt, 142, title, 43, 'SemiBold', max_width=X1 - xt)
    text(ax, xt, 176, kicker, 20, 'Regular', MUTED, tracking=3.2)
    text(ax, X0, 234, intro, 25, 'Medium', BODY, leading=1.38)


def save(fig, name):
    p = IMG / name
    fig.savefig(p, dpi=DPI); plt.close(fig)
    print('->', p.relative_to(ROOT).as_posix())
    return p


# ---------- 1. cover ----------
TRAILS = HERE / 'cover_trails.json'


def cover_trails(gid=184439, f0=1060, f1=1240):
    """Seven seconds of one possession (Lenovo Tenerife's attack, ends in a made three), for the cover drawing."""
    if TRAILS.exists():
        return json.load(open(TRAILS, encoding='utf-8'))
    d = ROOT / 'opendata-basketball' / 'data' / 'matches' / str(gid)
    ev = json.load(open(d / f'{gid}_dynamic_events.json', encoding='utf-8'))
    poss = next(p for p in ev['possessions'] if p['startFrame'] <= f0 < p['endFrame'])
    tracks = {}
    with gzip.open(d / f'{gid}_tracking_data.jsonl.gz', 'rt', encoding='utf-8') as f:
        for line in f:
            o = json.loads(line)
            if o['frameIdx'] < f0:
                continue
            if o['frameIdx'] > f1:
                break
            for p in o['homePlayers'] + o['awayPlayers']:
                tracks.setdefault(p['playerId'], []).append(p['xyz'])
            if o['ball']:
                tracks.setdefault('ball', []).append(o['ball']['xyz'])
    out = []
    for pid, xyz in tracks.items():
        a = np.array(xyz, float)
        u, v = to_half_court(a[:, 0], a[:, 1], mirror=not poss['leftHoop'])
        z = a[:, 2] if pid == 'ball' else np.zeros(len(a))
        side = 'ball' if pid == 'ball' else 'offense' if pid in poss['offPlayerIds'] else 'defense'
        out.append(dict(side=side, points=np.column_stack([u, v, z])[::2].round(2).tolist()))
    trails = dict(gid=gid, f0=f0, f1=f1, tracks=out)
    json.dump(trails, open(TRAILS, 'w', encoding='utf-8'))
    return trails


def project(u, v, z=0):
    """Half court in feet -> cover pixels, seen from behind the half-court line."""
    u, v, z = (np.asarray(k, float) for k in (u, v, z))
    s = 1 / (v + 56)
    return W / 2 + u * 1310 * s, 56400 * s - z * 850 * s


def cover_court(ax):
    def line(u, v, z=0.0, lw=1.5, alpha=.42):
        u, v, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(z, float))
        x, y = project(u, v, z)
        ax.plot(x, y, color=WHITE, lw=lw, alpha=alpha, zorder=3, solid_joinstyle='round')
    L, B = HALF_WIDTH, HALF_LENGTH
    x, y = project([-L, L, L, -L], [0, 0, B, B])
    ax.fill(x, y, color='#000000', alpha=.30, zorder=2, lw=0)
    line([-L, L, L, -L, -L], [0, 0, B, B, 0])
    t = np.linspace(0, 2 * np.pi, 201)
    line(R_CIRCLE * np.cos(t[:101]), R_CIRCLE * np.sin(t[:101]))
    line([-LANE_WIDTH / 2, -LANE_WIDTH / 2, LANE_WIDTH / 2, LANE_WIDTH / 2], [B, B - LANE_LENGTH, B - LANE_LENGTH, B])
    line(R_CIRCLE * np.cos(t[100:]), B - LANE_LENGTH + R_CIRCLE * np.sin(t[100:]))
    a = np.arcsin(Y_CORNER / R_THREE); th = np.linspace(-a, a, 120)
    line(np.r_[-Y_CORNER, R_THREE * np.sin(th), Y_CORNER], np.r_[B, HOOP_X - R_THREE * np.cos(th), B])
    line(.75 * np.cos(t), HOOP_X + .75 * np.sin(t), 10, lw=2, alpha=.95)
    line([-3, 3, 3, -3, -3], [B - 4] * 5, [9.5, 9.5, 13, 13, 9.5], lw=1.4, alpha=.8)

    order = ['defense', 'offense', 'ball']
    for k in sorted(cover_trails()['tracks'], key=lambda k: order.index(k['side'])):
        p = np.array(k['points']); side = k['side']
        p = p[p[:, 1] > 0]
        x, y = project(p[:, 0], p[:, 1], p[:, 2])
        c = {'offense': NEON, 'defense': WHITE, 'ball': LIME}[side]
        seg = np.stack([np.column_stack([x[:-1], y[:-1]]), np.column_stack([x[1:], y[1:]])], 1)
        fade = np.linspace(0.03, 1, len(seg)) ** 1.3
        for lw, al in (((1.6, .9),) if side == 'ball' else ((9, .10), (4.5, .20), (2.2, .95))):
            al *= .55 if side == 'defense' else 1
            ax.add_collection(LineCollection(seg, colors=[to_rgba(c, f * al) for f in fade], linewidths=lw, zorder=4,
                                             capstyle='butt'))
        if side == 'ball':
            ax.scatter(x[-1], y[-1], s=110, color=LIME, ec=BLACK, lw=1.2, zorder=7)
        else:
            for s, al in ((1500, .07), (800, .12)):
                ax.scatter(x[-1], y[-1], s=s, color=c, alpha=al, lw=0, zorder=5)
            ax.scatter(x[-1], y[-1], s=210, color=c if side == 'offense' else '#1B1B1B', ec=c, lw=1.8, zorder=6)


def fig_cover():
    fig, ax = canvas(BLACK)
    glow_background(ax)
    text(ax, W / 2, 92, 'A FIRST EXPLORATION BY JAIME PARADA', 24, 'Medium', WHITE, ha='center', tracking=4)

    bx, by, bw, bh = 70, 136, W - 140, 244
    glass(ax, bx, by, bw, bh, cut=46)
    text(ax, W / 2, by + 98, 'SKILLCORNER OPENS UP', 66, 'Light', WHITE, ha='center', max_width=bw - 110)
    text(ax, W / 2, by + 184, 'BASKETBALL TRACKING DATA', 70, 'BoldItalic', WHITE, ha='center', max_width=bw - 90)
    tag = 'LIGA ACB · 2025-26 SEASON'
    tw = text_width(tag, 27, 'SemiBold', 4) + 64
    grad_shape(ax, cut_path(W / 2 - tw / 2, by + bh - 25, tw, 52, cut=16, r=4), zorder=5)
    text(ax, W / 2 + 2, by + bh + 10, tag, 27, 'SemiBold', INK, ha='center', tracking=4, zorder=7)

    cover_court(ax)
    text(ax, W / 2, 1046, 'Player and ball tracking, extracted from the TV broadcast, under an MIT license',
         25, 'Regular', '#EDEDED', ha='center')

    n_actions = sum(EV[k] for k in ('picks', 'off_ball_screens', 'drives', 'handoffs', 'isolations', 'posts', 'closeouts'))
    tiles = [(str(T['games']), 'full games of\ntracking at 25 fps'),
             (fmt(T['positions'] / 1e6, 1) + 'M', 'player positions,\nwith reliability'),
             (fmt(n_actions), 'labeled actions,\nwith exact frame'),
             ('293', 'season games in\nthe aggregates')]
    gap = 16; tw = (X1 - X0 - 3 * gap) / 4
    for i, (v, t) in enumerate(tiles):
        x = X0 + i * (tw + gap)
        glass(ax, x, 1084, tw, 180, cut=24)
        text(ax, x + 22, 1158, v, 62, 'SemiBold', cmap=GRAD)
        text(ax, x + 22, 1204, t, 22, 'Regular', '#E4E4E4', leading=1.36)
    footer(ax, 1, dark=True)
    return save(fig, '01_cover.png')


# ---------- 2. what is inside ----------
def fig_contents():
    fig, ax = canvas()
    header(ax)
    section(ax, 1, "WHAT'S IN THE REPOSITORY", 'THREE LAYERS, ONE FRAME INDEX',
            'Each layer is derived from the one before. Everything shares the same frame\n'
            'index, so any event can be located in the tracking data.')
    agg_cols = sum(a['columns'] for a in D['aggregates'].values())
    xr = 452

    def layer(y, h, title, figure, unit):
        card(ax, X0, y, X1 - X0, h)
        text(ax, X0 + 28, y + 52, title, 31, 'Medium')
        text(ax, X0 + 28, y + 136, figure, 78, 'SemiBold', cmap=GRAD_DARK)
        text(ax, X0 + 28, y + 172, unit, 23, color=INK2)

    y = 302
    layer(y, 214, 'TRACKING', fmt(T['positions'] / 1e6, 1) + 'M', 'player positions')
    text(ax, xr, y + 72, f'{T["games"]} full games at 25 fps: x/y for all 10 players and\nx/y/z for the ball, in feet.\n'
         f'The camera sees {fmt(T["pct_detected"])}% of the positions; the rest\nare estimated and flagged as such.', 24, color=BODY)

    y = 536
    layer(y, 474, 'EVENTS WITH THEIR EXACT FRAME', '20', 'tables per game')
    text(ax, X0 + 28, y + 238, 'Shots, passes, dribbles,\nrebounds, fouls… and\nnamed plays, with who\nwas guarding whom.', 24, color=BODY)
    actions = [('Pick and roll', 'picks'), ('Off-ball screen', 'off_ball_screens'), ('Drive', 'drives'),
               ('Closeout', 'closeouts'), ('Handoff', 'handoffs'), ('Isolation', 'isolations'), ('Post-up', 'posts')]
    text(ax, xr, y + 108, 'LABELED PLAYS ACROSS THE 10 GAMES', 18, 'Medium', MUTED, tracking=2)
    bx0, bx1 = xr + 182, X1 - 118
    top = max(EV[k] for _, k in actions)
    for i, (lab, k) in enumerate(actions):
        yy = y + 132 + i * 45
        w = (bx1 - bx0) * EV[k] / top
        grad_shape(ax, cut_path(bx0, yy, w, 31, cut=min(11, w / 2), r=2, bl=False))
        text(ax, bx0 - 14, yy + 23, lab, 23, color=INK, ha='right')
        text(ax, bx0 + w + 12, yy + 23, fmt(EV[k]), 23, 'SemiBold')

    y = 1030
    layer(y, 214, 'SEASON AGGREGATES', '293', 'games of the season')
    text(ax, xr, y + 90, f'Shots, drives and pick and rolls per player:\n3 CSVs with {fmt(agg_cols)} columns, broken down by zone,\n'
         'shot type and defensive coverage.', 24, color=BODY)
    footer(ax, 2)
    return save(fig, '02_whats_inside.png')


# ---------- 3. uncertainty in one frame ----------
def fig_uncertainty():
    fig, ax = canvas()
    header(ax)
    section(ax, 2, 'EVERY POSITION TELLS YOU HOW MUCH TO TRUST IT', 'SEEN BY THE CAMERA, OR ESTIMATED',
            "The broadcast camera doesn't always see all ten players. When one goes off\n"
            'screen, the position is estimated, flagged, and given an error margin.')
    E = D['example']
    px, py, pw, ph = X0, 302, X1 - X0, 722
    dark_panel(ax, px, py, pw, ph)
    cw = 690; ch = cw * (HALF_LENGTH + .6 - 4) / (2 * HALF_WIDTH + 1.2)
    c = sub_axes(fig, W / 2 - cw / 2, py + 24, cw, ch)
    draw_court(c, half=True, lw=1.4, color=COURT_LINE, hoop=COURT_HOOP)
    c.set_ylim(4, HALF_LENGTH + .6)
    ps = sorted(E['players'], key=lambda p: -p['err'])
    for p in ps:
        x, y = p['xy']; col = NEON if p['offense'] else WHITE; r = max(p['err'], 0)
        c.add_patch(Circle((x, y), r, fc=col, alpha=.16 if p['det'] else .20, ec='none', zorder=2))
        if not p['det']:
            c.add_patch(Circle((x, y), r, fc='none', ec=col, lw=1.4, alpha=.8, zorder=2))
        c.scatter(x, y, s=330, color=col if p['det'] else PANEL_DARK, ec=PANEL_DARK if p['det'] else col, lw=2, zorder=5)
        c.text(x, y, p['jersey'], ha='center', va='center_baseline', fontproperties=font('Bold', 11),
               color=BLACK if p['det'] else col, zorder=6)
    bx, by = E['ball']
    c.scatter(bx, by, s=90, color=LIME, ec=BLACK, lw=1.2, zorder=7)
    c.annotate('ball', xy=(bx, by), xytext=(bx - 1.3, by + .5), fontproperties=font('Medium', 15), color='#E8E8E8',
               ha='right', va='bottom')
    worst = ps[0]; wx, wy = worst['xy']; r = worst['err']
    c.annotate(f'Off screen: estimated position,\nmargin ±{fmt(r, 1)} ft (≈ {fmt(r * .3048, 1)} m)',
               xy=(wx, wy - r), xytext=(-23.5, wy - r - 1.2), fontproperties=font('Medium', 15.5), color=WHITE, ha='left',
               va='top', linespacing=1.4, zorder=8,
               arrowprops=dict(arrowstyle='-', color='#CFCFCF', lw=1, shrinkA=0, shrinkB=0))
    yl = py + ph - 74
    dot(ax, px + 46, yl - 7, NEON); text(ax, px + 66, yl, f'Offense · {E["offense"]}', 23, 'Medium', WHITE)
    dot(ax, px + 400, yl - 7, WHITE); text(ax, px + 420, yl, f'Defense · {E["defense"]}', 23, 'Medium', WHITE)
    text(ax, px + pw - 30, yl, f'frame {E["frame"]}', 20, color='#9A9A9A', ha='right')
    dot(ax, px + 46, yl + 31, '#CFCFCF', r=8, hollow=True)
    text(ax, px + 66, yl + 38, 'Hollow = estimated position  ·  halo = error margin (90%), to scale', 21, color='#CFCFCF')

    y = 1044
    card(ax, X0, y, X1 - X0, 222)
    text(ax, X0 + 28, y + 44, f'ACROSS THE {T["games"]} GAMES', 26, 'Medium')
    tiles = [(fmt(T['pct_detected'], 1) + '%', 'of positions are seen by\nthe camera'),
             (fmt(T['err_detected'], 1) + ' ft', f'mean error when seen\n(≈ {fmt(T["err_detected"] * 30.48)} cm)'),
             (fmt(T['err_estimated'], 1) + ' ft', f'mean error when estimated\n(≈ {fmt(T["err_estimated"] * .3048, 1)} m)')]
    cw = (X1 - X0 - 56 - 48) / 3
    for i, (v, t) in enumerate(tiles):
        x = X0 + 28 + i * (cw + 24)
        rule(ax, x, x + cw, y + 64, GREEN, lw=2.4)
        text(ax, x, y + 130, v, 62, 'SemiBold', cmap=GRAD_DARK)
        text(ax, x, y + 166, t, 21.5, color=INK2, leading=1.35)
    footer(ax, 3)
    return save(fig, '03_position_reliability.png')


# ---------- 4. the camera follows the ball ----------
def fig_camera():
    fig, ax = canvas()
    header(ax)
    section(ax, 3, 'THE CAMERA FOLLOWS THE BALL', 'WHO STAYS ON SCREEN',
            'The farther a player is from the ball, the more likely they are to be off screen,\n'
            "with an estimated position. That's expected from a broadcast.")
    card(ax, X0, 302, X1 - X0, 942)
    text(ax, X0 + 28, 356, 'POSITIONS SEEN BY THE CAMERA', 31, 'Medium')
    text(ax, X0 + 28, 390, '% of player positions, by distance from player to ball (in feet)', 23, color=INK2)
    bands = D['detection_by_distance']
    bx0, bx1 = X0 + 148, X1 - 28
    for i, b in enumerate(bands):
        y = 420 + i * 84; w = (bx1 - bx0) * b['pct'] / 100; far = i >= len(bands) - 2
        shape(ax, cut_path(bx0, y, bx1 - bx0, 62, cut=16, r=4, bl=False), fc=TRACK, zorder=3)
        p = cut_path(bx0, y, w, 62, cut=16, r=4, bl=False)
        if far:
            shape(ax, p, fc=BAR_GRAY, zorder=4)
        else:
            grad_shape(ax, p, zorder=4)
        text(ax, bx0 - 18, y + 41, b['band'].replace('over ', '> ') + ' ft', 26, 'Medium', ha='right')
        text(ax, bx0 + w - 24, y + 43, f'{fmt(b["pct"])}%', 33, 'SemiBold', ha='right', zorder=7)
    y = 1030
    shape(ax, cut_path(X0 + 22, y, X1 - X0 - 44, 190, cut=26), fc=TRACK, zorder=3)
    text(ax, X0 + 48, y + 50, 'KEY POINTS', 32, 'Bold', cmap=GRAD_DARK)
    for k, (a, b) in enumerate([('Close to the ball, ', 'the camera sees almost 9 in 10 players.'),
                                ('More than 50 ft away (≈ 15 m), ', 'only 1 in 4: the rest are estimated.'),
                                ('Worth keeping in mind ', 'when training models.')]):
        dot(ax, X0 + 58, y + 84 + k * 37, INK, r=4.5)
        rich(ax, X0 + 76, y + 92 + k * 37, [(a, 'Bold', INK), (b, 'Regular', BODY)], size=24)
    footer(ax, 4)
    return save(fig, '04_camera_follows_the_ball.png')


# ---------- 5. pick and roll map ----------
def fig_picks():
    fig, ax = canvas()
    header(ax)
    P = D['picks']['loc']; n = len(P)
    section(ax, 4, f'{fmt(n)} LABELED PICK AND ROLLS', 'WITH THEIR DEFENSIVE COVERAGE',
            "Where the screen is set and how the ball handler's defender plays it. Each one\n"
            'comes with its exact frame and its four players: data to train and test models.')
    px, py, pw, ph = X0, 302, X1 - X0, 942
    dark_panel(ax, px, py, pw, ph)
    cw = 880; ch = cw * (HALF_LENGTH + .6 - 4) / (2 * HALF_WIDTH + 1.2)
    c = sub_axes(fig, W / 2 - cw / 2, py + 26, cw, ch)
    draw_court(c, half=True, lw=1.5, color=COURT_LINE, hoop=COURT_HOOP)
    c.set_ylim(4, HALF_LENGTH + .6)
    cats = [('over', NEON, 'OVER'), ('under', WHITE, 'UNDER'), ('switch', VIOLET, 'SWITCH')]
    other = [p for p in P if p[2] not in ('over', 'under', 'switch')]
    for sel, col, z in [(other, '#8C8C8C', 3)] + [([p for p in P if p[2] == k], col, 4) for k, col, _ in cats]:
        x, y = to_half_court([p[0] for p in sel], [p[1] for p in sel])
        c.scatter(x, y, s=40, color=col, ec=PANEL_DARK, lw=.9, zorder=z)
    y = py + ph - 128
    cols = cats + [(None, '#8C8C8C', 'ICE OR BLITZ')]
    cw = (pw - 64 - 3 * 22) / 4
    for i, (k, col, t) in enumerate(cols):
        x = px + 32 + i * (cw + 22); cnt = sum(p[2] == k for p in P) if k else len(other)
        rule(ax, x, x + cw, y, col, lw=3)
        text(ax, x, y + 30, t, 20, 'Medium', '#D8D8D8', tracking=2)
        text(ax, x, y + 76, fmt(cnt), 44, 'SemiBold', WHITE)
        text(ax, x + text_width(fmt(cnt), 44, 'SemiBold') + 12, y + 76, f'{fmt(100 * cnt / n)}%', 25, 'Medium', '#BDBDBD')
    text(ax, px + 32, py + ph - 20, 'Offensive hoop at the top. All plays oriented toward the same hoop.', 19, color='#9A9A9A')
    footer(ax, 5)
    return save(fig, '05_pick_and_roll_map.png')


# ---------- 6. why it matters ----------
def fig_why():
    fig, ax = canvas(BLACK)
    dark_background(ax)
    header(ax, dark=True)
    text(ax, X0, 178, 'WHY IT MATTERS', 78, 'Medium', cmap=GRAD)
    text(ax, X0, 226, 'WHAT A REPOSITORY LIKE THIS ADDS TO THE STATE OF THE ART', 21, 'Regular', '#B8B8B8', tracking=3)
    points = [
        ('Open data from European basketball',
         'Public basketball tracking data is scarce. This dataset comes\nfrom the Liga ACB and is open for anyone to use.'),
        ('Frame-level labels',
         f'{fmt(EV["picks"])} pick and rolls, {fmt(EV["off_ball_screens"])} off-ball screens, {fmt(EV["drives"])} drives… with roles\n'
         'and coverages. The foundation for play-recognition models.'),
        ('Explicit uncertainty',
         'Every position says whether it was seen or estimated, and with\nwhat error, so data can be weighted instead of trusted equally.'),
        ('Reproducible',
         'MIT license and clear documentation that is upfront about its\nown limitations. Anyone can repeat and check the results.'),
    ]
    for i, (t, d) in enumerate(points):
        y = 270 + i * 186
        rule(ax, X0, X1, y, '#444444', lw=1)
        text(ax, X0 + 4, y + 110, str(i + 1), 92, 'SemiBold', cmap=GRAD)
        text(ax, X0 + 130, y + 58, t, 35, 'SemiBold', WHITE)
        text(ax, X0 + 130, y + 102, d, 26, 'Regular', '#D2D2D2', leading=1.42)
    y = 1034
    glass(ax, X0, y, X1 - X0, 210, cut=40)
    text(ax, W / 2, y + 58, 'I have shared a notebook with the extraction and this exploration', 27, 'Medium', WHITE, ha='center')
    text(ax, W / 2, y + 96, 'for anyone who wants to get started', 27, 'Medium', WHITE, ha='center')
    grad_shape(ax, cut_path(X0 + 70, y + 122, X1 - X0 - 140, 62, cut=18, r=4), zorder=5)
    text(ax, W / 2, y + 162, REPO, 27, 'SemiBold', INK, ha='center', zorder=7, max_width=X1 - X0 - 200)
    footer(ax, 6, dark=True)
    return save(fig, '06_why_it_matters.png')


if __name__ == '__main__':
    pngs = [fig_cover(), fig_contents(), fig_uncertainty(), fig_camera(), fig_picks(), fig_why()]
    ims = [Image.open(p).convert('RGB') for p in pngs]
    pdf = HERE / 'SkillCorner_Data_Carousel.pdf'
    ims[0].save(pdf, save_all=True, append_images=ims[1:], resolution=DPI, quality=92)
    print('->', pdf.relative_to(ROOT).as_posix())
