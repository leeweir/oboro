"""Raven warden. Feathers, pinions, bronze beak, war fan and naginata."""
from night_kit import *

quills=[0x142244,0x23314d,0x181d30,0x1f3a44,0x2d4760,0x19283a]
def plume(root,end,wide,c,detail=0):
    forward=end-root
    axis=V(-forward.y,forward.x,0).normalized()
    bend=wide*rnd(-.66,.57)
    def vein(v):
        return root+forward*v+axis*bend*sin(v*pi)+V(0,0,.029*sin(pi*v))
    def vane(u,v):
        side=2*u-1
        fullness=(.004+sin(pi*pow(v,1.27)))**.737
        length=wide*fullness
        return vein(v)+axis*(length*side)+V(0,0,abs(side)*length*.273+.004*cos(v*21+side*.75))
    def color(u,v):
        stripe=pulse(v-.784+.066*abs(u-.5),.028)
        return fade(tint(c,.53+.711*v+.091*cos(v*51+u*11)),0xc4a776,.21*stripe)
    a.grid(vane,4,9 if detail else 6,color,IVORY,shade=lambda u,v:.812+.243*sin(v*11+u*16))
    if detail:
        a.tube([vein(i/10)+V(0,0,-.006) for i in range(11)],
               lambda u:wide*.052*(1-u)+.00048,brass if detail==2 else 0x678499,BRASS,4)
        for side in [0,1]:
            if detail==2:
                a.tube([vane(side,(i+6)/15)-V(0,0,.003) for i in range(10)],
                       lambda u:.0031*(1-u)+.0007,gold,BRASS,4)
            for i in range(3):
                r=.33+i*.17
                a.tube([vane(.5,r),vane(.25+.5*side,r+.05),vane(side,r+.091)],
                       [.003,.0017,.00024],0x111c2d,IVORY,3)

def wings():
    for n in range(4):
        sign=1 if n%2 else -1;top=n<2
        for segment in range(3):
            a.select(('Pinions' if top else 'Tail fan')+' · '+str(segment+1),25+3*n+segment)
            path=[(0,0,0),(.27*sign,.045,.016),(.484*sign,0,.004)]
            if segment<2:
                a.silk(path,lambda t:.071-.025*t,0x241825,LEATHER,12,8)
                thread([(x,y+.064,z-.041) for x,y,z in path],gold,.006,11)
                a.orb((.024*sign,.0,-.023),(.078,.081,.069),trim,LACQUER)
                disc(V(.012*sign,.004,-.085),.046,.005,gold,count=18)
            rows=2 if top else 1
            for tier in range(rows):
                for k in range(9 if segment==2 else 7):
                    frac=k/(8 if segment==2 else 6)
                    t=(segment+frac)/3
                    root=V(sign*frac*(.174 if segment==2 else .465),.011,-tier*.053-.013*k/7)
                    length=(.443+.616*t+.088*sin(6*t)+rnd(-.042,.04))*(.63 if tier else 1.)
                    if not top:length*=.563
                    tilt=(-1.442+1.429*t) if top else (-1.324+1.217*t)
                    if segment==2:tilt+=frac*.38
                    if tier:tilt+=.219
                    end=root+V(sign*length*cos(tilt),length*sin(tilt),.204-.043*frac)
                    plume(root,end,.098 if tier==0 else .076,choose(quills if not tier else quills[3:]),
                          2 if (k+segment*2)%5==0 else 1 if not tier else 0)
            for k in range(9):
                u=k/8
                x=sign*.462*u
                root=V(x,.012,-.095)
                plume(root,root+V(sign*(.134+.177*u),-.136,.021),.056,choose(quills),1 if k==1 else 0)

