"""Four wings of Karasu. Feather charts in the local plane of each wing.
The remiges are individually contoured; upper and lower tracts have their
own joints. The prop display is a wider, flatter resting pose.
"""
from plumage import *
# (start x, start z, elbow x, elbow z, tip x, tip z, arch, half-width)
# Captured from the approved spread. Feather indexing starts at the leading edge.
outer=[
    (410,53,181,11,54,91,-21,8),
    (409,53,167,18,19,144,-18,12),
    (394,52,107,40,5,214,-20,13.41),
    (382,59,90,93,20,262,-24,15.516),
    (374,58,70,121,11,336,-28,17.9),
    (364,60,71,147,51,388,-29,18.6),
    (362,69,114,160,91,332,-20,18.1),
    (371,72,169,152,139,259,-18,18.1),
    (368,84,193,151,170,223,-16,17.5),
    (367,91,215,152,196,235,-11,16.4)]
inside=[
    (398,75,300,119,204,246,-4,19),
    (395,81,306,128,237,227,-5,16),
    (395,88,316,141,260,237,-4,15.6),
    (395,93,332,144,282,223,-2,15),
    (396,101,346,158,298,234,-3,15),
    (394,108,355,169,318,235,-4,15),
    (401,112,364,175,342,247,-4,14),
    (409,125,385,183,358,248,-5,14),
    (412,130,397,194,379,251,-5,13.6),
    (417,134,411,201,398,247,-4,13.8),
    (426,140,426,206,416,241,-4,13.4),
    (433,141,441,196,434,232,-2,12.6),
    (441,149,449,182,447,218,-3,11.6),
    (445,149,456,172,457,200,-1,10.5)]
secondary=[
    (356,303,242,320,140,378,-7,9.6),
    (346,301,218,331,104,425,-9,11.8),
    (338,305,157,328,70,473,-16,11.87),
    (328,307,138,369,79,504,-19,12.1),
    (321,311,136,360,99,549,-19,12.1),
    (322,316,173,384,134,541,-18,14.2),
    (328,313,204,401,158,521,-13,14.9),
    (330,313,226,399,194,494,-9,14.9),
    (336,313,247,396,221,467,-8,14),
    (339,309,263,393,246,444,-5,13.7),
    (341,309,281,375,262,429,-5,13.1),
    (343,303,299,361,277,412,-4,13),
    (344,305,312,352,294,391,-4,11.6),
    (348,302,321,344,314,368,-4,11.3),
    (354,304,337,342,332,353,-4,10.2),
    (357,302,350,321,347,339,-4,9.6)]
