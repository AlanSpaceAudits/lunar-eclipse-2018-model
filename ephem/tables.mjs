// Geocentric Moon for each instant, angles only: RA, Dec, horizontal parallax, ecliptic place, sidereal angle.
import * as elp from './ephem/moonELP.js';
import * as full from './ephem/moonFull.js';
import * as ptol from './ephem/ptolemy.js';
import { greenwichSiderealDeg, julianDay, meanObliquityDeg, moonNodeOmegaDeg } from './ephem/common.js';
const D = 180 / Math.PI, out = {};
for (const iso of process.argv.slice(2)) {
  const d = new Date(iso), dT = iso.startsWith('2018') ? 71 : 69.2, T = (julianDay(d) + dT / 86400 - 2451545) / 36525;
  const om = moonNodeOmegaDeg(T), e = elp.moonEquatorial(d, dT), ec = elp.moonEclipticOfDate(d, dT), p = ptol.bodyGeocentric('moon', d);
  out[iso] = { ra: e.ra * D, dec: e.dec * D, hp: Math.asin(full.moonEclipticOfDate(d, dT).sinHP) * D, lon: ec.lon * D, lat: ec.lat * D,
    gst: greenwichSiderealDeg(d), eps: meanObliquityDeg(T) + 9.2 / 3600 * Math.cos(om / D), dpsi: -17.2 / 3600 * Math.sin(om / D), node: om, T,
    ptolemy: { ra: p.ra * D, dec: p.dec * D } };
}
console.log(JSON.stringify(out, null, 1));
