"""Full-scale 3D DXF in km for AutoCAD. Origin: Earth's centre. X: longitude 0. Z: north. Every camera has a named UCS on the Moon
(X screen right, Y straight up at that site), so UCS > named > PLAN shows that camera's level view."""
import json, math, sys, numpy as np, ezdxf
from ezdxf.render import MeshBuilder
from sites import *
from cad_sheets import video_lm
S = json.load(open('scene.json')); doc = ezdxf.new('R2018', units=6, setup=False); doc.header['$INSUNITS'] = 7; ms = doc.modelspace()   # 7 = kilometres
for n, c in [('EARTH', 5), ('MOON', 30), ('SUN', 2), ('LUNAR_AXIS', 1), ('LANDMARKS', 4), ('LANDMARKS_VIDEO_126', 40), ('HORIZONS', 7), ('CAMERAS', 3), ('SIGHT_LINES', 8), ('MOON_2048UT_NORWAY', 30)]: doc.layers.add(n, color=c)
doc.layers.get('MOON_2048UT_NORWAY').off()
asc = lambda k: k.replace('é', 'e').replace(' ', '_').upper(); u = lambda v: v/np.linalg.norm(v)
def globe(c, r, axes, layer, n=48):
    mb = MeshBuilder(); v = [tuple(c + r*(np.array([math.cos(b)*math.cos(l), math.cos(b)*math.sin(l), math.sin(b)])@axes)) for b in np.linspace(-math.pi/2, math.pi/2, n//2 + 1) for l in np.linspace(0, 2*math.pi, n, endpoint=False)]
    mb.vertices = [ezdxf.math.Vec3(*q) for q in v]; mb.faces = [(j*n + i, j*n + (i + 1) % n, (j + 1)*n + (i + 1) % n, (j + 1)*n + i) for j in range(n//2) for i in range(n)]; mb.render_mesh(ms, dxfattribs={'layer': layer})
def ring(c, d, r, layer, num):
    a = u(np.cross(d, [0, 0, 1])); b = np.cross(d, a); p = [tuple(c + r*(a*math.cos(t) + b*math.sin(t))) for t in np.linspace(0, 2*math.pi, 49)[:-1]]
    ms.add_polyline3d(p, close=True, dxfattribs={'layer': layer}); ms.add_point(tuple(c), dxfattribs={'layer': layer})
RM = 1737.4
def moon(view, lay, landmarks, video):
    b = S['views'][view]['B']; G = np.array(b['earth_rot']); c = G@np.array(b['moon']); ax = np.array(b['moon_rot'])@G.T           # sky to ground axes
    globe(c, RM, ax, lay); ms.add_line(tuple(c - ax[2]*RM*1.3), tuple(c + ax[2]*RM*1.3), dxfattribs={'layer': 'LUNAR_AXIS' if lay == 'MOON' else lay}); ms.add_text('N', height=200, dxfattribs={'layer': 'LUNAR_AXIS' if lay == 'MOON' else lay}).set_placement(tuple(c + ax[2]*RM*1.35))
    for i, (q, (la, lo)) in enumerate(LM.items()):
        la, lo = np.radians([la, lo]); e = np.array([math.cos(la)*math.cos(lo), math.cos(la)*math.sin(lo), math.sin(la)])@ax; r = 250 if 'Cris' in q else 130; ring(c + e*RM*1.003, e, r, landmarks, i + 1)
        if video:
            t = math.radians(VIDEO_ERR); k = G@np.array(b['los']); w = e*math.cos(t) + np.cross(k, e)*math.sin(t) + k*(k@e)*(1 - math.cos(t)); ring(c + w*RM*1.003, w, r, video, i + 1)
    return c
globe(np.zeros(3), 6371, np.eye(3), 'EARTH'); moon('Réunion', 'MOON', 'LANDMARKS', 'LANDMARKS_VIDEO_126'); moon('Norway', 'MOON_2048UT_NORWAY', 'MOON_2048UT_NORWAY', None)
K = S['km']; G = np.array(S['views']['Réunion']['B']['earth_rot']); globe(G@(-np.array(K['earth'])), 695700, np.eye(3), 'SUN')
for k in SITES:
    b = S['views'][k]['B']; G = np.array(b['earth_rot']); cam, c, x, y = [G@np.array(b[q]) for q in ('cam', 'moon', 'right', 'up')]; lay = 'MOON_2048UT_NORWAY' if k == 'Norway' else None
    ms.add_point(tuple(cam), dxfattribs={'layer': 'CAMERAS'}); ms.add_text(asc(k), height=250, dxfattribs={'layer': 'CAMERAS'}).set_placement(tuple(cam*1.03))
    ms.add_line(tuple(cam), tuple(c), dxfattribs={'layer': lay or 'SIGHT_LINES'}); ms.add_line(tuple(c - x*RM*1.6), tuple(c + x*RM*1.6), dxfattribs={'layer': lay or 'HORIZONS'})
    doc.ucs.new('CAM_' + asc(k), dxfattribs={'origin': tuple(c), 'xaxis': tuple(x), 'yaxis': tuple(y)})
f = 'cad/eclipse_2018_full_scale_3D_km.dxf'; doc.saveas(f)
# read the file back and measure the tilt from the drawing alone
d = ezdxf.readfile(f); a = d.audit(); assert not a.errors, a.errors
for k in SITES:
    q = d.ucs.get('CAM_' + asc(k)).dxf; ln = [l for l in d.modelspace().query('LINE') if l.dxf.layer == ('MOON_2048UT_NORWAY' if k == 'Norway' else 'LUNAR_AXIS')]
    ln = min(ln, key=lambda l: abs((l.dxf.end - l.dxf.start).magnitude - RM*2.6)); n = ln.dxf.end - ln.dxf.start; t = math.degrees(math.atan2(n.dot(q.xaxis), n.dot(q.yaxis))); assert abs(wrap(t - BOARD[k])) < .35, (k, t); print(f'{k:13s} tilt measured in the 3D DXF {t:8.2f}')
