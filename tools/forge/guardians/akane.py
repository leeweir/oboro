"""An old silk scarf wound in intersecting layers. A second fold is
pulled out into the wind on the right of the image in the rain study."""
from kurogane import *
from pleats import rag,fringe_edge
ruby=textile('Akane   /   rain scarf',0x53141d,.645,chafe=.099,pattern=164,sheen=.132,vert=True,scale=71)
lining0=textile('Akane   /   underside',0x341118,.623,chafe=.121,pattern=117,sheen=.112)
shadow=textile('Akane   /   shadow',0x210e13,.633,chafe=.091)
def shawl(p):
    g=C4+'/4.2   |   唐红'
    def radius(a,h,k):
        x=sin(a)*(132-32*(h/116)+k)
        y=-cos(a)*(129-32*(h/116)+k)-25-17*(h/116)
        z=333+h+25*sin(a)**2-19*cos(a)**3+5*sin(3*a+.017*h)
        return V((x,y,z))
    def cowl(a,t):
        q=radius(a,111*t,5.31*sin(t*27+3*cos(a*2)))
        return q
    shell('Akane   /   throat',g,cowl,132,43,shadow,p,thick=27,n=1)
    # Concealed gorget and short diagonal collar fill the arm openings.
    orb('Akane   /   inner shirt',g,(0,-10,349),(147,112,64),lining0,42,21,par=p)
    for j,(e,w,ang,add) in enumerate([(92,24,1.541,-.7),(69,31,2.442,4.32),(42,32,.245,7.31),
                                       (29,34,3.827,10.321),(16,26,5.491,14.71)]):
        def fold(a,t):
            h=e+w*(t*2-1)
            h+=24*cos(a+ang)-7*cos(3*a+ang+t*1.61)
            h+=sin(a*2)*9+7*arch(t)
            pleat=3.471*sin(8.11*t+1.411*cos(2*a+ang))+1.236*cos(19*t+sin(7*a))
            pleat+=2.387*cos(a*5+t*3.14+ang)+1.877*sin(a*9-t*3.11)
            k=add-6.+arch(t)**.64*(17.27+pleat)
            return radius(a,h,k)
        def dye(u,v,q):
            k=.451+.552*arch(v)**.517+.143*sin(u*tau*7+ang*4)+.096*cos(4*pi*v+2*sin(3*tau*u))
            return (k*(.793+.04*j),k*.832,k*.814)
        shell('Akane   /   rolled border',g,fold,155,26,ruby,p,thick=4.583,rim=lining0,n=1,paint=dye)
        for u in [.065,.126]:
            pipe('Akane   /   selvedge',g,samples(lambda t:fold(t*tau,u),184,True),
                 .578 if u>.09 else 1.411,redrope[1] if u>.09 else shadow,p,loop=True)
    for s in both:
        def inside(a,v):
            return V((s*(109+26*v)*sin(a),-46-(111+17*v)*cos(a),408+29*v-42*cos(a)**3+7*cos(a*4)))
        shell('Akane   /   lining',g,inside,91,7,lining0,p,n=1,thick=8.321,flip=s<0)
def tails(p):
    if studio:return
    g=C4+'/4.5   |   风带'
    guides=[[(14,94,391),(174,141,416),(321,156,412),(491,214,434),(661,297,519),(806,347,538),
             (965,444,505),(1121,451,532),(1226,427,578),(1305,416,545)],
            [(34,89,389),(193,119,384),(365,212,376),(513,294,373),(699,361,445),(858,398,465),
             (969,419,411),(1101,504,432),(1191,509,456),(1265,488,412)]]
    for i,guide in enumerate(guides):
        guide=[(x*.829,y*.946,z-17+sin(.009*x)*12) for x,y,z in guide]
        a=arc(guide,159)
        fr=transport(a,Z)
        def cloth(u,t):
            v=clamp(t-.016*t**14*(rag(u,.41,i)+.5))
            j=min(len(a)-2,int(v*159))
            center=a[j].lerp(a[j+1],v*159-j)
            d=fr[j][2]
            theta=.814*sin(12*v+.41*i)-1.091*cos(16.71*v-1.861*i)+1.74*v**2
            x=Quaternion(d,theta)@fr[j][0]
            y=unit(d.cross(x))
            w=mix((26,24)[i],6,v**8)
            w+=7.23*sin(v*7.+i)
            q=(2*u-1)
            side0=q*w+3.117*cos(43*v+u)+2.1*rag(t,.11,i)*abs(q)**4
            raise0=3.16*sin(8*u+2.61*sin(7.3*v))+1.24*sin(15*u-8.21*v)
            return center+x*side0+y*raise0
        def dye(u,v,q):
            t=.815+.156*cos(31*v+2*u)+.114*cos(v*14-u*5)+.217*ramp(.77,1,abs(2*u-1))
            return (t,t*.846,t*.806)
        grid('Akane   /   flying tails',g,cloth,33,159,ruby,par=p,n=1,paint=dye,thick=1.347,rim=redrope[2])
        for k in [0,1]:
            pipe('Akane   /   edge',g,samples(lambda v:cloth(.031+.934*k,v),159),.717,redrope[2],p)
            fringe_edge('Akane   /   silk',g,p,lambda t:cloth(k,t),X+Z*.173,redrope,seed=237+k+i*5,count=130,long=17.)
        fringe_edge('Akane   /   broken ends',g,p,lambda u:cloth(u,1),X-Z*.398,redrope,seed=178+i,count=71,long=47.)
