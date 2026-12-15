"""Measure landmark direction vs the red lunar-N axis in the four AutoCAD views (pixel coords read from contact sheet C.jpg)."""
import sys,io,contextlib,numpy as np
sys.argv=['calc',sys.argv[1]]
from calc import obs,sites,tm,wrap
ang=lambda c,p:np.degrees(np.arctan2(p[0]-c[0],c[1]-p[1]))
# centre, red axis (N end, S end), landmark circle centres, horizon line (left,right)
V={'Reunion':((403,510),((221,768),(582,250)),dict(Crisium=(554,381),Tycho=(426,666),Copernicus=(317,498),Plato=(320,348)),((74,505),(730,513))),
 'Kazan':((1398,522),((1475,128),(1325,895)),dict(Crisium=(1283,751),Tycho=(1288,353),Copernicus=(1500,495),Plato=(1574,671)),((977,522),(1105,522))),
 'Norway':((283,1350),((277,1076),(287,1625)),dict(Crisium=(249,1515),Tycho=(200,1247),Copernicus=(366,1310),Plato=(434,1419)),((4,1349),(505,1350))),
 'Hong Kong':((1467,1415),((1766,1318),(1167,1514)),dict(Crisium=(1268,1427),Tycho=(1540,1278),Copernicus=(1525,1478),Plato=(1434,1595)),((1138,1416),(1795,1416)))}
allo=[]
for k,(c,(n,s),lm,h) in V.items():
    tilt=np.degrees(np.arctan2(h[1][1]-h[0][1],h[1][0]-h[0][0]))
    N=ang(s,n)-tilt; r=obs(*sites[k],tm(k)); o={}
    for q,p in lm.items():
        true=np.degrees(np.arctan2(*r['lm'][q])); o[q]=float(wrap(ang(c,p)-tilt-true))
    allo+=[v%360 for v in o.values()]
    print(f"{k:10s} axis drawn {N:7.1f} computed {r['roll']:7.1f} diff {wrap(N-r['roll']):5.1f} | landmark error",{a:round(b%360,1) for a,b in o.items()})
print('mean landmark error %.1f sd %.1f n=%d'%(np.mean(allo),np.std(allo),len(allo)))
