"""Sakuya's fluted hakama, greaves, waraji and divided tassets."""
from kurogane import *
import foot,pleats,gear
indigoblack=textile('Hakama   /   night',0x1e1e2f,.721,vert=True,chafe=.169,pattern=236,sheen=.087,depth=.243)
kasuri=textile('Hakama   /   pleats',0x191b2b,.659,vert=True,chafe=.133,pattern=236,sheen=.079,depth=.261)
def dress(wc,wm,torso):
    constrain=tassets(torso,wc,wm) if feature('skirt') else lambda q:q
    for s in both:
        g=C7+'/7.1   |   云脚'+side(s)
        heel=V((s*152,0,0) if studio else ((-395,-551,0) if s<0 else (542,427,0)))
        knee=V((s*146,-36,531) if studio else ((-248,-339,534) if s<0 else (369,151,469)))
        hip=wc+V((s*95,s*73 if hero else 9,-122))
        F=rz(s*.146 if studio else (-.146 if s<0 else 1.14))
        q=joint('脚絆   /   Waraji'+side(s),g,heel,F)
        q.scale=(1.143,1.089,1.083)
        ankle=heel+Z*121
        d=unit(knee-ankle)
        foot.shoes(s,g,q,'waraji',F.transposed()@d)
        dowel('Calf'+side(s),g,ankle-Z*26,knee,(35.39,63.17),darkleather,par=CONTROL)
        end=knee-d*143
        ctl,fn=gear.vambrace('脛当   /   Suneate'+side(s),g,CONTROL,ankle+d*27,end,37.29,59.13,
            face=F@(-Y),count=11,swirl=.074*s,flute=.815,main=midnight[1],trim=reliefbronze,band=bronze)
        for v in [.195,.876]:
            for j in range(2):
                braid('Suneate   /   tie',g,ctl,lambda t:fn(t*tau,v+.031*j+.017*sin(4*pi*t+j*1.159),9.43+j*.693),
                      3.93,redrope if j==0 else wax,loop=True,pitch=5.87,thread=True)
        for j in range(2):
            braid('Suneate   /   cuff',g,ctl,lambda t:fn(t*tau,.981+j*.024+.009*sin(3*t*tau+j),6.46),
                  6.21,wax,loop=True,thread=False,reverse=j>0)
        def warp(q,v):
            if hero:
                # Ease toward the centre under the thigh; longer drop at the back.
                q.x-=s*42*gauss((v-.264)/.198)*ramp(427,211,s*q.x)
                q.z-=28*gauss((v-.163)/.148)*ramp(46,-102,s*(q.x-knee.x))
            else:
                q.x+=s*(3*gauss((v-.254)/.197)-10*ramp(0,.13,v)*ramp(.54,.21,v))
            return constrain(q)
        pleats.gathers(g,CONTROL,s,hip,knee,ankle,indigoblack,1.086 if hero else .976,1.18 if hero else .895,'shinobi',warp)
        phase('Leg',s,(knee-hip).length,(knee-ankle).length)