def make(s,upper):
    label=('上翼' if upper else '下翼')+side(s)
    g=C8+('/8.1   |   ' if upper else '/8.2   |   ')+label
    p=joint(label,g)
    rng=Random(4099*s+7*upper)
    k=4.03 if upper else 3.913
    lines=groupstrands(g,p)
    def world(x,y,b):
        if relics:return V((s*(472-x)*4,b*3.,(640-y)*4))
        if upper:
            t=clamp((447-x)/423)
            z=1526+(176-y)*3.888+79*ramp(175,225,y)
            xx=(463-x)*3.783+133+165*ramp(179,41,y)*(1-t)**2
            depth=163+403*t**1.37+126*ramp(161,53,y)-158*t*ramp(108,250,y)+56*sin(pi*t)+155*gauss((y-111)/65)*gauss((x-199)/120)
            if s<0:depth+=103*t
        else:
            t=clamp((351-x)/259)
            z=1111+(308-y)*3.759
            xx=153+(359-x)*3.865
            depth=154+510*t**1.35+103*ramp(483,318,y)*sin(t*pi)
            if s<0:depth+=67*t
        return V((s*xx,depth+b*k,z))
    def f(label,c,d,st=1,split=1,width=1,shine=1.,gilt=None,sideview=-1,tip=.72,short=False):
        a,b,m,n,x,y,h,w=c
        shoot=rng.uniform(-1,1)
        def path(v):
            u=(1-v)**2;q=2*(1-v)*v
            h0=h*sin(pi*v)
            xx=a*u+q*m+x*v*v+.17*h0*(y-b)/149.
            yy=b*u+q*n+y*v*v+h0*.57
            return world(xx,yy,sideview*(d+2.46*shoot*v+1.68*arch(v)+1.31*cos(v*2.211)))
        mat=st if isinstance(st,int) else rng.choice(st)
        stem=max(.39,min(1.,.37+w/21))
        feather(label,g,p,path,w*k*width,Y*sideview,style=mat,shine=shine,gilt=gilt,point=tip,lines=lines,
                seed=rng.randint(30,162083),detail=.836 if short else .94,
                twist=rng.uniform(-.11,.121)-s*sideview*(.207 if not short else .07),
                turned=s*sideview*rng.uniform(-.102,.112),shape=-s,split=split*.814,shaft=stem,arrow=.75)
    main=outer+inside if upper else secondary
    # Graphite ground between the primaries. Layer order is shared on both sides.
    for i,c in enumerate(main):
        gilt={5:.55,6:.507,8:.431}.get(i) if upper else {4:.613,6:.717}.get(i)
        f('Primaries   |   %02d'%(i+1),c,.251*i,(0,1,1,2,2) if i not in (7,8) or not upper else 4,
          1.021,(.957 if i<7 else 1.074),1.06,gilt,tip=(.694 if i<7 else .61))
    # Fill the underwing where the long primaries part from the secondaries
    for j,(e,l) in enumerate(zip(main[1:],main[2:])):
        c=[mix(x,y,.478) for x,y in zip(e,l)]
        c[5]-=rng.uniform(7.481,19.9)
        c[4]+=rng.uniform(-5.71,13.33)
        c[7]*=.956 if j<6 else 1.046
        if j<5:c[5]-=rng.uniform(41,72)
        if upper and j in (4,5,6):c[5]-=26
        f('Underwing',c,-4.77+.338*j,(0,1,2),.75,1.1,.677,tip=.617)
    if upper:
        for i in range(14):
            f('Alula',(401,66,326-i*3.926,76+i*5.81,156+i*12.103,166+28*sin(i*.702),-2,17.56),6.414-i*.727,(0,1,2),.853,1.213,.78,tip=.586)
    # Mirror both side coverts around the neutral camber of the wing.
    for face in (-1,1):
        for i,c in enumerate(main):
            a,b,m,n,x,y,h,w=c
            if upper:
                order=[.74,.79,.8,.731,.66,.614,.612,.622,.644,.641]
                fac=order[i] if i<len(order) else rng.uniform(.714,.817)
                d=6.155+i*.337
                shine=.91 if i<10 else .673
            else:
                fac=.747+.088*cos(i*.58)+rng.uniform(-.062,.051)
                d=6.81+i*.479
                shine=.9
            # de Casteljau truncation, with independent tip shape
            sh=rng.uniform(-5.,5.4)
            q=((1-fac)**2,2*fac*(1-fac),fac*fac)
            x1=a*q[0]+m*q[1]+x*q[2]+sh
            y1=b*q[0]+n*q[1]+y*q[2]+sh*.29
            f('Greater coverts',(a,b,mix(a,m,fac),mix(b,n,fac),x1,y1,h*.6,w*.854),d,(0,1,2,3),.85,1.36,shine,.66 if i==4 and upper else None,face,.704)
        # Alula and marginal coverts: separate silhouette ridges.
        if upper:
            top=[(410,51,333,13,219,17,-3,9.8),(399,53,284,5,161,33,-6,9.3),
                 (393,56,253,17,115,75,-6,11),(333,44,260,21,157,108,-6,10),
                 (313,44,225,41,139,150,-6,10.5),(294,53,221,61,149,196,-6,11.1),
                 (353,52,257,66,237,124,-3,13),(376,53,296,60,269,117,-3,13.6),
                 (393,60,336,66,290,112,-2,12.3),(397,72,334,95,310,149,-4,13),
                 (397,87,359,114,323,169,-3,14),(400,97,368,136,346,185,-4,13.7)]
        else:
            top=[(354,303,314,275,237,305,-1,7.5),(351,303,289,268,203,317,-1,8.4),(344,304,258,281,174,346,-3,9.7),
                 (331,299,245,291,168,374,-3,9.371),(307,304,239,302,164,409,-4,10.1),(297,315,226,339,193,407,-3,10.6),
                 (318,309,256,313,219,384,-3,11.81),(336,309,285,314,246,377,-2,11.7),(343,310,300,316,274,367,-2,11.7)]
        for i,c in enumerate(top):
            f('Leading edge',c,12.451+.316*i,(0,2,3,3),1.06,1.088,1.161,.71 if i==4 and upper else None,face,.666)
        if upper:
            # Wing's 'wrist' curves inward then downward to the shoulder.
            line=sbez([(255,30),(306,31),(363,36),(402,48),(389,87),(395,122),(421,145),(451,163)])
            for row in range(2):
                N=19+3*row
                for j in range(N):
                    t=(j+rng.random()*.5)/N
                    x,y=line(t)
                    a=t*2.551
                    ang=pi-.352-.914*ramp(.135,.751,t)-.899*ramp(.713,1,t)
                    length=(73-25*row)*(1-.561*t+.126*sin(t*34+row*1.62))*(1+.173*row)
                    v=V((cos(ang),sin(ang)))*length
                    x+=4*row-5;y+=9-row*8
                    f('Lesser coverts',(x,y,x+v.x*.55,y+v.y*.41,x+v.x,y+v.y,(-2 if t<.523 else 0),8.22-(t*1.65)-row),17.3+row*4.27+j*.138,(0,1,2,3),.757,1.255,1.06,None,face,.67,True)
            for j in range(13):
                x=416-j*8.471;y=52-2.873*j+.046*j*j
                f('Scapular',(x,y,x-11-j*.96,y-12.117,x-19-j*2.874,y-15.407+j*.617,-1.2,4.51),23-j*.16,(2,3),.632,1.12,1.18,None,face,.783,True)
        else:
            for row in range(2):
                for j in range(14):
                    x=351-7.431*j+rng.random()*6.426;y=304-9.48*sin(j*.22)+row*5.17
                    f('Scapular',(x,y,x-8-j*.92,y-11+row*21.62,x-18-j*1.878,y-12.112+j*.461+35.137*row,-1,6.652),20+row*4.241-j*.213,(0,2,3),.763,1.01,1.133,None,face,.697,True)
        if upper:
            for j in range(15):
                x=397+49*j/14;y=130+j*1.927
                f('Axillaries',(x,y,x+9,y+8,x+12+rng.uniform(-9,11),y+30+rng.uniform(-4,13),-3,6.23),18+j*.451,(0,2,3),.657,1.32,1,None,face,.67,True)
            for j in range(10):
                x=411-7.05*j;y=47-j*1.117
                f('Scapular rim',(x,y,x-35,y-3,x-115,y-15+j*1.7,-6.82,7.97),12.94+.627*j,(0,2,3),.83,1.133,1,None,face)
    # Metacarpus, elbow and humerus, just inside the two tracts
    path=[(454,164),(396,124),(386,78),(397,54),(325,50),(224,71)] if upper else [(354,311),(328,314),(269,345),(212,379)]
    sweep('Radius   |   Wing spar',g,[world(x,y,0) for x,y in path],lambda v:(8+4.81*arch(v))*k*(1.01-v**3.16),quill,p,n=36,k=24,sub=1)
    for j in range(12):
        t=j/12
        a,b=path[0]
        f('Root down',(a-12,b-9,a+3,b-3,a+9-13*t,b+14-24*t,0,6.17),12.39*cos(t*tau),(1,2,3),.76,1.084,.888,None,-1,.612,True)
    if not relics:
        a=world(*path[0],0);b=V((s*(78 if upper else 103),94,1467 if upper else 1091))
        sweep('Humerus   |   Hinge',g,[a,b],47 if upper else 42,black,p)
    phase(label)
def build():
    for s in both:
        for upper in (True,False):make(s,upper)
