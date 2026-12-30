"""CC0 control meshes, morphed locally before subdivision. No rig or drivers."""
from finish import *
def control(name,limit=None):
    data=np.load(study/(name+'.npz'),allow_pickle=False)
    v=data['v'].astype(float)
    f=[tuple(int(i) for i in a if i>=0) for a in data['f']]
    if limit:
        permitted={i for i,p in enumerate(v) if limit(*p)}
        f=[p for p in f if all(i in permitted for i in p)]
        used=sorted(set(i for p in f for i in p));idx={u:i for i,u in enumerate(used)}
        f=[tuple(idx[i] for i in p) for p in f]
        v=v[used]
    return v,f
def living(name,base,r=.476,paint=False,amount=.119):
    if name in materials:return materials[name]
    m=mat(name,base,r,spec=.336,sss=amount)
    put(m,'Subsurface Scale',.0036);put(m,'Subsurface Radius',(1,.472,.318))
    v=noise(m,44,5,rough=.653,distort=.152,x=-1678,y=419)
    d=noise(m,361,4,rough=.728,x=-1634,y=22)
    pores=noise(m,1602,3,rough=.615,distort=.139,x=-1647,y=-548)
    under=remap(m,v,[(.256,tint(bright(base,.571),0x913d27,.063)),(.513,bright(base,.91)),(.762,bright(base,1.411))],-1279,430)
    a=remap(m,d,[(.169,0x3d2c2b),(.42,0x987f74),(.761,0xffe5db)],-1260,-32)
    b=mixers(m,under,a,.276,-951,409,'MULTIPLY')
    if paint:b=mixers(m,b,tintnode(m,x=-908,y=669),1,-621,488,'MULTIPLY')
    put(m,'Base Color',b)
    put(m,'Roughness',curve(m,d,[(.275,r-.126),(.76,r+.129)],-916,1))
    n=relief(m,pores,.277,.116,-945,-400)
    relief(m,d,.166,.084,-440,-484,n)
    return m
male=living('Sun and ash   /   warm skin',0xbb8061)
def jaw(p,role='Karasu'):
    g=C1+'/1.0   |   下颌'
    ps,fs=control('Temple',lambda x,y,z:z>=1371)
    def sculpt(x,y,z):
        a=abs(x)
        z-=1569;y+=50
        neck=ramp(-88,-173,z)
        x*=1.021-.061*gauss((z+86)/34)-neck*.11
        y+=5.08*gauss((z+68)/31)*gauss(x/22)+1.451
        y+=3.333*neck
        z*=.971
        return V((x,y,z))
    pts=[sculpt(*a) for a in ps]
    t=living('Sun and ash   /   cheek',0xc89474,paint=True)
    def tone(x,y,z):
        ears=ramp(67,83,abs(x))*gauss(z/45)
        stubble=gauss((z+92)/42)*ramp(0,-66,y)
        rate=1-.53*stubble-.263*gauss((z+43)/73)-.391*ramp(-27,-92,z)*ramp(22,-48,y)
        return (rate+.359*ears,rate*.93,rate*.931)
    mesh(role+'   /   temple',g,pts,fs,t,par=p,n=2,colors=[tone(*q) for q in pts])
    # Neck tendon and jaw remain in a single cage.
    for s in both:
        if role=='Karasu':
            hoop('Ear   /   gilt ring',g,V((77*s,-3,-31)),7.4,1.309,brass,M=front@ry(s*.834),nu=24,nv=7,par=p)
