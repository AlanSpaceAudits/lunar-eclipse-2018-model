"""Write scene.json: the camera and Moon vectors of both models for the 3D build and the CAD sheets."""
import json, numpy as np
import model_geocentric as A, model_heliocentric as B
from sites import *
views = {**SITES, **FOOTAGE, **NASA23}; out = dict(video_err=VIDEO_ERR, landmarks=LM, views={}, close={})
v3 = lambda v: [float(x) for x in v]
def pack(b, t):
    tt, E, M = B.scene(t)
    return dict(cam=v3(b['cam'] - E), moon=v3(b['cam'] - E + b['los']*b['dist']), up=v3(b['sy']), los=v3(b['los']), right=v3(b['sx']), moon_rot=[v3(r) for r in B.FR.rotation_at(tt)], earth_rot=[v3(r) for r in B.wgs84.latlon(0, 0).rotation_at(tt)[[2, 1, 0]]])   # ground axes: lon 0, lon 90 E, north
for k, (la, lo, t) in views.items():
    a, b = A.view(la, lo, t), B.view(la, lo, t)
    out['views'][k] = dict(lat=la, lon=lo, t=t, A={q: (v if q == 'lm' else float(v)) for q, v in a.items()},
        B={**{q: float(b[q]) for q in ('az', 'alt', 'roll', 'slat', 'slon', 'dist')}, 'lm': b['lm'], **pack(b, t)})
for k in ('Réunion', 'Perth', 'Johannesburg'):     # the video's "much closer" Moon: 5,000 km above Réunion's ground
    b = B.view(*SITES[k], moon_km=6378 + 5000); out['close'][k] = {**{q: float(b[q]) for q in ('az', 'alt', 'roll', 'slat', 'slon', 'dist')}, 'lm': b['lm'], **pack(b, T0)}
tt, E, M = B.scene(T0); out['km'] = dict(sun_earth=float(np.linalg.norm(E)), sun_moon=float(np.linalg.norm(M)), earth_moon=float(np.linalg.norm(M - E)), earth=v3(E), moon=v3(M))
d = max(abs(wrap(v['A']['roll'] - v['B']['roll'])) for v in out['views'].values()); out['max_tilt_diff'] = d
assert d < .05, d
for k, g in BOARD.items(): assert abs(wrap(out['views'][k]['A']['roll'] - g)) < .35, k
json.dump(out, open('scene.json', 'w'), indent=1, ensure_ascii=False); print('max tilt difference A to B', d, '| close Moon', {k: (round(v['alt'], 1), round(v['roll'], 1), round(v['slat'], 1), round(v['slon'], 1), round(v['dist'])) for k, v in out['close'].items()})
f = lambda a, b: np.degrees(np.arccos(np.clip(np.dot(*[[np.cos(np.radians(x['slat']))*np.cos(np.radians(x['slon'])), np.cos(np.radians(x['slat']))*np.sin(np.radians(x['slon'])), np.sin(np.radians(x['slat']))] for x in (a, b)]), -1, 1)))
print('face change Perth to Johannesburg: close', f(out['close']['Perth'], out['close']['Johannesburg']), 'real', f(out['views']['Perth']['B'], out['views']['Johannesburg']['B']))