def head():
    a.select('Karasu · iron and cinnabar',2)
    a.orb((0,.076,.005),(.153,.172,.166),0x151722,LACQUER,32,16)
    # Breaks in the silhouette of the brow and a long bifurcated hooked bill.
    def bill(u,v,lower=False):
        w=.099*(1-v**1.24)+.0024
        side=u*2-1
        shape=1-abs(side)**1.5
        x=side*w
        line=.046-.154*(v**2.67)+.031*sin(pi*v)
        return V(x,line+(-1 if lower else 1)*(.028 if lower else .104)*shape*(1-v**1.45)-.012*lower,
                 -.123-.258*v*(.85 if lower else 1)+.022*abs(side))
    for lower in [True,False]:
        a.grid(lambda u,v:bill(u,v,lower),26,21,lambda u,v:fade(0xb42e13,0x321215,smooth(v)),LACQUER,
               flip=not lower,shade=lambda u,v:.76+.18*cos(20*pi*u)+.12*sin(v*11))
    for shift in [0,.49,1]:
        a.tube([bill(shift,i/17)-V(0,0,.002) for i in range(18)],lambda u:.005*(1-u)+.00076,gold,BRASS,5)
    a.orb((0,-.05,-.047),(.124,.062,.131),0x882019,LACQUER,24,12)
    for s in sides:
        planar((s*.077,.105,-.13),.074,.063,.03,0x6d140c,LACQUER,s*.21)
        planar((s*.075,.097,-.158),.063,.032,.021,ink,LACQUER,s*.373)
        planar((s*.067,.099,-.176),.039,.011,.007,glow,LIGHT,s*.351)
        jewel((s*.067,.101,-.18),.007,0xffdf82)
        for k in range(3):
            p=[(s*.024,.123+k*.012,-.182),(s*.118,.156+.013*k,-.139),(s*.2,.167+.025*k,-.078),
               (s*.253,.198+.037*k,.027)]
            a.silk(p,lambda u:(.021-.004*k)*sin(pi*u)**.5+.0018,0xa82515 if k<2 else gold,LACQUER if k<2 else BRASS,14,6)
        for k in range(4):
            pt=V(s*.071,.043-k*.024,-.124)
            thread([pt,pt+V(s*.058,.006,-.015),pt+V(.08*s,.034,.036)],gold,.003,7)
        for j in range(13):
            p=V(s*rnd(.08,.142),rnd(.06,.177),rnd(-.055,.083))
            plume(p,p+V(s*.114,rnd(-.29,.238),rnd(.22,.375)),rnd(.042,.062),choose(quills),1 if j%3==0 else 0)
        pendant((.157*s,.036,-.027),.228,scarlet)
    a.lathe([(.193,.096),(.231,.118),(.249,.102),(.31,.078),(.318,.061),(.318,.001)],0x311933,LACQUER,9)
    for y,r in [(.219,.122),(.243,.109),(.309,.083)]:
        a.hoop(y,r,r,.006,gold,BRASS,9)
    for k in range(-3,4):
        p=V(k*.009,.181,-.116)
        plume(p,p+V(.089*k,.358-.022*k*k,.326-.019*k*k),.039,0x992429 if k%2 else 0x314865,2)
    disc(V(0,.192,-.132),.031,.006,gold)
    gem((0,.191,-.142),.058,.012,0xff912e)

def naginata():
    a.select('Suzaku · split crescent polearm',11)
    a.tube([(-.774,0,0),(.619,0,0)],.024,0x291b2b,LACQUER,16)
    for i in range(23):
        x=-.664+i*.0558
        a.tube([(x,0,0),(x+.023,0,0)],.026,trim if i%4 else gold,BRASS,12)
    for s in sides:
        tip=-.741 if s<0 else .621
        a.tube([(tip-s*.065,0,0),(tip,0,0),(tip+.092*s,0,0)], [.026,.039,.002],gold,BRASS,12)
    for j in range(7):
        p=V(.55,0,0)
        plume(p,p+V(rnd(-.31,-.18),rnd(-.167,.091),rnd(-.098,.098)),.026,0xac2712 if j%2 else dark,1)
    def blade(u,v):
        return V(.584+v*.899-.073*(1-v)*u,.235*v*v-.073*sin(v*pi)+u*.13*sin(v*pi),.03*sin(2*pi*u)*sin(v*pi))
    a.grid(blade,12,25,lambda u,v:fade(0xdce7df,0x495567,abs(u-.5)*2),METAL)
    for u in (0,.27,.96):
        a.tube([blade(u,t/33) for t in range(34)],lambda t:.006*(1-t*t)+.001,glow if u<.1 else gold,LIGHT if u<.1 else BRASS,5)
    a.select('Yatsude · feather fan',22)
    a.tube([(-.08,0,0),(.162,0,0)],.018,gold,BRASS,9)
    for j in range(13):
        alpha=(j-6)*.172
        p=V(.084,0,.006*j)
        plume(p,p+V(.451*cos(alpha),.451*sin(alpha),.056),.076,choose(quills),2 if j%3==0 else 1)

def build():
    wings()
    head()
    naginata()
    a.select('Raven mantle · coverts',1)
    for k in range(70):
        ang=tau*k/70
        p=ring(ang,.535,.199,.141)
        q=p+ring(ang,rnd(-.27,-.084),.179,.124)
        plume(p,q,.046,choose(quills),1 if k%7==0 else 0)
    for s in sides:
        twist_rope(a,[(s*.113,.581,-.118),(s*.193,.483,-.172),(s*.327,.429,-.152),(s*.365,.463,.073)],.019,0xac2b17,spirals=8)
