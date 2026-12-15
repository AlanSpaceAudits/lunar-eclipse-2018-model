"""Build the report. Run: PYTHONPATH=. <venv python> build.py"""
import sys,base64,io,os
sys.argv=['b','kernels']
from calc import *
from PIL import Image,ImageDraw,ImageFont
sites['Santorini']=(36.39,25.46)
def b64(im,q=86):
    b=io.BytesIO(); im.convert('RGB').save(b,'JPEG',quality=q); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
font=ImageFont.truetype(next(p for p in ['/usr/share/fonts/TTF/DejaVuSans.ttf','/usr/share/fonts/noto/NotoSans-Regular.ttf'] if os.path.exists(p)),21)
def overlay(f,c,site,t):
    im=Image.open(f'frames/{f}.png').convert('RGB'); x,y,r=c; k=600/(2.16*r)
    im=im.crop((int(x-1.08*r),int(y-1.08*r),int(x+1.08*r),int(y+1.08*r))).resize((600,600),Image.LANCZOS)
    im=im.point(lambda v:min(255,int((v/255)**.6*255))); d=ImageDraw.Draw(im); o=obs(*sites[site],ts.utc(2018,7,27,*t))
    for n,(a,b) in o['lm'].items():
        X,Y=300+a*r*k,300-b*r*k; d.ellipse((X-24,Y-24,X+24,Y+24),outline='#5fe3ff',width=3); d.text((X-30 if X<480 else X-80,Y+26),n,fill='#fff',font=font,stroke_width=3,stroke_fill='#000')
    return b64(im)
TS=lambda s,label=None:f'<a class="ts" href="https://www.youtube.com/watch?v=QFUwfezotNo&t={s}s">{label or f"{s//60}:{s%60:02d}"}</a>'
TD=lambda s,l:f'<a class="ts" href="https://www.youtube.com/watch?v=wZMR930hDSQ&t={s}s">{l}</a>'
board={'Reunion':-149.1,'Al Sadeem':13.4,'Perth':131.8,'Johannesburg':-95.3,'Kazan':11.3,'Hong Kong':72.0,'Norway':1.3}
side=lambda v:f"{abs(v):.1f}° {'left' if v<0 else 'right'}"
rows=''
for k,b in board.items():
    r=obs(*sites[k],tm(k)); i=obs(*sites[k],tm(k),1e6); assert abs(wrap(r['roll']-b))<.35
    rows+=f"<tr><td>{k.replace('Reunion','Réunion')}</td><td>{side(b)}</td><td>{side(r['roll'])}</td><td>{abs(wrap(r['roll']-b)):.1f}°</td><td>{side(i['roll'])}</td></tr>"
import itertools
R={k:obs(*sites[k],tm(k)) for k in board}; mx=max(face(R[a],R[b]) for a,b in itertools.combinations(R,2))
meas=[('Santorini',(19,35,0),51.8,7445),('Santorini',(20,1,27),55.3,9028),('Santorini',(20,41,27),63.6,11428),('Perth',(20,17,26),-154.3,9988),('Johannesburg',(19,9,27),-43.5,5908),('Johannesburg',(20,50,27),-44.6,11968)]
frow=''
for n,t,m,s in meas:
    q=obs(*sites[n],ts.utc(2018,7,27,*t))['lm']['Crisium']; c=float(np.degrees(np.arctan2(*q)))
    frow+=f"<tr><td>{n}</td><td>{TD(s,'%02d:%02d:%02d'%t)}</td><td>{side(m)}</td><td>{side(c)}</td><td>{abs(wrap(m-c)):.1f}°</td></tr>"
