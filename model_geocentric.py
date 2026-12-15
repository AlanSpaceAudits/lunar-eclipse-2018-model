"""Model A. Geocentric tables only: angles in, angles out. No distance is used anywhere.
Moon place: geocentric_tables.json. Parallax shift, parallactic angle: Meeus ch. 14, 40. Lunar axis and face: Meeus ch. 53."""
import json, numpy as np
from pathlib import Path
from sites import *
TAB = json.loads((Path(__file__).parent / 'geocentric_tables.json').read_text())
s, c = np.sin, np.cos; R, D = np.radians, np.degrees
I = R(1.54242)                                   # inclination of the lunar equator

def view(lat, lon, t, ptolemy=False):
    q = TAB[t]; src = q['ptolemy'] if ptolemy else q
    ra, dec, hp, phi, eps = R([src['ra'], src['dec'], q['hp'], lat, q['eps']])
    H = R(q['gst'] + lon) - ra; sp = s(hp)
    dra = np.arctan2(-c(phi)*sp*s(H), c(dec) - c(phi)*sp*c(H))                 # horizontal parallax, applied at the eye
    dec2 = np.arctan2((s(dec) - s(phi)*sp)*c(dra), c(dec) - c(phi)*sp*c(H))
    ra2, H2 = ra + dra, H - dra
    alt = np.arcsin(s(phi)*s(dec2) + c(phi)*c(dec2)*c(H2))
    az = np.arctan2(-s(H2)*c(dec2), s(dec2)*c(phi) - c(dec2)*c(H2)*s(phi))
    par = np.arctan2(s(H2), np.tan(phi)*c(dec2) - s(dec2)*c(H2))              # celestial north to the zenith
    lam = np.arctan2(s(ra2)*c(eps) + np.tan(dec2)*s(eps), c(ra2))
    beta = np.arcsin(s(dec2)*c(eps) - c(dec2)*s(eps)*s(ra2))
    T, node, dpsi = q['T'], R(q['node']), R(q['dpsi'])
    F = R(93.2720950 + 483202.0175233*T - 0.0036539*T*T)
    W = lam - dpsi - node
    A = np.arctan2(s(W)*c(beta)*c(I) - s(beta)*s(I), c(W)*c(beta))
    l = R(wrap(D(A - F))); b = np.arcsin(-s(W)*c(beta)*s(I) - s(beta)*c(I))
    V = node + dpsi
    X, Y = s(I)*s(V), s(I)*c(V)*c(eps) - c(I)*s(eps)
    w = np.arctan2(X, Y)
    P = np.arcsin(np.hypot(X, Y)*c(ra2 - w)/c(b))                             # lunar axis from celestial north
    return dict(alt=D(alt), az=D(az) % 360, roll=wrap(D(par - P)), slat=D(b), slon=D(l), lm=disc(b, l, par - P))

def disc(b, l, roll):
    """Landmark places on the unit disc, screen right and up."""
    out = {}
    for k, (la, lo) in LM.items():
        la, lo = R([la, lo]); x = c(la)*s(lo - l); y = s(la)*c(b) - c(la)*s(b)*c(lo - l)
        out[k] = (float(x*c(roll) + y*s(roll)), float(y*c(roll) - x*s(roll)))
    return out

if __name__ == '__main__':
    for k, v in {**SITES, **FOOTAGE, **NASA23}.items():
        a = view(*v); print(f"{k:20s} az {a['az']:7.2f} alt {a['alt']:6.2f} tilt {a['roll']:8.2f} face {a['slat']:6.2f} {a['slon']:6.2f}  raw Almagest tilt {view(*v, ptolemy=True)['roll']:8.2f}")
