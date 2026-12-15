"""Build 2018_Lunar_Eclipse_Model_Rebuild.pdf from the model output, the 3D renders and the CAD sheets."""
import base64, io, json, math, re, subprocess, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
import model_geocentric as A
from sites import *
S, M, P = [json.load(open(f)) for f in ('scene.json', 'cad/measured.json', 'renders/pixels.json')]
slug = lambda k: k.replace('é', 'e').replace(' ', '_').replace(':', ''); V = S['views']
def b64(im, w=520):
    if isinstance(im, str): im = Image.open(im)
    im = im.convert('RGB')
    if im.width > w: im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=88); return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
def svg(f, c, wide):
    """A CADCraft SVG sheet in colours for white paper."""
    t = open(f).read()
    for a, b in [('#ffffff', '#30363d'), ('#e6e6e6', '#30363d'), ('#78e6ff', '#0a7ea4'), ('#ffd228', '#a86f00'), ('#8cdc8c', '#23752a'), ('#c87850', '#b4562b')]: t = t.replace(f'stroke="{a}"', f'stroke="{b}"')
    t = re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{float(m[1])*wide:.3f}"', t)
    return f'<figure><img style="border:1px solid #d3d7dc" src="data:image/svg+xml;base64,{base64.b64encode(t.encode()).decode()}"><figcaption>{c}</figcaption></figure>'
font = ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf', 34) if os.path.exists('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf') else ImageFont.load_default(34)
def ren(n):
    """A render with the local horizon line and the landmark numbers written on."""
    im = Image.open(f'renders/{n}.png').convert('RGB'); d = ImageDraw.Draw(im); px = P[n]; cx, cy = px['centre']; W = im.width; d.line([(0, cy), (W*.07, cy)], fill='white', width=5); d.line([(W*.93, cy), (W, cy)], fill='white', width=5)
    col = (255, 215, 60) if n[0] == 'V' else (255, 255, 255)
    for i, q in enumerate(LM, 1):
        x, y = px[q]; h = math.hypot(x - cx, y - cy); f = (h - 72)/h if h > 190 else 0; p = (cx + (x - cx)*f, cy + (y - cy)*f) if f else (x + 58, y); d.text(p, str(i), fill=col, font=font, anchor='mm', stroke_width=3, stroke_fill=(20, 10, 5))
    x, y = px['N']; x, y = cx + (x - cx)*1.02, cy + (y - cy)*1.02; d.text((min(max(x + (40 if x < W/2 else -40), 25), W - 25), min(max(y, 30), W - 30)), 'N', fill=(255, 70, 70), font=font, anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0)); return im