cad=[('Réunion','21_50',-145.8,-149.4,(127.8,128.9,129.4,128.5),1310),('Kazan','42_05',11.1,11.3,(124.4,124.6,128.5,125.9),2525),('Norway','44_08',-1.2,1.3,(119.4,128.6,127.8,120.2),2648),('Hong Kong','46_15',71.9,72.0,(123.9,125.6,127.9,124.8),2775)]
crow=''.join(f"<tr><td>{n}</td><td>{TS(s)}</td><td>{side(a)}</td><td>{side(b)}</td>"+''.join(f'<td>{e:.0f}°</td>' for e in er)+'</tr>' for n,_,a,b,er,s in cad)
cim=''.join(f'<figure><img alt="AutoCAD Moon, {n} view" src="{b64(Image.open(f"frames/cad_{f}.png"))}"><figcaption>{n}, {TS(s)}. Red N = lunar north. 2 = Tycho.</figcaption></figure>' for n,f,_,_,_,s in cad)
oim=''.join(f'<figure><img alt="{n} livestream frame with computed landmark circles" src="{overlay(f,c,n,t)}"><figcaption>{n} {t[0]}:{t[1]:02d} UTC. {cap}</figcaption></figure>' for n,f,c,t,cap in [
 ('Santorini','santorini_2001',(630.25,370.18,286.57),(20,1,27),'Circles are computed, not fitted.'),
 ('Perth','perth_2017',(624.06,376.95,275.97),(20,17,26),'Circles are computed, not fitted.'),
 ('Johannesburg','joburg_2050',(678.14,339.18,256.68),(20,50,27),'Camera not levelled: the frame sits 16° off the horizon.')])
t2=ts.utc(2023,3,7,10); A,B=obs(35.68,139.69,t2),obs(29.76,-95.37,t2)
html=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>2018 Lunar Eclipse AutoCAD Video: Claim Check</title>
<style>:root{{--bg:#f7f7f5;--ink:#1d2127;--mut:#5b6470;--line:#d5d8dc;--acc:#a33a12;--card:#fff}}@media(prefers-color-scheme:dark){{:root{{--bg:#14171b;--ink:#e6e8eb;--mut:#9aa4b0;--line:#313740;--acc:#ff9868;--card:#1c2026}}}}
body{{background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,sans-serif;margin:0}}main{{max-width:980px;margin:auto;padding:40px 20px 80px}}h1{{font-size:2rem;line-height:1.2;margin:0 0 8px}}h2{{margin:48px 0 10px;font-size:1.35rem}}p{{max-width:72ch}}.mut,figcaption{{color:var(--mut);font-size:.9rem}}a{{color:var(--acc)}}.ts{{font-variant-numeric:tabular-nums;white-space:nowrap}}
.wrap{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:.94rem;font-variant-numeric:tabular-nums}}th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}}th{{color:var(--mut);font-weight:600}}
.key{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px 22px;margin:24px 0}}.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0}}figure{{margin:0}}img{{width:100%;border-radius:6px;display:block}}blockquote{{margin:14px 0;padding-left:16px;border-left:3px solid var(--acc);max-width:70ch}}.v{{font-weight:700;white-space:nowrap}}</style><main>
<h1>2018 lunar eclipse AutoCAD video: claim check</h1>
<p class="mut">Video: Hillbilly EDU (2026, December 3). <a href="https://www.youtube.com/watch?v=QFUwfezotNo">Autocad model of 2018 eclipse proves ball earth math wrong</a>. Eclipse: 27 July 2018, maximum at 20:21:45 UTC.</p>
<div class="key"><p><b>The central claim is false.</b> The mismatch comes from the drawing. The four landmarks on the AutoCAD Moon are placed about 126° away from their correct position around the disc. The error has the same size in every view, including the Réunion base view. Turn the landmarks back by that one angle and the AutoCAD model agrees with the "real world" panels.</p>
<p>The second argument, that a Moon 400,000 km away cannot show different tilts to different observers, is also false. The tilt comes from the direction of each observer's local vertical. It does not depend on the Moon's distance.</p></div>

<h2>1. The landmarks are drawn in the wrong place</h2>
<blockquote>"Mare Crisium and Tycho completely flipped around. Not even close." {TS(2333)}</blockquote>
<p>The drawing contains its own check. The red N marks the lunar north pole. Tycho lies at 43° south on the Moon and Plato at 52° north. In every AutoCAD view, Tycho (2) is in the half of the disc next to the red N, and Plato (4) is in the opposite half.</p>
<div class="g">{cim}</div>
<p>The last four columns show how far each drawn landmark is turned clockwise from its computed position. The red axis itself is correct to within 4°.</p>
<div class="wrap"><table><tr><th>View</th><th>Video</th><th>Red N in drawing</th><th>Computed N</th><th>Crisium</th><th>Tycho</th><th>Copernicus</th><th>Plato</th></tr>{crow}</table></div>
<p>Mean error: 126.0°. Standard deviation: 2.9° over 16 measurements. A wrong lunar distance cannot turn all four landmarks by the same angle in all four views. A wrongly rotated landmark layer does.</p>
<p>The video describes a manual rotation of the Moon image: "I decided for the least amount of confusion to invert the image" {TS(938)} and "That's why I've orientated the moon 180°" {TS(959)}. The frames do not show which step produced the 126° error. The DWG file can show it.</p>
<p>The Réunion view is described as "our base camera that everything is aligned to" {TS(1086)}. That view already disagrees with the Réunion panel by the same angle, so the error was present before any change of location.</p>

