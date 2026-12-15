"""Moon disc roll and visible face for each site in the video. Usage: calc.py KERNEL_DIR"""
import sys,numpy as np
from skyfield.api import load,load_file,wgs84,PlanetaryConstants
K=sys.argv[1]
eph=load_file(K+'/de421.bsp')
ts=load.timescale(builtin=True)
pc=PlanetaryConstants()
pc.read_text(open(K+'/moon_080317.tf','rb')); pc.read_text(open(K+'/pck00008.tpc','rb')); pc.read_binary(open(K+'/moon_pa_de421_1900-2050.bpc','rb'))
fr=pc.build_frame_named('MOON_ME_DE421')
def fsolve(f,p):
    p=np.array(p,float)
    for _ in range(30):
        y=np.array(f(p)); J=np.array([(np.array(f(p+h))-y)/1e-3 for h in np.eye(2)*1e-3]).T
        p=p-np.linalg.solve(J,y)
    assert np.abs(f(p)).max()<1e-6
    return p
E,M=eph['earth'],eph['moon']
LM={'Crisium':(17.0,59.1),'Tycho':(-43.3,-11.36),'Copernicus':(9.62,-20.08),'Plato':(51.6,-9.4)}
def u(v): return v/np.linalg.norm(v)
def obs(lat,lon,t,scale=1.0):
    g=wgs84.latlon(lat,lon); o=g.at(t).position.km
    d=E.at(t).observe(M).position.km*scale-o; los=u(d)
    n,e,up=g.rotation_at(t)
    ux=u(up-(up@los)*los); rt=np.cross(los,ux)   # screen up, screen right
    L=fr.rotation_at(t); pole=L[2]
    s=L@(-los)
    lm={}
    for k,(la,lo) in LM.items():
        la,lo=np.radians([la,lo]); v=L.T@np.array([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)])
        lm[k]=(float(v@rt),float(v@ux))
    return dict(alt=np.degrees(np.arcsin(los@up)),az=np.degrees(np.arctan2(los@e,los@n))%360,
      roll=np.degrees(np.arctan2(pole@rt,pole@ux)),slat=np.degrees(np.arcsin(s[2])),slon=np.degrees(np.arctan2(s[1],s[0])),dist=np.linalg.norm(d),sub=s,lm=lm)
face=lambda A,B:np.degrees(np.arccos(np.clip(A['sub']@B['sub'],-1,1)))
wrap=lambda x:(x+180)%360-180
T=ts.utc(2018,7,27,20,21,45); TN=ts.utc(2018,7,27,20,48,39)
sites={'Reunion':(-21.34,55.48),'Al Sadeem':(24.21,54.68),'Perth':(-32.01,116.14),'Johannesburg':(-26.20,28.05),'Kazan':(55.79,49.12),'Hong Kong':(22.30,114.17)}
nor=fsolve(lambda p:[obs(p[0],p[1],T)['az']-139.08,obs(p[0],p[1],T)['alt']+2.04],[61,8])
sites['Norway']=tuple(map(float,nor))
tm=lambda k:TN if k=='Norway' else T
def gc(a,b):
    la,lo,lb,mo=np.radians([*a,*b]); return 6371*np.arccos(np.sin(la)*np.sin(lb)+np.cos(la)*np.cos(lb)*np.cos(lo-mo))
if __name__=='__main__':
    print('geocentric distance',np.linalg.norm(E.at(T).observe(M).position.km),'Norway site',nor)
    res={k:obs(*v,tm(k)) for k,v in sites.items()}
    for k,r in res.items():
        print(f"{k:13s} az{r['az']:7.2f} alt{r['alt']:6.2f} roll{r['roll']:8.2f} subobs {r['slat']:6.2f},{r['slon']:6.2f} d{r['dist']:.0f} | roll at 10x {obs(*sites[k],tm(k),10)['roll']:7.2f} infinity {obs(*sites[k],tm(k),1e6)['roll']:7.2f}", {a:tuple(round(q,2) for q in b) for a,b in r['lm'].items()})
    ks=list(res)
    for a in range(7):
        for b in range(a+1,7):
            A,B=res[ks[a]],res[ks[b]]; print(f"{ks[a]:12s} {ks[b]:12s} roll diff {wrap(B['roll']-A['roll']):7.1f} face {face(A,B):5.2f} km {gc(sites[ks[a]],sites[ks[b]]):.0f}")
    t2=ts.utc(2023,3,7,10); A,B=obs(35.68,139.69,t2),obs(29.76,-95.37,t2)
    print('Tokyo alt',A['alt'],'roll',A['roll'],'| Houston alt',B['alt'],'roll',B['roll'],'| face',face(A,B),'km',gc((35.68,139.69),(29.76,-95.37)))
    sites['Santorini']=(36.39,25.46)
    for n,tt in [('Santorini',(19,35,0)),('Johannesburg',(20,18,38)),('Johannesburg',(20,50,30)),('Perth',(20,18,38)),('Perth',(20,21,2))]:
        r=obs(*sites[n],ts.utc(2018,7,27,*tt)); print(n,tt,{k:round(float(r[k]),2) for k in('az','alt','roll','slat','slon')},r['lm'])
