"""Draft the camera views in CADCraft from the geocentric model, let CADCraft measure the angles, and save DXF, DWG and PNG."""
import json, math, subprocess, sys
import numpy as np
from sites import *
S = json.load(open('scene.json')); RAD = 100
r3 = lambda v: [round(x, 6) for x in v]
def video_lm(k):
    """Where the video's landmark layer (turned clockwise about the Réunion line of sight, then fixed to the Moon) falls in camera k."""
    r, v = S['views']['Réunion']['B'], S['views'][k]['B']; ax, t = np.array(r['los']), math.radians(VIDEO_ERR); M0, M = np.array(r['moon_rot']), np.array(v['moon_rot']); out = {}
    for q, (la, lo) in LM.items():
        la, lo = np.radians([la, lo]); e = M0.T@np.array([np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)])
        e = e*math.cos(t) + np.cross(ax, e)*math.sin(t) + ax*(ax@e)*(1 - math.cos(t)); e = M.T@(M0@e); out[q] = (float(e@v['right']), float(e@v['up']))
    return out
def circ_proj(lm, name):
    """Landmark ring on the disc as centre, major axis vector, ratio."""
    x, y = [q*RAD for q in lm[name]]
    r = RAD*(.145 if 'Cris' in name else .075); rho = min(math.hypot(x, y)/RAD, .999); h = math.hypot(x, y) or 1
    return (x, y), (-y/h*r, x/h*r), max(math.sqrt(1 - rho*rho), .08)
def run(cmds, *save):
    a = ['cadcraft-cli', 'run', '--metric']
    for c, p in cmds: a += ['--cmd', f'{c} {json.dumps(p, ensure_ascii=False)}']
    for s in save: a += ['--save' if s.endswith(('dxf', 'dwg')) else '--export', s]
    q = subprocess.run(a, capture_output=True, text=True)
    if q.returncode: sys.exit(q.stderr[-1500:] + q.stdout[-500:])
    return [json.loads(l) for l in q.stdout.splitlines() if l.startswith('{')], q.stderr
LAYERS = [('MOON', '200,120,80'), ('HORIZON', '255,255,255'), ('LUNAR_AXIS', '255,40,40'), ('LANDMARKS', '120,230,255'), ('LANDMARKS_VIDEO', '255,210,40'), ('DIM', '140,220,140'), ('TEXT', '230,230,230')]
def view(cmds, ox, oy, k, video):
    a = S['views'][k]['A']; P = lambda x, y: r3((ox + x, oy + y)); lm = video_lm(k) if video else a['lm']; L = lambda n: cmds.append(('layer.current', {'name': n})); ro = math.radians(a['roll']); n = (math.sin(ro), math.cos(ro))
    L('MOON'); cmds.append(('circle', {'center': P(0, 0), 'radius': RAD}))
    L('HORIZON'); cmds.append(('line', {'points': [P(-135, 0), P(135, 0)]})); cmds.append(('line', {'points': [P(0, 0), P(0, 135)]}))
    L('LUNAR_AXIS'); cmds.append(('line', {'points': [P(-n[0]*128, -n[1]*128), P(n[0]*128, n[1]*128)]})); cmds.append(('text', {'at': P(n[0]*142, n[1]*142), 'text': 'N', 'height': 14, 'justify': 'MC'}))
    L('LANDMARKS_VIDEO' if video else 'LANDMARKS')
    for i, q in enumerate(LM, 1):
        c, mj, ratio = circ_proj(lm, q); cmds.append(('ellipse', {'center': P(*c), 'major': r3(mj), 'ratio': round(ratio, 5)}))
        h = math.hypot(*c); f = (h - 20)/h if h > 60 else None; at = (c[0]*f, c[1]*f) if f else (c[0] + 17, c[1]); cmds.append(('text', {'at': P(*at), 'text': str(i), 'height': 11, 'justify': 'MC'}))
    if not video:
        L('DIM'); m = math.radians(a['roll']/2); big = abs(a['roll']) > 45; cmds.append(('dimangular', {'vertex': P(0, 0), 'p1': P(0, 120), 'p2': P(n[0]*120, n[1]*120), 'at': P(math.sin(m)*(30 if big else 120), math.cos(m)*(30 if big else 120))}))
        tp = P(math.copysign(78, a['roll']), 124); cmds.append(('properties.set', {'handles': ['{last}'], 'textPositionX': tp[0], 'textPositionY': tp[1], 'textRotation': 0}))
    L('TEXT'); cmds.append(('text', {'at': P(0, -165), 'text': k + (' (video layer)' if video else ''), 'height': 17, 'justify': 'MC'}))