side = lambda a: f"{abs(a):.2f}° {'right' if a > 0 else 'left'}"
TS = lambda s: f'<a href="https://www.youtube.com/watch?v=QFUwfezotNo&t={s}s">[{s//60}:{s%60:02d}]</a>'
fig = lambda im, c, w=520: f'<figure><img src="{b64(im, w)}"><figcaption>{c}</figcaption></figure>'
g = A.TAB['2018-07-27T20:21:43.5Z']; E = dict(ra=(20 + 28/60 + 18.2/3600)*15, dec=-(18 + 58/60 + 10.6/3600), hp=53/60 + 59.7/3600)
hms = lambda x: (lambda h: f"{int(h)}h {int(h*60 % 60):02d}m {h*3600 % 60:05.2f}s")(x/15); dms = lambda x: ('−' if x < 0 else '') + f"{int(abs(x))}° {int(abs(x)*60 % 60):02d}′ {abs(x)*3600 % 60:05.2f}″"
erow = ''.join(f"<tr><td>{n}</td><td>{f(E[q])}</td><td>{f(g[q])}</td><td>{abs(E[q] - g[q])*3600:.2f}″</td></tr>" for n, q, f in [('Right ascension', 'ra', hms), ('Declination', 'dec', dms), ('Horizontal parallax', 'hp', dms)])
r = np.radians; al = A.TAB[T0]['ptolemy']; off = math.degrees(math.acos(math.sin(r(al['dec']))*math.sin(r(g['dec'])) + math.cos(r(al['dec']))*math.cos(r(g['dec']))*math.cos(r(al['ra'] - g['ra']))))
mrow = ''.join(f"<tr><td>{k}</td><td>{side(V[k]['A']['roll'])}</td><td>{side(V[k]['B']['roll'])}</td><td>{abs(wrap(V[k]['A']['roll'] - V[k]['B']['roll'])):.2f}°</td><td>{M['angles'][k]:.2f}°</td><td>{side(BOARD[k]).replace('0°', '°') if 0 else f'{abs(BOARD[k]):.1f}° ' + ('right' if BOARD[k] > 0 else 'left')}</td></tr>" for k in SITES)
pair = lambda ks: ''.join(f'<div class="col"><b>{k}</b><img src="{b64(ren("A_" + slug(k)), 330)}"><img src="{b64(ren("B_" + slug(k)), 330)}"></div>' for k in ks)
vid = [('Réunion', 'cad_21_50', 1310), ('Kazan', 'cad_42_05', 2525), ('Norway', 'cad_44_08', 2648), ('Hong Kong', 'cad_46_15', 2775)]; CR = {'cad_21_50': (60, 60, 620, 620), 'cad_42_05': (0, 40, 626, 666), 'cad_44_08': (0, 78, 343, 421), 'cad_46_15': (140, 0, 760, 620)}
vrow = ''.join(f'<tr><td><b>{k}</b><br>{TS(t)}</td><td><img src="{b64(Image.open(f"frames/{f}.png").crop(CR[f]), 330)}"></td><td><img src="{b64(ren("V_" + slug(k)), 330)}"></td><td><img src="{b64(ren("B_" + slug(k)), 330)}"></td></tr>' for k, f, t in vid)
foot = [('Santorini 20:01', 'santorini_2001', (630, 370, 320), 0.4), ('Perth 20:17', 'perth_2017', (624, 377, 320), 3.7), ('Johannesburg 20:50', 'joburg_2050', (678, 339, 320), 16.2)]
fcol = ''.join(f'<div class="col3"><b>{k} UTC</b><img src="{b64(Image.open(f"frames/{f}.png").crop((x - h, y - h, x + h, y + h)), 420)}"><img src="{b64(ren("B_" + slug(k)), 420)}"><span class="mut">Camera against model: {e}°</span></div>' for k, f, (x, y, h), e in foot)
C = S['close']; sub = lambda a: np.array([math.cos(r(a['slat']))*math.cos(r(a['slon'])), math.cos(r(a['slat']))*math.sin(r(a['slon'])), math.sin(r(a['slat']))]); face = lambda a, b: math.degrees(math.acos(min(1, sub(a) @ sub(b))))
cf, rf = face(C['Perth'], C['Johannesburg']), face(V['Perth']['A'], V['Johannesburg']['A']); nt = abs(wrap(V['Tokyo']['A']['roll'] - V['Houston']['A']['roll'])); nf = face(V['Tokyo']['A'], V['Houston']['A']); pj = abs(wrap(V['Perth']['A']['roll'] - V['Johannesburg']['A']['roll']))
html = f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>2018 Lunar Eclipse: Model Rebuild</title><style>
@page{{size:A4;margin:15mm 14mm}}body{{font:10.4pt/1.5 "Noto Sans","DejaVu Sans",sans-serif;color:#1b2026;margin:0}}h1{{font-size:21pt;line-height:1.15;margin:0 0 4px}}h2{{font-size:13.5pt;margin:20px 0 6px;break-after:avoid}}p{{margin:6px 0}}.mut,figcaption{{color:#5a6470;font-size:8.8pt}}a{{color:#a33a12;text-decoration:none}}
table{{border-collapse:collapse;width:100%;font-size:9.4pt;margin:8px 0}}th,td{{text-align:left;padding:5px 7px;border-bottom:1px solid #d3d7dc;vertical-align:top}}th{{color:#5a6470;font-weight:600}}tr,figure,.col,.col3,.key{{break-inside:avoid}}img{{width:100%;display:block;border-radius:3px}}figure{{margin:8px 0}}.key{{background:#f4f1ec;border-radius:5px;padding:8px 14px;margin:10px 0}}
.row{{display:flex;gap:6px;break-inside:avoid;margin:8px 0}}.col,.col3{{flex:1;font-size:8.8pt}}.col img,.col3 img{{margin-top:4px}}.pr{{width:80%;margin:5px 0}}.pr .mut{{font-size:7.6pt;line-height:1.35;margin:3px 0}}.vid td{{width:29%;padding:4px 7px}}.vid img{{width:86%}}.vid td:first-child{{width:13%}}ol,ul{{margin:6px 0;padding-left:20px}}.src p{{padding-left:20px;text-indent:-20px;font-size:9pt;margin:4px 0}}.new{{break-before:page}}</style>
<h1>2018 lunar eclipse: the model rebuilt two ways</h1><p class="mut">Total lunar eclipse of 27 July 2018, maximum 20:21:45 UTC. A test of the AutoCAD model in the video by Hillbilly EDU (2026).</p>
<div class="key"><p><b>Result.</b> The AutoCAD model in the video disagrees with the sky because its four landmarks are drawn about {VIDEO_ERR:.0f}° away from their places on the Moon. With the landmarks in their correct places, the model gives the same views as the "real world" panels in the video.</p>
<p><b>Two models were built.</b> One uses geocentric tables and angles only. The other uses heliocentric positions in kilometres. They give the same Moon at every site, to {S['max_tilt_diff']:.2f}° or better. The tilt of the Moon therefore does not test the distance, and it does not separate the two models.</p></div>

<h2>1. The geocentric tables</h2>
<p>Model A takes the Moon's direction and its horizontal parallax from geocentric tables. Both are angles. The Moon's place comes from the ELP 2000-82B series, which is a sum of circular terms on the Moon's mean motion. Espenak's published values for this eclipse check the result.</p>
<table><tr><th>Moon at greatest eclipse, 20:21:43.5 UT</th><th>Espenak, published</th><th>Model A</th><th>Difference</th></tr>{erow}</table>
<p>Ptolemy's original lunar model, with no added terms, puts the Moon {off:.1f}° from this place. The added circular terms remove that error.</p>
<p><b>Model A, geocentric.</b> The observer is at the centre of a level sky dome. The Moon stands at its table direction. The parallax angle is applied at the observer's eye. No distance is used.</p>
<p><b>Model B, heliocentric, distance scaled.</b> The Sun is at the origin. Earth is {S['km']['sun_earth']:,.0f} km from it. The Moon is {S['km']['earth_moon']:,.0f} km from Earth. All positions are vectors in kilometres from JPL DE421.</p>
<div class="row"><div class="col" style="flex:1">{svg('cad/scale_far.svg', 'Model B at true scale in CADCraft, Sun to Earth, km.', 1.6)}</div><div class="col" style="flex:1">{svg('cad/scale_near.svg', 'The same drawing at the Earth and Moon, km.', 1.6)}</div></div>

<h2 class="new">2. Both models, seven cameras</h2>
<p>Top row: Model A, geocentric. Bottom row: Model B, heliocentric. Every camera is level with its local horizon (white marks). Red N is lunar north. 1 Mare Crisium, 2 Tycho, 3 Copernicus, 4 Plato. The rings are placed by coordinates and fall on the real features of the NASA lunar map.</p>
<div class="row pr">{pair(list(SITES)[:4])}</div><div class="row pr">{pair(list(SITES)[4:])}<div class="col"><b>Camera sites</b><img src="{b64('renders/earth_cameras.png', 330)}"><p class="mut">Each red bar is the local "straight up" at one camera. The bars point in different directions. That difference is the tilt.</p></div></div>
<table><tr><th>Site</th><th>Lunar north, Model A</th><th>Lunar north, Model B</th><th>A to B</th><th>Angle measured by CADCraft</th><th>Video's "real world" panel</th></tr>{mrow}</table>
<p class="mut">Norway is at 20:48:39 UTC, as in the video. All other sites are at 20:21:45 UTC. Left and right are measured from straight up.</p>

<h2 class="new">3. The video's drawing, reproduced</h2>
<p>The third column takes the correct model and turns only the landmark layer by {VIDEO_ERR:.0f}° clockwise, as seen from Réunion. Nothing else changes. This one turn reproduces the AutoCAD picture in all four views.</p>
<table class="vid"><tr><th>View</th><th>AutoCAD, from the video</th><th>Rebuilt with the layer turned {VIDEO_ERR:.0f}°</th><th>Rebuilt, landmarks in place</th></tr>{vrow}</table>
<p>The turn was measured on 16 landmark positions in these four frames: mean {VIDEO_ERR:.1f}°, standard deviation 2.9°. The red lunar axis in the AutoCAD drawing is correct to within 4°. Tycho is a southern crater, but the drawing puts it on the side of the red N.</p>

<h2 class="new">4. The views drafted and measured in CAD</h2>
{fig('cad/cadcraft_window.png', 'The sheets open in CADCraft 0.21.0. Upper row: landmarks in place. Lower row: the landmark layer of the video. The program measures the green angles from straight up to lunar north.', 1500)}
{svg('cad/camera_views.svg', 'All seven camera views, drawn from Model A. Blue: landmarks in place. Yellow: the landmark layer of the video. Green: angle measured by CADCraft.', 1.5)}

<h2 class="new">5. The model against the live footage</h2>
<p>Top: frames from the timeanddate.com livestream. Bottom: the model at the same minute, with a level camera.</p><div class="row">{fcol}</div>
<p>Santorini and Perth match the model to within 4°. The Johannesburg camera was not level with the horizon: its picture kept the same angle for 101 minutes while the computed tilt changed by 5.5°. All three cameras show the same face of the Moon.</p>

<h2 class="new">6. The statements, tested</h2>
<table><tr><th style="width:34%">Statement</th><th>Test in the rebuilt model</th><th style="width:15%">Result</th></tr>
<tr><td>"There's no mistake being made here." {TS(2476)}</td><td>One turn of the landmark layer, {VIDEO_ERR:.0f}°, accounts for the mismatch in every view.</td><td><b>False</b></td></tr>
<tr><td>"They should all match this. They should not rotate." {TS(1867)}</td><td>Each camera is level with its own horizon. Perth and Johannesburg have different verticals, so lunar north differs by {pj:.1f}° between them. Both models give this.</td><td><b>False</b></td></tr>
<tr><td>"[It] violates the law of parallax, proving the moon can't be a quarter million miles away" {TS(2080)}</td><td>Parallax changes the visible face, not the tilt. The face changes by {rf:.1f}° from Perth to Johannesburg. Model A has no distance in it and gives the same tilt.</td><td><b>Does not follow</b></td></tr>
<tr><td>"prove the moon is much closer than what they tell us" {TS(1716)}</td><td>With the Moon 5,000 km above the ground, Perth and Johannesburg see faces {cf:.0f}° apart on the ball, and about 80° apart over flat ground. The footage shows one face, to within about 4°.</td><td><b>False</b></td></tr>
<tr><td>Tokyo to Houston "shows very little movement" {TS(2102)}</td><td>NASA's picture is drawn with north up at both sites. Its face change is {nf:.1f}°, which is small. With level cameras the same two sites show a tilt difference of {nt:.0f}°.</td><td><b>No conflict</b></td></tr>
<tr><td>"the math works with a small deviation" {TS(3081)}</td><td>The directions and tilts in the video's own panels agree with both models.</td><td><b>Correct</b></td></tr></table>
<div class="row"><div class="col"><b>Perth, Moon at 5,000 km</b><img src="{b64(ren('C_Perth'), 330)}"></div><div class="col"><b>Johannesburg, Moon at 5,000 km</b><img src="{b64(ren('C_Johannesburg'), 330)}"></div><div class="col"><b>Tokyo, 7 March 2023</b><img src="{b64(ren('B_Tokyo'), 330)}"></div><div class="col"><b>Houston, same minute</b><img src="{b64(ren('B_Houston'), 330)}"></div></div>

<h2>7. Check it in AutoCAD</h2>
<p>The file <i>eclipse_2018_full_scale_3D_km.dxf</i> is the full-scale 3D model in kilometres, with Earth's centre at the origin.</p>
<ol><li>Open the file in AutoCAD.</li><li>Restore a named UCS, for example CAM_KAZAN. Then use PLAN, Current UCS. This gives the level view from that camera.</li><li>Read the landmarks on layer LANDMARKS. They are in the correct places.</li><li>Turn on only LANDMARKS_VIDEO_126. This shows the arrangement in the video.</li><li>For Norway, turn on layer MOON_2048UT_NORWAY.</li></ol>

<h2 class="new">Method</h2>
<ul><li>Model A: topocentric place, parallactic angle, lunar axis and libration from Meeus (1998), chapters 14, 40 and 53.</li><li>Model B: Sun-centred vectors from DE421, WGS84 sites, and the DE421 lunar orientation frame, with light time.</li><li>3D scenes: Blender 5.3. The tilts measured from the rendered pixels agree with the calculation to 0.1° or better.</li><li>Drafting and angle measurement: CADCraft 0.21.0. The 3D DXF was read back, and its tilts agree with the video's panels to 0.3° or better.</li><li>The angles in the video's AutoCAD drawing were measured on video frames. The DWG file was not used.</li></ul>
<h2>Sources</h2><div class="src">
<p>Chapront, J., Chapront-Touzé, M., & Francou, G. (2002). A new determination of lunar orbital parameters, precession constant and tidal acceleration from LLR measurements. <i>Astronomy & Astrophysics, 387</i>, 700-709.</p>
<p>Chapront-Touzé, M., & Chapront, J. (1983). The lunar ephemeris ELP 2000. <i>Astronomy and Astrophysics, 124</i>, 50-62.</p>
<p>Espenak, F. (2009). <i>Total lunar eclipse of 2018 Jul 27</i> [Figure]. NASA Goddard Space Flight Center. https://eclipse.gsfc.nasa.gov/LEplot/LEplot2001/LE2018Jul27T.pdf</p>
<p>Folkner, W. M., Williams, J. G., & Boggs, D. H. (2009). The planetary and lunar ephemeris DE 421. <i>IPN Progress Report, 42-178</i>, 1-34.</p>
<p>Hillbilly EDU. (2026, December 3). <i>Autocad model of 2018 eclipse proves ball earth math wrong</i> [Video]. YouTube. https://www.youtube.com/watch?v=QFUwfezotNo</p>
<p>Meeus, J. (1998). <i>Astronomical algorithms</i> (2nd ed.). Willmann-Bell.</p>
<p>Rhodes, B. (2019). <i>Skyfield: High precision research-grade positions for planets and Earth satellites generator</i>. Astrophysics Source Code Library, ascl:1907.024.</p>
<p>timeanddate.com. (2018, July 27). <i>Total lunar eclipse livestream</i> [Video]. YouTube. https://www.youtube.com/watch?v=wZMR930hDSQ</p>
<p>Wright, E., & Petro, N. (2019). <i>CGI Moon Kit</i>. NASA Scientific Visualization Studio. https://svs.gsfc.nasa.gov/4720</p></div></html>'''
assert '—' not in html
open('/tmp/rebuild.html' if 0 else 'rebuild.tmp.html', 'w').write(html)
subprocess.run(['chromium', '--headless', '--disable-gpu', '--no-pdf-header-footer', '--print-to-pdf=2018_Lunar_Eclipse_Model_Rebuild.pdf', 'file://' + os.path.abspath('rebuild.tmp.html')], check=True, capture_output=True); os.remove('rebuild.tmp.html')
print('offset Almagest', off, 'close', cf, 'real', rf, 'NASA', nt, nf, 'PJ', pj)
