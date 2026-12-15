"""Model B. Heliocentric, distance scaled: Sun at the origin, every position a vector in km. JPL DE421 and the DE421 lunar frame."""
import os, numpy as np
from pathlib import Path
from skyfield.api import load, load_file, wgs84, PlanetaryConstants
from sites import *
K = Path(__file__).parent / 'kernels'
eph = load_file(os.environ.get('SPK', str(K / 'de421.bsp'))); ts = load.timescale(builtin=True)
pc = PlanetaryConstants()
pc.read_text(open(K/'moon_080317.tf', 'rb')); pc.read_text(open(K/'pck00008.tpc', 'rb')); pc.read_binary(open(K/'moon_pa_de421_1900-2050.bpc', 'rb'))
FR = pc.build_frame_named('MOON_ME_DE421')
SUN, EARTH, MOON = eph['sun'], eph['earth'], eph['moon']
u = lambda v: v/np.linalg.norm(v); CKMS = 299792.458
def when(t): return ts.utc(*map(int, t[:10].split('-')), *map(int, t[11:19].split(':')))

def scene(t):
    """Sun-centred positions of Earth and Moon, km, with the light time Moon to Earth."""
    tt = when(t); S = SUN.at(tt).position.km; E = EARTH.at(tt).position.km - S
    tau = 0
    for _ in range(4):
        M = MOON.at(ts.tdb_jd(tt.tdb - tau/86400)).position.km - S; tau = np.linalg.norm(M - E)/CKMS
    return tt, E, M

def view(lat, lon, t, moon_km=None):
    """moon_km: put the Moon's centre at this distance from Earth's centre on the same line; None keeps the real one."""
    tt, E, M = scene(t); g = wgs84.latlon(lat, lon)
    if moon_km: M = E + u(M - E)*moon_km
    cam = E + g.at(tt).position.km; n, e, up = g.rotation_at(tt)
    d = M - cam; los = u(d); sy = u(up - (up@los)*los); sx = np.cross(los, sy)
    L = FR.rotation_at(tt); pole, sub = L[2], L@(-los); lm = {}
    for k, (la, lo) in LM.items():
        la, lo = np.radians([la, lo]); v = L.T@np.array([np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)]); lm[k] = (float(v@sx), float(v@sy))
    return dict(alt=np.degrees(np.arcsin(los@up)), az=np.degrees(np.arctan2(los@e, los@n)) % 360, roll=np.degrees(np.arctan2(pole@sx, pole@sy)),
                slat=np.degrees(np.arcsin(sub[2])), slon=np.degrees(np.arctan2(sub[1], sub[0])), lm=lm, dist=np.linalg.norm(d), sub=sub, cam=cam, sx=sx, sy=sy, los=los)

if __name__ == '__main__':
    tt, E, M = scene(T0); print('Sun to Earth %.0f km, Sun to Moon %.0f km, Earth to Moon %.0f km' % (np.linalg.norm(E), np.linalg.norm(M), np.linalg.norm(M-E)))
    for k, v in {**SITES, **FOOTAGE, **NASA23}.items():
        a = view(*v); print(f"{k:20s} az {a['az']:7.2f} alt {a['alt']:6.2f} tilt {a['roll']:8.2f} face {a['slat']:6.2f} {a['slon']:6.2f}")
