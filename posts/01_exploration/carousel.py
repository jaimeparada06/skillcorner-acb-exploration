"""Builds the LinkedIn carousel for post 01 from the numbers produced by notebook 01.

Usage (from the repository root, after running notebooks/01_extraction_and_exploration.ipynb):
    python posts/01_exploration/carousel.py

Output in posts/01_exploration/:
    images/01..06_*.png   (2160x2700, LinkedIn 4:5 format at 2x)
    carousel.pdf          (all six as a LinkedIn document)
"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from skc.court import (draw_court, to_half_court, fmt, HALF_LENGTH,
                       SURF, INK, INK2, MUTED, GRID, BASE, PANEL, BLUE, ORANGE, AQUA, GRAY)

D = json.load(open(ROOT / 'figures' / '01' / 'numbers.json', encoding='utf-8'))
T, EV = D['tracking'], D['events']
IMG = HERE / 'images'; IMG.mkdir(exist_ok=True)

AUTHOR = 'Jaime Parada'
REPO = 'github.com/jaimeparada06/skillcorner-acb-exploration'
TOTAL = 6

plt.rcParams.update({'font.family': 'Inter', 'font.size': 14, 'text.color': INK})
W_IN, H_IN, DPI = 10.8, 13.5, 200


# ---------- shared pieces ----------
def canvas(n):
    fig = plt.figure(figsize=(W_IN, H_IN), dpi=DPI, facecolor=SURF)
    fig.text(0.065, 0.958, f'OPEN TRACKING DATA FROM THE LIGA ACB  ·  {n}/{TOTAL}', fontsize=12, color=MUTED, weight=600)
    return fig


def title(fig, t, sub, y=0.935, gap=None):
    fig.text(0.065, y, t, fontsize=33, weight=700, va='top', linespacing=1.12, color=INK)
    nl = t.count('\n') + 1
    fig.text(0.065, y - (gap or 0.05 * nl + 0.018), sub, fontsize=15.5, color=INK2, va='top', linespacing=1.5)


def footer(fig):
    fig.add_artist(plt.Line2D([0.065, 0.935], [0.058, 0.058], color=GRID, lw=1, transform=fig.transFigure))
    fig.text(0.065, 0.035, 'Data: SkillCorner Open Data (MIT licence)  ·  github.com/SkillCorner/opendata-basketball',
             fontsize=10.5, color=MUTED, va='center')
    fig.text(0.935, 0.035, AUTHOR, fontsize=11, color=INK2, va='center', ha='right', weight=600)


def panel(fig, x, y, w, h, color=PANEL):
    fig.add_artist(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.014',
                                  fc=color, ec='none', transform=fig.transFigure, zorder=-5))


def dot(fig, x, y, col, r=0.0075, hollow=False):
    fig.add_artist(Circle((x, y), r, fc='none' if hollow else col, ec=col if hollow else 'none', lw=2,
                          transform=fig.transFigure))


def save(fig, name):
    p = IMG / name
    fig.savefig(p, facecolor=SURF, dpi=DPI); plt.close(fig)
    print('->', p.relative_to(ROOT).as_posix())
    return p


# ---------- 1. cover ----------
def fig_cover():
    fig = canvas(1)
    title(fig, 'Open basketball\ntracking data, finally\nbeyond the NBA',
          'SkillCorner has released player and ball tracking for 10 games of the\nSpanish Liga ACB 2025-26, extracted from '
          'the TV broadcast, under an\nMIT licence. Here is what a first exploration shows.', gap=0.185)
    n_actions = sum(EV[k] for k in ('picks', 'off_ball_screens', 'drives', 'handoffs', 'isolations', 'posts', 'closeouts'))
    tiles = [(str(T['games']), 'full games of tracking\nat 25 fps'),
             (fmt(T['positions'] / 1e6, 1) + 'M', 'player positions, each\nwith its own reliability'),
             (fmt(n_actions), 'labelled actions, each\nwith its exact frame'),
             ('293', 'games of the season\nin the aggregates')]
    for i, (v, t) in enumerate(tiles):
        x = 0.065 + (i % 2) * 0.44; y = 0.405 - (i // 2) * 0.2
        panel(fig, x, y, 0.42, 0.18)
        fig.text(x + 0.03, y + 0.115, v, fontsize=46, weight=700, va='center', color=BLUE if i == 0 else INK)
        fig.text(x + 0.03, y + 0.048, t, fontsize=14, color=INK2, va='center', linespacing=1.4)
    fig.text(0.065, 0.115, 'Thank you, SkillCorner, for contributing data like this to the state of the art.',
             fontsize=16, weight=600, color=INK, va='center')
    footer(fig)
    return save(fig, '01_cover.png')


# ---------- 2. what is inside ----------
def fig_contents():
    fig = canvas(2)
    title(fig, "What's in the repository",
          'Three layers, each derived from the one before. Everything shares the same\nframe index, so any event can be '
          'located in the tracking data.')
    agg_cols = sum(a['columns'] for a in D['aggregates'].values())

    def card(y, h, num, card_title, figure, unit, text=None):
        top = y + h
        panel(fig, 0.065, y, 0.87, h)
        fig.add_artist(Circle((0.103, top - 0.036), 0.016, fc=BLUE, ec='none', transform=fig.transFigure))
        fig.text(0.103, top - 0.036, num, fontsize=14, color='white', weight=700, ha='center', va='center')
        fig.text(0.135, top - 0.036, card_title, fontsize=19, weight=700, va='center')
        fig.text(0.09, top - 0.105, figure, fontsize=42, weight=700, va='center')
        fig.text(0.09, top - 0.148, unit, fontsize=13, color=INK2, va='center')
        if text:
            fig.text(0.44, top - 0.078, text, fontsize=14, color=INK, va='top', linespacing=1.5)
        return top

    card(0.585, 0.205, '1', 'Tracking', fmt(T['positions'] / 1e6, 1) + 'M', 'player positions',
         f'{T["games"]} full games at 25 fps: x/y for all\n10 players and x/y/z for the ball, in feet.\n'
         f'The camera sees {fmt(T["pct_detected"])}% of the positions; the\nrest are estimated and flagged as such.')
    top2 = card(0.28, 0.285, '2', 'Events with their exact frame', '20', 'tables per game')
    fig.text(0.09, top2 - 0.19, 'Shots, passes, dribbles, rebounds,\nfouls… and named plays, with\nwho was guarding whom.',
             fontsize=12.5, color=INK2, va='top', linespacing=1.5)
    actions = [('Pick and roll', 'picks'), ('Off-ball screen', 'off_ball_screens'), ('Drive', 'drives'),
               ('Closeout', 'closeouts'), ('Handoff', 'handoffs'), ('Isolation', 'isolations'), ('Post-up', 'posts')]
    ax = fig.add_axes([0.62, 0.305, 0.25, 0.185]); ax.patch.set_alpha(0)
    vals = [EV[k] for _, k in actions]; ys = np.arange(len(actions))[::-1]
    ax.barh(ys, vals, height=0.56, color=BLUE)
    for yy, (lab, _), v in zip(ys, actions, vals):
        ax.text(-max(vals) * 0.05, yy, lab, ha='right', va='center', fontsize=13, color=INK)
        ax.text(v + max(vals) * 0.03, yy, fmt(v), va='center', fontsize=13, color=INK, weight=600)
    ax.set_xlim(0, max(vals) * 1.25); ax.set_ylim(-0.6, len(actions) - 0.4); ax.axis('off')
    ax.axvline(0, color=BASE, lw=1)
    fig.text(0.91, top2 - 0.036, 'labelled plays across the 10 games', fontsize=12, color=INK2, va='center', ha='right')
    card(0.09, 0.17, '3', 'Season aggregates', '293', 'games of the 2025-26 ACB season',
         f'Shots, drives and pick and rolls per player:\n3 CSVs with {fmt(agg_cols)} columns, broken down by\nzone, shot type and defensive coverage.')
    footer(fig)
    return save(fig, '02_whats_inside.png')


# ---------- 3. uncertainty in one frame ----------
def fig_uncertainty():
    fig = canvas(3)
    title(fig, 'Every position tells you\nhow much to trust it',
          "The broadcast camera doesn't always see all ten players. When one goes\noff screen, the position is "
          'estimated, flagged, and given an error margin.\nFor training models, that information is extremely valuable.')
    E = D['example']
    ax = fig.add_axes([0.065, 0.255, 0.87, 0.47]); draw_court(ax, half=True, lw=1.6)
    ax.set_ylim(4, HALF_LENGTH + 0.6)
    ps = sorted(E['players'], key=lambda p: -p['err'])
    for p in ps:
        x, y = p['xy']; col = BLUE if p['offence'] else ORANGE; r = max(p['err'], 0)
        ax.add_patch(Circle((x, y), r, fc=col, alpha=0.10 if p['det'] else 0.16, ec='none', zorder=2))
        if not p['det']:
            ax.add_patch(Circle((x, y), r, fc='none', ec=col, lw=1.4, alpha=0.7, zorder=2))
        ax.scatter(x, y, s=330, color=col if p['det'] else SURF, ec=col if not p['det'] else SURF,
                   lw=2.6 if not p['det'] else 2, zorder=5)
        ax.text(x, y, p['jersey'], ha='center', va='center', fontsize=10.5, weight=700,
                color='white' if p['det'] else col, zorder=6)
    bx, by = E['ball']
    ax.scatter(bx, by, s=90, color=INK, ec=SURF, lw=1.5, zorder=7)
    ax.annotate('ball', xy=(bx, by), xytext=(bx - 1.4, by + 0.6), fontsize=12, color=INK2, ha='right', va='bottom')
    worst = ps[0]; px, py = worst['xy']; r = worst['err']
    tx = max(-24, px - 11) if px < 0 else min(24, px + 11)
    ax.annotate(f'Off screen: estimated position,\nmargin ±{fmt(r, 1)} ft (≈ {fmt(r * 0.3048, 1)} m)',
                xy=(px, py + r), xytext=(tx, py + r + 1.6), fontsize=13, color=INK, ha='left' if px < 0 else 'right',
                va='bottom', linespacing=1.4, bbox=dict(boxstyle='square,pad=0.15', fc=SURF, ec='none'),
                arrowprops=dict(arrowstyle='-', color=INK2, lw=1, shrinkA=0, shrinkB=0))
    lx, ly = 0.065, 0.225
    for i, (c, t) in enumerate([(BLUE, f'Offence · {E["offence"]}'), (ORANGE, f'Defence · {E["defence"]}')]):
        dot(fig, lx + 0.008 + i * 0.36, ly, c)
        fig.text(lx + 0.024 + i * 0.36, ly, t, fontsize=13, va='center', color=INK)
    dot(fig, lx + 0.008, ly - 0.03, INK2, r=0.0072, hollow=True)
    fig.text(lx + 0.024, ly - 0.03, 'Hollow = estimated position  ·  halo = error margin (90%), to scale',
             fontsize=13, va='center', color=INK2)
    fig.add_artist(plt.Line2D([0.065, 0.935], [0.168, 0.168], color=GRID, lw=1, transform=fig.transFigure))
    fig.text(0.065, 0.152, f'Across the {T["games"]} games', fontsize=12, color=MUTED, va='center', weight=600)
    tiles = [(fmt(T['pct_detected'], 1) + '%', 'of positions are seen\nby the camera'),
             (fmt(T['err_detected'], 1) + ' ft', 'mean error when\nseen (≈ ' + fmt(T['err_detected'] * 30.48) + ' cm)'),
             (fmt(T['err_estimated'], 1) + ' ft', 'mean error when\nestimated (≈ ' + fmt(T['err_estimated'] * 0.3048, 1) + ' m)')]
    for i, (v, t) in enumerate(tiles):
        x = 0.065 + i * 0.3
        fig.text(x, 0.118, v, fontsize=28, weight=700, va='center')
        fig.text(x, 0.08, t, fontsize=12, color=INK2, va='center', linespacing=1.35)
    fig.text(0.935, 0.152, f'Real Madrid vs Lenovo Tenerife · frame {E["frame"]}', fontsize=11, color=MUTED, va='center', ha='right')
    footer(fig)
    return save(fig, '03_position_reliability.png')


# ---------- 4. the camera follows the ball ----------
def fig_camera():
    fig = canvas(4)
    title(fig, 'The camera follows the ball',
          'The further a player is from the ball, the more likely they are to be off\nscreen, with an estimated position. '
          "That's expected from a broadcast, and\nworth keeping in mind when training models.")
    bands = D['detection_by_distance']
    ax = fig.add_axes([0.11, 0.25, 0.825, 0.45])
    xs = np.arange(len(bands)); vals = [b['pct'] for b in bands]
    ax.bar(xs, vals, width=0.62, color=BLUE)
    for x, v in zip(xs, vals):
        ax.text(x, v + 1.8, f'{fmt(v)}%', ha='center', fontsize=17, weight=700, color=INK)
    ax.set_xticks(xs, [b['band'].replace('over ', '> ') for b in bands], fontsize=14, color=INK2)
    ax.set_ylim(0, 100); ax.set_yticks([0, 25, 50, 75, 100], ['0%', '25%', '50%', '75%', '100%'], fontsize=12, color=MUTED)
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(BASE); ax.tick_params(length=0)
    ax.grid(axis='y', color=GRID, lw=1); ax.set_axisbelow(True); ax.patch.set_alpha(0)
    ax.set_xlabel('distance from player to ball, in feet', fontsize=13, color=INK2, labelpad=12)
    fig.text(0.065, 0.728, '% of positions seen by the camera', fontsize=13, color=INK2, va='center')
    panel(fig, 0.065, 0.082, 0.87, 0.105)
    fig.text(0.09, 0.1345, 'Close to the ball, the camera sees almost 9 in 10 players.\n'
             'More than 50 ft away (≈ 15 m), only 1 in 4: the rest are estimated.',
             fontsize=15, color=INK, va='center', linespacing=1.5, weight=600)
    footer(fig)
    return save(fig, '04_camera_follows_the_ball.png')


# ---------- 5. pick and roll map ----------
def fig_picks():
    fig = canvas(5)
    P = D['picks']['loc']; n = len(P)
    title(fig, f'{fmt(n)} labelled pick and rolls,\nwith their defensive coverage',
          "Where the screen is set and how the ball handler's defender plays it. Each\none comes with its exact frame and "
          'its four players: labelled data to train\nand evaluate play-recognition models.')
    ax = fig.add_axes([0.065, 0.165, 0.87, 0.53]); draw_court(ax, half=True, lw=1.6)
    ax.set_ylim(4, HALF_LENGTH + 0.6)
    cats = [('over', BLUE, 'Over'), ('under', ORANGE, 'Under'), ('switch', AQUA, 'Switch')]
    other = [p for p in P if p[2] not in ('over', 'under', 'switch')]
    x, y = to_half_court([p[0] for p in other], [p[1] for p in other])
    ax.scatter(x, y, s=34, color=GRAY, ec=SURF, lw=0.8, zorder=3)
    for c, col, _ in cats[::-1]:
        sel = [p for p in P if p[2] == c]
        x, y = to_half_court([p[0] for p in sel], [p[1] for p in sel])
        ax.scatter(x, y, s=34, color=col, ec=SURF, lw=0.8, zorder=4, alpha=0.9)
    ly = 0.128
    for (c, col, t), xl in zip(cats + [(None, GRAY, 'Ice or blitz')], [0.065, 0.30, 0.55, 0.77]):
        cnt = sum(p[2] == c for p in P) if c else len(other)
        dot(fig, xl + 0.008, ly, col)
        fig.text(xl + 0.024, ly + 0.002, t, fontsize=13, va='center', color=INK)
        fig.text(xl + 0.024, ly - 0.024, f'{fmt(cnt)}  ·  {fmt(100 * cnt / n)}%', fontsize=12.5, va='center', color=INK2, weight=600)
    fig.text(0.065, 0.077, 'Offensive hoop at the top. All plays oriented towards the same hoop.', fontsize=12, color=MUTED, va='center')
    footer(fig)
    return save(fig, '05_pick_and_roll_map.png')


# ---------- 6. why it matters ----------
def fig_why():
    fig = canvas(6)
    title(fig, 'Why it matters\nfor research', 'What a repository like this adds to the state of the art.')
    points = [
        ('A second public source', 'Most research on basketball tracking has been done with the\n2015-16 NBA SportVU '
         'data. Now we can test whether what we\nlearned there holds outside the NBA.'),
        ('Frame-level labels', f'{fmt(EV["picks"])} pick and rolls, {fmt(EV["off_ball_screens"])} off-ball screens, '
         f'{fmt(EV["drives"])} drives…\nwith roles and coverages. The foundation for training and\nevaluating play-recognition models.'),
        ('Explicit uncertainty', 'Every position says whether it was seen or estimated, and with\nwhat error, so data can be '
         'weighted instead of trusted equally.'),
        ('Reproducible', 'MIT licence and clear documentation that is upfront about its\nown limitations. Anyone can '
         'repeat and check the results.'),
    ]
    y = 0.745
    for i, (t, d) in enumerate(points):
        fig.add_artist(Circle((0.083, y), 0.016, fc=BLUE, ec='none', transform=fig.transFigure))
        fig.text(0.083, y, str(i + 1), fontsize=14, color='white', weight=700, ha='center', va='center')
        fig.text(0.115, y, t, fontsize=19, weight=700, va='center')
        fig.text(0.115, y - 0.028, d, fontsize=14, color=INK2, va='top', linespacing=1.5)
        y -= 0.075 + 0.0215 * (d.count(chr(10)) + 1)
    panel(fig, 0.065, 0.078, 0.87, 0.135)
    fig.text(0.09, 0.16, 'I have shared a notebook with the extraction and this exploration\nfor anyone who wants to get started:',
             fontsize=15, color=INK, va='center', linespacing=1.5, weight=600)
    fig.text(0.09, 0.113, REPO, fontsize=15, color=BLUE, va='center', weight=700)
    footer(fig)
    return save(fig, '06_why_it_matters.png')


if __name__ == '__main__':
    pngs = [fig_cover(), fig_contents(), fig_uncertainty(), fig_camera(), fig_picks(), fig_why()]
    ims = [Image.open(p).convert('RGB') for p in pngs]
    pdf = HERE / 'carousel.pdf'
    ims[0].save(pdf, save_all=True, append_images=ims[1:], resolution=DPI)
    print('->', pdf.relative_to(ROOT).as_posix())