<h2>2. The "real world" panels are the globe prediction</h2>
<img alt="Results board from the video with seven Moon panels" src="{b64(Image.open('frames/board.png').crop((96,60,1824,940)))}"><p class="mut">Results board, {TS(2985)}. Each panel prints its lunar north angle.</p>
<p>The seven panels are renders titled "One locked moon, seven cameras". An independent calculation with a JPL ephemeris, a Moon at 406,099 km and globe coordinates for each site gives the same angles to 0.3°. The panels used to refute the model are the output of the model.</p>
<div class="wrap"><table><tr><th>Site</th><th>Lunar north on the board</th><th>Computed, real distance</th><th>Difference</th><th>Computed, Moon at infinity</th></tr>{rows}</table></div>
<p class="mut">Angles are measured from straight up. Norway is for 20:48:39 UTC. Its position (66.0° N, 12.3° E) is solved from the azimuth and altitude shown in the video at {TS(2715)}.</p>

<h2>3. Tilt is not parallax</h2>
<blockquote>"if the moon was a quarter million miles in space, they should remain stagnant. They should not move." {TS(3108)}</blockquote>
<p>Two different effects are treated as one:</p>
<ul><li><b>Tilt of the whole disc.</b> Each camera is levelled to its own horizon. Local "up" at Perth and at Johannesburg points in different directions, so the same Moon appears turned by 132.9°. The last column of the table above shows that the tilt is the same for a Moon at infinity.</li>
<li><b>Change in the visible face.</b> This is the parallax effect, and it depends on distance. At 400,000 km the largest change between any two of the seven sites is {mx:.1f}°.</li></ul>
<p>The NASA image of Tokyo and Houston {TS(2102)} shows both Moons with north up and no horizon. It shows only the second effect. The computed change in face is {face(A,B):.1f}°. With level cameras, the same two views would differ in tilt by {B['roll']-A['roll']:.0f}°. The image and the eclipse footage do not conflict.</p>
<p>The video also measures this effect correctly. It finds 60° between the Kazan and Hong Kong horizons in AutoCAD {TS(2931)}. The board gives 72.0° − 11.3° = 60.7° for the same pair. The next statement, "none of the rotation we've seen in this model matches real world observation" {TS(2952)}, contradicts that measurement.</p>

<h2>4. Check against the live footage</h2>
<p>The circles below are placed by calculation on frames from the timeanddate livestream that the video uses.</p><div class="g">{oim}</div>
<div class="wrap"><table><tr><th>Camera</th><th>UTC</th><th>Mare Crisium, measured</th><th>Computed, level camera</th><th>Difference</th></tr>{frow}</table></div>
<p>The Santorini image turns through the night as computed, to about 1°. Perth agrees to 4°. The Johannesburg image differs by 16° to 21°. Its landmarks hold the same angle for 101 minutes while the computed angle changes by 5.5°, so that camera was not levelled to the horizon. Measurement error is about 2°.</p>
<p>The Johannesburg close-up in the video is from 20:50:30 UTC and the Perth frame is from 20:18:38 UTC. They are 32 minutes apart.</p>

<h2>5. "The moon is much closer"</h2>
<blockquote>"prove the moon is much closer than what they tell us" {TS(1716)}</blockquote>
<p>The footage shows the opposite. A close Moon shows a different face to each observer. The video gives no height, so take 5,000 km above Réunion as an example. Over flat ground, with Perth 6,066 km away on one side and Johannesburg 2,838 km away on the other, the two lines of sight meet at the Moon at about 80°. On the ball they meet at about 56°. Perth and Johannesburg would see faces turned by that angle from each other.</p>
<p>In the footage, Mare Crisium lies at 0.86 of the disc radius from Perth, 0.87 to 0.88 from Johannesburg and 0.85 to 0.86 from Santorini. All three cameras see the same face within about 4°, which is the limit of this measurement.</p>