def tassets(torso,wc,wm):
    g=C7+'/7.2   |   草摺'
    # Each panel fans from its suspension point. Both knees are flexed but
    # only the leading one lifts the forward-left pair of tassets.
    def coat(a,t,d=0,scale=1.):
        a=(a+pi)%tau-pi
        ahead=gauss((a+1.026)/.61) if hero else 0
        away=gauss((a-1.399)/.687) if hero else 0
        T=max(t,0.)
        if studio:
            width=148+109*T**.73
            depth=119+60*T**.739
        else:
            width=145+173*T**.739
            depth=117+99*T**.812
        r=radial(a)
        x=(width+d)*r.x
        y=(depth+d)*r.y+5.*t
        z=-34-276*t*scale+11.2*sin(3*a)*t
        if hero:
            x+=(-21*ahead+17*away)*T
            y+=(-184*ahead+107*away)*T
            z+=104*ahead*T**1.243+30*away*t
        point=V((x,y,z))
        if hero:
            point=(wm@point).lerp(point,ramp(.01,.97,t))
            return point+wc
        return wc+point
    # A continuous proxy of the backs of the eight articulated panels, in
    # millimetres. Project the cloth under the shell, then release it smoothly
    # below each plate. This remains independent of the visible row count.
    nu,nv=129,41
    cage=[]
    for j in range(nv+1):
        t=mix(-.38,1.517,j/nv)
        for i in range(nu):
            a=tau*i/nu
            q=coat(a,min(t,1),-15)
            if t>1:
                u=t-1
                q-=Z*(u*404)
                q+=radial(a)*(170*u+318*u*u)
            cage.append(q)
    lining=BVHTree.FromPolygons(cage,rectfaces(nu,nv,True))
    def constrain(q):
        o=V((wc.x,wc.y,q.z))
        dr=q-o
        if q.z>wc.z+3 or q.z<wc.z-492 or dr.length<77:return q
        hit,_,_,extent=lining.ray_cast(o,unit(dr),700)
        if hit is None:return q
        r=dr.length
        t=r-extent
        shrink=(t+sqrt(t*t+89))*.5
        return q-unit(dr)*shrink*ramp(wc.z-486,wc.z-308,q.z)
    def bias(u,v,q):
        k=.731+.154*cos(33*u+1.871*v)+.097*sin(13*u+v*4)
        return (k,k,k*.96)
    # Pleated silk divided at centre front. One wing is turned back over the
    # lead leg, the other falls almost to the greave.
    for j in range(8):
        center=(j+.5)*tau/8
        def under(u,v):
            a=center+(u-.5)*.878
            down=1-v
            fold=(19.581*cos(20*a+1.6*down+sin(5*a+down*3))+
                  7.14*cos(39*a+sin(7*a)+2.7*down)+4.36*sin(47*a-6*down))
            d=fold*(.387+.613*down)-15.41+5.4*sin(down*14.76+7*a)
            q=coat(a,down*(.68+.405*hero),d)
            length=291 if studio else 673
            if hero:length+=-94*abs(sin(a))**2-114*gauss(((a+pi)%tau-pi+.951)/.661)+29*sin(2*a-.27)
            q.z=wc.z-26-down*(length+17.1*sin(a*7)+12.83*cos(a*5)+5.71*sin(a*13)+17.74*cos(a*2.14))
            if hero:
                q.x+=34*sin(a)*down-.31*fold*down
                q.y+=62*down+28.7*down*sin(3*a)+21.13*down*cos(a*2.496)
            return constrain(q)
        grid('Hakama   /   split silk',g,under,55,38,kasuri,par=CONTROL,n=1,thick=3.15,paint=bias)
        for v in [.009,.019]:
            pipe('Hakama   /   hem',g,samples(lambda t:under(t,v),63),1.24 if v<.01 else .84,darkleather,CONTROL)
    for j in range(8):
        angle=j*tau/8
        p=joint('草摺   /   %02d'%(j+1),g,O,par=CONTROL)
        for i in range(4):
            def coursepoint(u,v,d):
                t=(i+1-v*1.16)/4
                a=angle+(u-.5)*(.756-.099*t)
                if hero:a+=.115-.078*t
                q=coat(a,t,9.4*(1-v)+5+d,1 if j%2 or j==0 else .977)
                q.z+=2.661*arch(u)
                return q
            course(g,p,'Kusazuri   /   %d.%d'%(j+1,i+1),coursepoint,5 if j%2==0 else 6,wide=i==3,seed=121+j*17+i)
        for s in both:
            a=angle+s*.187
            path=[coat(a,t,h) for t,h in [(0,-13),(.07,4),(.18,1),(.51,-8),(.809,-1)]]
            braid('Kusazuri   /   hinge',g,p,path,3.21,wax,pitch=4.67,thread=False)
    phase('Hakama and tassets')
    return constrain
