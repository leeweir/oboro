"""Black split toes, an armored shoe and single-tooth mountain clogs.
Last and welts developed from the snow bride tabi, cut here in men's sizes.
"""
from finish import *
from bindings import braid
def shoes(s,g,p,mode='steel',rise=Z):
    def perimeter(a,r):
        t=pwr(cos(a),.688)
        w=47.5+5.3*t+2.35*cos(6*t-.57)
        return V((pwr(sin(a),.722)*w*r+s*(2.1*t+3.1*t*t),-62-131*t*r,0))
    def solelevel(v):return max(0,6.76*gauss((v.y+64)/47)-.78)+ramp(-141,-193,v.y)*3.2
    def band(name,profile,mt):
        def cut(a,t):
            r,h=spline([V(q) for q in profile],t)
            v=perimeter(a,r)
            v.z=h+solelevel(v)
            return v
        n=72;count=(len(profile)-1)*3
        pts=[cut(i*tau/n,j/count) for j in range(count+1) for i in range(n)]
        faces=rectfaces(n,count,True)+[tuple(reversed(range(n))),tuple(range(n*count,len(pts)))]
        mesh(name,g,pts,faces,mt,n=1,par=p)
    def rim(k,z):
        v=perimeter(k*tau,1.027)
        return v+Z*(solelevel(v)+z)
    if mode=='waraji':
        band('Waraji   /   woven rice straw',[(.89,1.1),(1.,1.5),(1.021,4.4),(1.02,20.6),(.974,24),(.87,27.3)],hemp[0])
        for j in range(2):
            braid('Waraji   /   double welt',g,p,lambda t:rim(t,8.33+10.16*j),6.111,hemp,
                  pitch=4.517,thread=True,reverse=bool(j),loop=True)
        rows=LineSet('Waraji   /   weft',g,hemp,res=0,par=p)
        for j in range(83):
            t=j/83.
            a=V(rim(t,13))
            normal=unit(V((a.x,(a.y+62)*.317,0)))
            if j%4==1:
                curve=[rim(t+dt,h)+normal*r for dt,h,r in [(-.005,3,-4),(-.004,4,4),(.003,13,7.3),(.006,21,6),(.008,25,-4)]]
                rows.add(smooth(curve,16),1.963,j%3+1)
        for j in range(46):
            a0=.006+j*.011
            left,right=perimeter(a0*tau,.983),perimeter(-a0*tau,.983)
            def along(v):
                q=left.lerp(right,v)
                return q+Z*(solelevel(q)+3.13+.73*sin(q.x*.428+2.9*j))
            rows.add(samples(along,37),2.92,j%3+1)
    elif mode=='steel':
        band('Sole   /   iron edge',[(.819,1.2),(.983,.6),(1.033,1.7),(1.041,5.4),(1,6.4),(.91,6.4)],iron)
        band('Sole   /   sole leather',[(.931,5.4),(1.05,6),(1.04,20.6),(1,23.6),(.89,23.7)],darkleather)
        band('Sole   /   welt',[(.93,21),(1.02,22),(1.021,23.2),(1.01,26),(.96,27.2),(.856,27.1)],black)
        pipe('Sole   /   trim',g,samples(lambda t:rim(t,20.8),84,True),1.787,bronze,p,loop=True)
        b=Batch('Sole   /   hobnails',g,bronze,p)
        for i in range(47):b.bead(rim(i/47,13),2.419)
        b.finish()
    else:
        box('Geta   /   single tooth',g,(0,-63,-34),(39,20,41),oiled,p,bev=3.7)
        box('Geta   /   ground plate',g,(0,-63,-74),(40,20.6,2.2),bronze,p,bev=1.19)
        box('Geta   /   hardwood',g,(0,-62,11),(52,136,12.5),oiled,p,bev=7.41)
        box('Geta   /   lacquer',g,(0,-62,2),(53,136,3.2),iron,p,bev=2.81)
        box('Geta   /   gilt edge',g,(0,-62,8),(52.4,136.1,1.04),brass,p,bev=.95)
        box('Geta   /   foot board',g,(0,-62,22),(52.5,136,5.84),black,p,bev=4.41)
    steelboot=mode in ['steel','waraji']
    mt=forge('Kutsu   /   wet lacquered leather',0x28232c,.427,.367,coat=.136,scale=131,wear=.253,under=0x875337,depth=.169) if mode=='steel' else textile('Tabi   /   wet black',0x24212c,.574,sheen=.069,chafe=.046)
    lasts=[(-154,40,25,58),(-143,46,25,63),(-111,45,25,72),(-88,42,29,87),(-52,37,32,111),(-31,37,31,133),(-11,37,28,144),(14,35,26,140),(32,32,26,129),(51,26,26,106),(58,16,29,71),(61,9,34,64),(64,.06,47.81,47.89)]
    def foot(a,v):
        y=mix(-154,64,v)
        w,l,h=(hermite(y,lasts,i) for i in (1,2,3))
        z=mix(l,h,.5+.5*pwr(cos(a),.781))
        x=pwr(sin(a),.776)*max(w,.016)*(1-.036*cos(a))
        z+=.711*sin(4*a-.097*y)*ramp(-126,-37,y)
        return V((x+s*2.44*ramp(-24,-143,y),y,z))
    shell('Instep',g,foot,61,45,mt,p,n=1)
    for i in range(2):
        def toe(a,v):
            y=mix(-185.2 if i else -180,-108,v)
            q=sqrt(max(1.e-6,1-min(0,v/.286-1)**2))*(1-.191*ramp(.78,1,v))
            w=q*(16.334 if i else 31.51)
            if not i:y+=q*(4.3*(sin(a)*s)+.59*cos(sin(a)*11))*ramp(.42,0,v)
            x=pwr(sin(a),.85)*w+(-s*30.04 if i else s*17.4)
            z=44.6+q*pwr(cos(a),.811)*(17 if i else 16.2)+5.24*v
            z+=6.6*ramp(.27,.67,v)*ramp(1,.68,v)
            if not i:z-=q*1.42*max(0,cos((x-4*s)*.435))**11*ramp(.77,.11,v)*ramp(.1,.64,cos(a))
            return V((x,y,z))
        shell('Tabi   /   '+('inner toe' if i else 'outer toes'),g,toe,48,24,mt,p,n=1)
        for j in both:pipe('Tabi   /   toe seam',g,samples(lambda v:toe(.5*pi*j,v),29),.616,iron if steelboot else crepe,p)
    def ankle(t,v):
        z=69+v*111
        w=hermite(v,[(0,37),(.23,37.8),(.47,32.6),(.77,32.9),(1,31.6)])
        r=1.626*sin(20*v+sin(t*2))+1.354*cos(13*v+cos(t*4-.41))+.87*sin(t*7+sin(9*v))
        pt=V(((w+r)*sin(t),6.4-(w+6.1+r+18*ramp(.56,0,v))*cos(t),z+3.25*sin(t+v)))
        if mode=='waraji':
            shrink=1-.467*ramp(.434,.874,v)
            pt.x*=shrink;pt.y*=shrink
            z-=28*ramp(.483,1,v)
            pt.z=z+2.1*sin(t+v)
            pt+=(rise/rise.z-Z)*(max(0,z-109.2))
        return pt
    shell('Tabi   /   ankle',g,ankle,60,44,mt,p,n=1,thick=1.2)
    pipe('Tabi   /   dart',g,samples(lambda t:ankle(0,.29+.71*t),36),.881,bronze if steelboot else darkleather,p)
    anchor=V((-s*13.3,-173.3,30))
    pipe('Toe post',g,[anchor,anchor+Z*22,anchor+Z*27+Y*3,anchor+Z*33+Y*7],4.2,cords[1] if not steelboot else darkleather,p,18)
    for j in both:
        ctrl=[anchor+Z*32+Y*5,(-s*9+j*11,-153,66.5),(j*35,-132,65.8),(j*47,-117,55),(j*48.3,-96,39),(j*41.8,-68,26)]
        if not steelboot:
            sweep('Hanao   /   朱鼻绪'+side(j),g,ctrl,(7.3,5.68),red,p,n=42,k=16,normal=X)
            pipe('Hanao   /   tufts',g,smooth(ctrl,36),4.03,cords[1],p)
        else:
            braid('Kutsu   /   ties',g,p,ctrl,5.98 if mode=='waraji' else 3.86,hemp)
            for k in range(2):
                pts=[(j*37,-91+14*k,27),(j*42,-84,51+14*k),(j*28,-81,81+9*k),(j*9,-65,101+k*13),(-j*24,-42,111+k*9),(-j*38,-18,113+k*6),(-j*39,12,110+k*6),(-j*25,39,107+k*6),(0,48,109+k*6)]
                braid('Kutsu   /   crossed cords',g,p,pts,4.67 if mode=='waraji' else 3.12,hemp,thread=False)
            pipe('Armor   /   pin tuck',g,samples(lambda t:foot(.686*j,t*.5),32),1.44,bronze,p)
    if mode=='waraji':
        for j in both:
            pts=[(j*36,-37,23),(j*44,-18,49),(j*44,6,68),(j*42,31,84),(j*28,46,93),(0,53,104),(-j*23,49,104)]
            braid('Waraji   /   heel stay',g,p,pts,4.229,hemp,thread=True)
        for i in range(2):
            braid('Waraji   /   heel lock',g,p,lambda t:ankle(t*tau,.42+.096*i+.051*sin(t*tau+.448*i))+radial(t*tau)*4.91,
                  5.19,hemp if not i else wax,loop=True,pitch=4.211,thread=True)
    elif steelboot:
        for h in [.41,.494,.679]:
            pipe('Kutsu   /   bindings',g,samples(lambda t:ankle(t*tau,h)+radial(t*tau)*2.54,68,True),2.764,bronze if h!=.494 else gun,p,loop=True)