<h2>6. Other claims</h2>
<div class="wrap"><table><tr><th>Claim</th><th>Result</th><th>Finding</th></tr>
<tr><td>Moon distance 406,000 km {TS(1190)}</td><td class="v">Correct</td><td>Computed: 406,099 km, centre to centre.</td></tr>
<tr><td>Published directions match the globe model closely {TS(1951)}</td><td class="v">Correct</td><td>The board shows differences of 0.004° to 0.72°. This supports the model under test.</td></tr>
<tr><td>Norway to Hong Kong is about 6,000 km {TS(3062)}</td><td class="v">False</td><td>About {gc(sites['Norway'],sites['Hong Kong']):,.0f} km on the globe used in the model.</td></tr>
<tr><td>All views are at the same moment {TS(787)}</td><td class="v">Partly false</td><td>The renders share one time, except Norway. The footage frames do not.</td></tr>
<tr><td>NASA releases only cartoons, never a model to scale {TS(2394)}</td><td class="v">False</td><td>NASA publishes numerical ephemerides and lunar orientation files. The lunar orientation in this report comes from those public files.</td></tr>
<tr><td>Sunspots that turn with the bite rule out a distant Sun {TS(3168)}</td><td class="v">Does not follow</td><td>Tilt turns the whole view, so sunspots and bite turn together. The video shows no data for this eclipse.</td></tr>
<tr><td>Jesuits exported heliocentric cosmology to Asia {TS(243)}</td><td class="v">False for China</td><td>The Jesuit astronomers in China built a Tychonic system between 1629 and 1644, with the Earth at rest (Shi).</td></tr>
<tr><td>Tycho Brahe's work belongs to the heliocentric model {TS(25)}</td><td class="v">Misleading</td><td>Tycho's own system keeps the Earth at rest at the centre.</td></tr>
<tr><td>The Royal Society is the oldest society of its kind {TS(286)}</td><td class="v">Disputed</td><td>The Leopoldina dates its founding to 1 January 1652, before 1660.</td></tr></table></div>
<p class="mut">The scripture and prophecy statements in the first nine minutes are outside the scope of a measurement check.</p>

<h2>7. How to settle it with the DWG file</h2>
<ol><li>Open the Réunion view and find the red N.</li><li>Place Plato at 51.6° N, 9.4° W. Place Tycho at 43.3° S, 11.4° W. Place Copernicus at 9.6° N, 20.1° W. Place Mare Crisium at 17.0° N, 59.1° E. Measure from the lunar axis and the Earth-facing meridian.</li><li>Open the Kazan, Hong Kong and Norway cameras again. Change nothing else.</li><li>Compare each view with its panel on the results board.</li></ol>

<h2>Method</h2>
<p>Moon position: JPL DE422. Lunar orientation: JPL DE421 in the mean Earth frame. Site positions: WGS84. Refraction is not included, because it acts along the local vertical. AutoCAD angles were read from 1080p frames and corrected for the drawn horizon line. Footage angles use a circle fitted to the Moon's edge.</p>
<h2>Sources</h2><ul>
<li>Hillbilly EDU. (2026, December 3). <a href="https://www.youtube.com/watch?v=QFUwfezotNo">Autocad model of 2018 eclipse proves ball earth math wrong</a> [Video]. YouTube.</li>
<li>timeanddate. (2018). <a href="https://www.youtube.com/watch?v=wZMR930hDSQ">July 27, 2018 Total Lunar Eclipse: LIVE Stream</a> [Video]. YouTube.</li>
<li>Wright, E. (2024). <a href="https://svs.gsfc.nasa.gov/5320/">Moon Essentials: Parallax</a>. NASA Scientific Visualization Studio.</li>
<li>NASA NAIF. <a href="https://naif.jpl.nasa.gov/pub/naif/generic_kernels/">SPICE generic kernels</a>.</li>
<li>Shi, Y. <a href="https://hsta.ustc.edu.cn/_upload/article/files/98/b7/7ee40d9e488abda0c9fdd32ec650/P020101008552502016893.pdf">Nikolaus Smogulecki and Xue Fengzuo's Tianbu Zhenyuan: Its Production, Publication, and Reception</a>.</li>
<li>Leopoldina. <a href="https://www.leopoldina.org/en/academy/history-of-the-leopoldina">History of the Leopoldina</a>.</li></ul></main></html>'''
assert '—' not in html
open('2018_Lunar_Eclipse_AutoCAD_Video_Claim_Check.html','w').write(html)