base = [('layer.new', {'name': n, 'color': c}) for n, c in LAYERS]
ang = ('dimstyle', {'name': 'ANG', 'current': True, 'DIMTXT': 9, 'DIMASZ': 8, 'DIMADEC': 2, 'DIMEXE': 2, 'DIMEXO': 2, 'DIMGAP': 3})
def measured(path):
    q = subprocess.run(['cadcraft-cli', 'run', path, '--cmd', 'drawing.inspect {"entities":true,"limit":900}'], capture_output=True, text=True).stdout
    return [e['geometry'] for l in q.splitlines() if l.startswith('{') for e in json.loads(l).get('entities', []) if 'measurement' in e.get('geometry', {})]
if __name__ == '__main__':
    cmds = base + [ang]
    for i, k in enumerate(SITES): view(cmds, i*330, 0, k, False); view(cmds, i*330, -390, k, True)
    run(cmds, 'cad/camera_views.dxf')
    m = {k: round(math.degrees(g['measurement']), 2) for k, g in zip(SITES, measured('cad/camera_views.dxf'))}
    for k in SITES: assert abs(m[k] - abs(S['views'][k]['A']['roll'])) < .02, (k, m[k])
    subprocess.run(['cadcraft-cli', 'convert', 'cad/camera_views.dxf', 'cad/camera_views.svg', '--window=-180,-590,2160,180'], check=True, capture_output=True)
    # true scale, km: Sun at the origin, Earth and Moon where the heliocentric vectors put them
    K = S['km']; E, M = np.array(K['earth']), np.array(K['moon']); ex = E/K['sun_earth']; off = M - E; ox = off@ex; oy = float(np.linalg.norm(off - ox*ex)); SE = K['sun_earth']; mx, my = SE + ox, oy
    L = lambda n: ('layer.current', {'name': n}); near = {'DIMTXT': 9000, 'DIMASZ': 7000, 'DIMEXE': 3000, 'DIMEXO': 3000, 'DIMGAP': 2500, 'DIMDEC': 0}; far = {q: v*370 if q != 'DIMDEC' else 0 for q, v in near.items()}
    c = base + [L('MOON'), ('circle', {'center': [0, 0], 'radius': 695700}), ('circle', {'center': [SE, 0], 'radius': 6371}), ('circle', {'center': [mx, my], 'radius': 1737.4}), L('HORIZON'), ('line', {'points': [[0, 0], [SE, 0]]}), ('line', {'points': [[SE, 0], [mx, my]]}),
        L('DIM'), ('dimstyle', {'name': 'NEAR', 'current': True, **near}), ('dimlinear', {'p1': [SE, 0], 'p2': [mx, my], 'at': [SE, 45000], 'rotation': math.degrees(math.atan2(my, ox))}), ('dimstyle', {'name': 'FAR', 'current': True, **far}), ('dimlinear', {'p1': [0, 0], 'p2': [SE, 0], 'at': [SE/2, 1.5e7], 'rotation': 0}),
        L('TEXT'), ('text', {'at': [SE, -30000], 'text': 'Earth', 'height': 11000, 'justify': 'MC'}), ('text', {'at': [mx, -30000], 'text': 'Moon', 'height': 11000, 'justify': 'MC'}), ('text', {'at': [0, -1.2e7], 'text': 'Sun', 'height': 4.5e6, 'justify': 'MC'}), ('text', {'at': [SE, -1.2e7], 'text': 'Earth and Moon', 'height': 4.5e6, 'justify': 'MC'})]
    run(c, 'cad/heliocentric_true_scale_km.dxf')
    for n, w in [('far', f'{-2e7},{-3e7},{1.85e8},{4e7}'), ('near', f'{SE-60000},-50000,{SE+470000},80000')]:
        subprocess.run(['cadcraft-cli', 'convert', 'cad/heliocentric_true_scale_km.dxf', f'cad/scale_{n}.svg', f'--window={w}'], check=True, capture_output=True)
    d = [round(g['measurement'], 1) for g in measured('cad/heliocentric_true_scale_km.dxf')]; json.dump(dict(angles=m, km=d), open('cad/measured.json', 'w'), indent=1, ensure_ascii=False); print(m, d)
