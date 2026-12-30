"""Akaki. A lacquered suit, weapons mounted on an openwork votive wheel."""
from finish import *
height=2286 if studio else 2190
ratio=1.259
studioratio=.733
# Upper and lower body are sampled independently. The knees sink in the hero stance.
hc=V((0,-70,1809)) if studio else V((5,-149,1708))
hm=rz(0 if studio else -.062)@rx(.015 if studio else .053)
wc=V((0,0,1231)) if studio else V((39,-17,1130))
wm=I if studio else ry(-.078)@rz(.17)@rx(.063)
def lenses(lens):
    face=hc-Y*95
    for k,angle in [('eyes',0),('three',-.74),('side',1.571),('reverse',pi)]:
        d=rz(angle)@(-Y*1120)
        tgt=hc-Y*42+Z*17
        lens(k,tgt+d+Z*36,tgt,398,1.107,dof=-64,f=12.5)
    lens('mask',face+V((-91,-816,14)),face-Z*49,280,1.18,dof=-17,f=16.47)
    lens('crest',hc+V((106,-1998,261)),hc+Z*146,768,1.08)
    lens('crown',hc+V((-1059,-1741,348)),hc+Z*162,814,1.077)
    lens('neck',hc+V((1710,1359,409)),hc+Z*38,1100,1.13)
    lens('bust',(272,-2621,1666),(0,-32,hc.z-256),1304,.94,dof=-159,f=6.3)
    lens('coin',(224,-1693,1512),wc+wm@V((0,-188,209)),640,1.19,dof=-58,f=9.23)
    lens('grip',(-562,-2212,1111),(116,-489,956),852,1.279,dof=-43,f=8.53)
    lens('sode',(-1432,-1968,1603),(-326,-86,1397),812,1.15)
    lens('torso',(-1622,-1788,1540),wc+Z*201,1230,1.16)
    lens('foot',(-1302,-2111,389),(-348,-229,268),927,1.28)
    lens('hem',(34,-2554,820),(0,-41,886),1478,1.062)
    lens('halo',(0,-5299,1640),(0,111,1492),3150,2.08)
    lens('axe',(-939,-1666,1589),(-863,83,1664),1165,1.05)
    lens('fork',(1231,-2123,1444),(901,60,1570),1292,1.03)
    lens('hero',(0,-5843,749),(0,-40,1049),3326,1.25,dof=-71,f=3.174)
    lens('display',(0,-7000,1092),(0,0,1092),3081,1.461,True)
    lens('duel',(-611,-3667,1664),(-82,-96,1381),2171,1.77778,dof=-136,f=5.26)
def create():
    if relics:
        import blades,votive
        votive.make(V((0,89,1333)))
        sword=blades.odachi(V((-836,-80,326)),X,M=align(unit(V((1,-.067,-.031))))@rz(pi-.167))
        sword.scale=(1.437,)*3
        return
    if feature('head'):
        import menpo
        head=joint('H01   |   Turning gaze',C0,hc,hm)
        menpo.face(head)
        if 'nohat' not in args:menpo.helm(head)
        phase('Demon helm')
        if feature('hair'):
            import groom
            groom.whitehair(head)
    body=joint('T01   |   Armor',C0,wc,wm)
    if feature('body'):
        import lamellar
        lamellar.torso(body)
    if feature('arms'):arms(body)
    if feature('legs'):legs(body)
    if feature('cape'):
        import mantle
        mantle.cape(wc,wm)
    if hero and feature('sword'):
        import blades
        blades.odachi(SG,-saxis)
    if hero and feature('wheel'):
        import votive
        votive.make(V((2,551,1507)),M=rx(.181))


SG=V((45,-567,834))
saxis=unit(V((.812,.231,.575)))
def arms(body):
    from glove import Palm
    from gear import sleeve,vambrace
    from lamellar import shoulders
    for s in both:
        g=C5+'/5.2   |   手甲'+side(s)
        a=wc+wm@V((s*234,-14,324))
        if studio:
            b=V((s*407,-23,1348));w=V((s*589,-71,1093))
            hand=Palm(s,b,g,w,size=1.244)
        else:
            if s<0:b=V((-185,-280,1188));distance=68.1
            else:b=V((339,-184,1195));distance=236.3
            hand=Palm(s,b,g,SG+saxis*distance,-saxis,size=1.247,twist=(.016 if s<0 else .527))
            w=hand.origin
        hand.build()
        sleeve(g,s,CONTROL,a,b,w,.95)
        d=unit(b-w)
        vambrace('Kote'+side(s),g,CONTROL,w-d*4,b-d*62,45,70,face=-Y,main=gun,trim=brass,band=bronze,count=12,swirl=-s*.089)
        dowel('Lining'+side(s),g,w-d*27,b-d*48,(42,65),darkleather,par=CONTROL)
        shoulders(body,s)
        if 'probe' in args:phase('Arm',s,a,b,w,(w-b).length,(a-b).length)
    phase('Arms and hands')


