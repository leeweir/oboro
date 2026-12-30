from costume import *

def mantle(a,demon):
    a.select('Haori · moon crane' if not demon else 'Mane · pelt',1)
    if not demon:
        # The warp follows the left shoulder; the train flows diagonally away from the sword arm.
        torn=[random.uniform(-.032,.026) for _ in range(65)]
        def cloak(u,v):
            t=1.-v
            wave=sin(5.8*pi*u+.86*sin(6*t))+sin(15*pi*u+2*t)*.39+cos(29*pi*u-4*t)*.19
            width=.45+.627*t-.218*(t**3)
            center=.038-.195*t**1.91
            left=1-u
            height=.932+.162*left+.105*sin(3.92*u)
            cut=.17*pulse(u-.084,.016)+.106*pulse(u-.217,.018)+.042*pulse(u-.386,.011)+.113*pulse(u-.734,.024)+.268*pulse(u-.937,.014)
            trace=torn[min(64,round(u*64))]+cut+.029*cos(39*u)
            x=center+width*(u-.5)-t**2*.103+wave*.019*t
            y=.539-height*t+trace*t**8+.047*(u-.5)+.027*sin(8*u+t*2)*t
            z=.139+.057*(1-(u*2-1)**2)+.476*t**2+.044*left+wave*(.015+.048*t)+.084*t*sin(u*3.56+t*4)
            z+=.146*sin(t*pi)
            return V(x,y,z)
        def dye(u,v):
            fold=.89+.095*sin(5.8*pi*u+.86*sin(6*(1-v)))+.073*sin(15*pi*u+2*(1-v))
            t=.71+.26*smooth(v/.25)+.11*sin(v*pi)
            return (t*fold,fold*.97*t,fold*.87*t)
        def fray(u,v):
            if v<.17 and (.036<u<.051 or .728<u<.738) and v<.22-u*.09:return True
            if v<.07 and (.38<u<.404 or .921<u<.943):return True
            return False
        a.grid(cloak,64,36,dye,CRANE,holes=fray,flip=False)
        # Narrow stitched gold selvedge follows the same wind weights as the cloth.
        for u in (.017,.027,.973,.983):
            a.grid(lambda x,y:cloak(u+x*.004,y)+V(0,0,.0032),1,36,(.97,.72,.34),CRANE,
                   uv=lambda x,y:(.452+.002*x,y))
        for x in [.053,.947]:
            for n in range(18):
                v=.197+.041*n
                a.tube([cloak(x+.012*sin(t*pi),v+.037*t)+V(0,.002,.007) for t in [k/6 for k in range(7)]],
                       .0027,hiGold if n%3 else brass,SATIN,4)
        # Slashed narrow hanging strips, with darker reverse faces.
        for k in range(7):
            u=.11*k+.03
            start=cloak(u,.13)
            with a.at(start+V(0,.016,-.019)):
                def hanging(x,y):
                    return V(.036*(x-.5)-.102*(1-y),-(1-y)*(.14+.044*sin(x*4+k)),.068*(1-y))
                a.grid(hanging,3,5,0x470e19,SATIN)
    else:
        # Long dark warrior's surcoat. The silhouette is broken up by the pale mantling above.
        def coat(u,v):
            k=(u-.5)*3.11
            t=1-v
            f=sin(31*u+t*4)+.41*sin(80*u+t)
            return ring(k,.495-1.088*t+.112*sin(7*u)*t*t+.04*sin(41*u)*t**4,.275+.184*t+.026*f,.223+.234*t+.028*f)+V(.165*t*t,0,.14*t)
        a.grid(coat,76,38,lambda u,v:fade(0x260e19,0x751d26,smooth(v)),SILK,
               uv=lambda u,v:(u*2,v),shade=lambda u,v:.851+.129*sin(31*u+4-4*v)+.043*sin(80*u+1-v))
        # A broken solar crest embroidered along the folds, not a flat decal.
        def stitch(u,v):
            return coat(u,v)+ring((u-.5)*3.11,0,.007)
        for rad in [.186,.211,.244]:
            for sign in sides:
                a.tube([stitch(.5+sign*rad*cos(t)*.798,.467+rad*sin(t))
                       for t in [-1.507+3.017*k/36 for k in range(37)]],.0042 if rad==.211 else .0021,
                       brass if rad==.211 else bronze,BRASS,5)
        for n in range(8):
            arc=n*tau/8
            for s in sides:
                def plume(v):
                    ang=arc+s*.224*sin(pi*v)+v*.286
                    r=.042+.139*v
                    return stitch(.5+r*.797*cos(ang),.467+r*sin(ang))
                a.tube([plume(t/18) for t in range(19)],lambda v:.002+.007*sin(pi*v),brass if s>0 else bronze,SATIN,4)
        for n in range(15):
            u=.035+n*.066
            for b in range(3):
                a.tube([stitch(u+.031*cos(pi*k/9),.067+.0142*b+.033*sin(pi*k/9)) for k in range(10)],
                       .0025,bronze if b!=1 else brass,SATIN,4)
        for n in range(2):
            a.tube([coat(j/55,.018+.022*n) for j in range(56)],.005,brass,BRASS,5)
    for layer in range(2 if demon else 1):
        # Individual tapered fur locks over the collar.
        for i in range(172 if demon else 83):
            k=rnd(-1.91,1.91)
            if not demon and k>.8:continue
            y=.56+rnd(-.01,.031)
            r=.198+.052*layer
            p=ring(k,y,r,.14)
            r1=ring(k+.052,.514+rnd(-.015,.02),r+.109,.221)
            tuft=ring(k+.14,.51-rnd(.071,.175)*(1.2 if demon else .51),r+.133,.245)
            tuft+=V(-.015 if not demon else .04,0,.022)
            w=rnd(.012,.028)
            color=choose([0xd3c497,0xb1a796,0x968d85,0xe8d9bb]) if demon else choose([0x221925,0x464354,0x393040,0x655452])
            a.silk([p,r1,tuft],lambda u:w*(1-u**1.4)+.00042,color,HAIR,5,4,.48)
    a.select('Neckerchief · wrapped silk',1)
    for k in range(3):
        def fabric(u,v):
            r=.191-k*.026-.017*v+.012*sin(4*pi*v+2*sin(11*u))
            return ring(tau*u,.494+k*.047+.086*v+.023*cos(tau*u+k*1.82)-.024*cos(2*pi*u*2),r*1.18,r)+V(.02*cos(u*4),0,.013)
        a.grid(fabric,44,9,tint(scarlet if not demon else garnet,1.-.17*k),SATIN,shade=lambda u,v:.73+.215*sin(9*v+1.76*cos(tau*u)))
    a.orb((-.154,.574,.162),(.076,.056,.058),garnet,SATIN,16,9)
    if not demon:
        # Two thin torn ends are separate articulated strips.
        for n in range(6):
            a.select(f'Obi tail {n+1}',13+n)
            for strand in range(2):
                def strip(u,v):
                    t=(n+u)/6
                    point=V(-.2*u,.057*(v-.5)+.011*sin(38*t),.019*cos(v*pi+.96*t))
                    if strand==0:
                        point.y+=.062*sin(t*9.6)-.063*t
                        point.z-=.14*t+.081*sin(4*t)
                    else:
                        point.y-=.021+.138*sin(t*4.91+.17)+.06*t
                        point.z+=.118*t
                    if n==5:
                        point.y-=.047*v*u
                        point.x+=.095*(.47+.47*cos(v*21))*u**6
                    return point
                a.grid(strip,5,6,0xf52e18 if strand else 0x961221,SATIN,shade=lambda u,v:.72+.26*sin(v*pi+u*.3))
                a.tube([strip(i/6,.92)+V(0,0,.002) for i in range(7)],.00145,0xe9823e,BRASS,4)

