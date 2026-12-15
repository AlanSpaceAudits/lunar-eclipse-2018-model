"""Measure the tilt from the pixels Blender reports and compare it with each model and with the video's board."""
import json, numpy as np
from sites import *
S, P = json.load(open('scene.json')), json.load(open('renders/pixels.json')); slug = lambda k: k.replace('é', 'e').replace(' ', '_').replace(':', '')
tilt = lambda p: np.degrees(np.arctan2(p['N'][0] - p['S'][0], p['S'][1] - p['N'][1]))
direc = lambda p, k: np.degrees(np.arctan2(p[k][0] - p['centre'][0], p['centre'][1] - p[k][1]))
out = {}
for k, v in S['views'].items():
    a, b = tilt(P['A_' + slug(k)]), tilt(P['B_' + slug(k)]); out[k] = (a, b)
    assert abs(wrap(a - v['A']['roll'])) < .1 and abs(wrap(b - v['B']['roll'])) < .1, (k, a, b)
    gap = max(np.hypot(*(np.subtract(P['A_' + slug(k)][q], P['A_' + slug(k)]['centre'])/1.0 - np.subtract(P['B_' + slug(k)][q], P['B_' + slug(k)]['centre'])*(np.hypot(*np.subtract(P['A_' + slug(k)]['N'], P['A_' + slug(k)]['centre']))/np.hypot(*np.subtract(P['B_' + slug(k)]['N'], P['B_' + slug(k)]['centre']))))) for q in LM)
    print(f"{k:20s} A {a:8.2f}  B {b:8.2f}  board {BOARD.get(k, float('nan')):7.1f}  largest landmark gap A to B {gap:.2f} px of 900")
e = [float(wrap(direc(P['V_' + slug(k)], q) - direc(P['B_' + slug(k)], q))) for k in list(SITES) for q in LM if not (k in () )]
print('video layer turn seen in each view: mean %.1f, range %.1f to %.1f' % (np.mean(e), min(e), max(e)))