def legs(p):
    import gear,bindings,lamellar,foot,pleats
    trouser=textile('Ro   /   worn diamond brocade',0x2c2630,.668,vert=True,chafe=.131,pattern=127,sheen=.074)
    for s in both:
        g=C7+'/7.1   |   指贯'+side(s)
        c=V((s*251,11,0)) if studio else V((-422,-424,0) if s<0 else (403,339,0))
        k=V((s*206,-28,534)) if studio else V((-330,-418,538) if s<0 else (304,81,480))
        hip=wc+V((s*123,12,-154))
        F=rz(s*.218 if studio else (-.106 if s<0 else 1.109))
        shoe=joint('Kutsu'+side(s),g,c,F)
        shoe.scale=(1.491,1.298,1.286)
        foot.shoes(s,g,shoe)
        a=c+Z*129
        d=unit(k-a)
        dowel('Calf'+side(s),g,a,k,(51,89),darkleather,par=CONTROL)
        ctl,fn=gear.vambrace('Suneate'+side(s),g,CONTROL,a+d*23,k-d*105,55,82,
            main=gun,face=F@(-Y),count=12,swirl=.124*s)
        for v in [.141,.836]:
            for j in range(2):
                bindings.braid('Suneate   /   ties',g,ctl,lambda t:fn(t*tau,v+.024*j+.018*sin(4*pi*t+j*2.43),12.4+j*.771),4.272,hemp if not j else wax,loop=True,thread=False)
        pleats.gathers(g,CONTROL,s,hip,k,a,trouser,size=1.06,fold=.947)
    skirt(p)
    phase('Suneate and skirt')
def skirt(p):
    import lamellar,bindings,pleats
    g=C7+'/7.2   |   草摺'
    # Swing the leading tasset forward over the bent thigh.
    def fitment(a,t,extra=0):
        a=(a+pi)%tau-pi
        knee=gauss((a+.83)/.612) if hero else 0
        z=-25-567*t+41.2*cos(a*3)*t*t+225*knee*t**.86+22*sin(3*a)*t
        x=(207+223*t**.863+extra)*sin(a)
        y=-(165+101*t+extra)*cos(a)-9
        y-=364*knee*min(t,.93)**1.09
        x-=knee*54*t
        y+=133*t*gauss((a-1.375)/.764)*hero
        return V((x,y,z))
    # Split black underskirt.
    for j in range(8):
        phi=(j+.5)*tau/8
        def panel(u,v):
            t=(1-v)*(1.066+.12*cos(phi)+.074*cos(2*pi*u)+.039*sin(4*pi*u)+.062*sin(j*2.64))
            a=phi+(u-.5)*.785
            d=sin(32*a-v*4)*13+cos(61*a-v*3.7)*5.3+3.21*sin(6*a+v*18)
            return fitment(a,t,d-30.75)
        grid('Kusazuri   /   silk fall',g,panel,31,31,lining,par=p,n=1,thick=2.47,paint=lambda u,v,q:(.66+.41*v,)*3)
        for k in range(2):
            pipe('Braid   /   edge binding',g,samples(lambda t:panel(t,.016+k*.012),43),.94,bronze if k else darkleather,p)
    for j in range(8):
        angle=j*tau/8
        o=joint('Tasset   |   %02d'%j,g,O,par=p)
        nr=4 if j%2==0 else 5
        end=.796 if j==0 else .895
        for i in range(nr):
            def F(u,v,d=0):
                a=angle+(u-.5)*(.719+.019*cos(pi*j*.5))
                t=end*max(.0001,(i+1-v*1.138)/nr)
                st=fitment(a,t,19+12*(1-v)+d)
                st.z+=6.9*arch(u)
                if j%2 and hero:st.z+=16
                return st
            lamellar.row(g,o,'Kusazuri   /   '+str(j+1)+'-'+str(i+1),F,5+(j%2),nu=29,depth=1.039,seed=93+j*47+i,edges=True)
    for s in both:
        path=[V((s*27,-212,-32)),V((s*43,-243,-194)),V((s*54,-273,-303)),
              V((s*53+hero*16,-292,-399))]
        if hero and s<0:
            for i,v in enumerate(path):v.y-=i*36;v.x+=i*12
        bindings.braid('Long fall'+side(s),g,p,path,7.403)
        bindings.fringe('Long fall'+side(s),g,p,path[-1],129+7*s,22,drift=V((28*hero,-10,0)),seed=22+s)
