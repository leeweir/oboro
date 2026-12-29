"""Hand-fitted mask forms and orthographic UV projection onto the joint paint atlas."""
from costume import *

def piece(rows,x):
    if x<rows[0][0]:return rows[0][1]
    for (p,a),(q,b) in zip(rows,rows[1:]):
        if p<=x<=q:return lerp(a,b,(x-p)/(q-p))
    return rows[-1][1]
def menpo(a,demon):
    a.orb((0,.082,.014),(.12,.15,.107),ink,LEATHER,26,16)
    if not demon:
        # Half widths measured along the rim of the fox mask. Increase the plane count on the muzzle.
        widths=[(0,363),(25,373),(70,369),(130,366),(205,365),(281,366),(357,365),
                (407,361),(457,346),(493,335),(548,311),(607,283),(651,257),
                (708,220),(753,184),(794,144),(831,102),(857,59),(874,20),(877,2)]
        tops=[(0,33),(.21,39),(.462,53),(.62,68),(.81,47),(.95,27),(1,26)]
        mid=461
        factor=.000312;peak=.196
    else:
        widths=[(0,342),(48,359),(88,375),(129,393),(206,393),(287,399),(358,398),
                (426,384),(528,356),(593,333),(646,309),(682,281),(728,229),
                (795,176),(832,142),(859,118),(865,103)]
        tops=[(0,54),(.18,41),(.454,23),(.732,18),(.939,19),(1.,32)]
        mid=1327
        factor=.000373;peak=.216
    def sample(u,v):
        y=lerp(piece(tops,abs(2*u-1)),widths[-1][0],v)
        half=piece(widths,y)
        x=(2*u-1)*half
        if not demon and y<185:x*=1+.048*pulse(y-71,78)
        return x,y
    def relief(dx,y):
        x=abs(dx)
        if not demon:
            # Smooth compound curvature across brow, eye recess, zygomatic arch, snout and lower lip.
            depth=.166-.128*(x/381)**2.1-.027*pulse(y-874,90)-.036*pulse(y-5,89)
            depth+=.018*pulse(y-307+.363*(x-159),57)*pulse(x-172,156)
            depth-=.027*pulse(y-391+.356*(x-152),49)*pulse(x-177,119)
            depth+=.016*pulse(y-479,89)*pulse(x-252,92)
            depth+=.045*pulse(x,68)*pulse(y-474,212)+.045*pulse(x,113)*pulse(y-613,104)
            depth+=.017*pulse(x,61)*pulse(y-645,38)
            depth-=.012*pulse(x,43)*pulse(y-689,11)
            depth+=.013*pulse(x-52,46)*pulse(y-712,31)
            depth-=.011*pulse(x,134)*pulse(y-746+.0017*x*x,12)
            depth+=.009*pulse(x,82)*pulse(y-755,23)
            depth+=.021*pulse(x-332,52)*pulse(y-98,91)
        else:
            depth=.177-.131*(x/399)**2.21-.012*pulse(y-42,44)
            depth+=.032*pulse(y-225+.416*(x-139),58)*pulse(x-170,174)
            depth+=.017*pulse(y-215,51)*pulse(x-108,56)
            depth-=.031*pulse(y-281+.36*(x-207),48)*pulse(x-205,111)
            depth+=.032*pulse(y-363+.24*(x-221),67)*pulse(x-234,128)
            depth+=.034*pulse(x,55)*pulse(y-319,134)+.053*pulse(x,81)*pulse(y-441,61)
            depth+=.035*pulse(x-121,49)*pulse(y-426,56)
            depth-=.015*pulse(x-108,34)*pulse(y-458,15)
            depth+=.023*pulse(y-531+.00153*x*x,21)*pulse(x,199)
            depth-=.045*pulse(y-593,53)*pulse(x,158)
            depth+=.031*pulse(y-666-.0013*x*x,30)*pulse(x,177)
            depth+=.022*pulse(y-813,83)*pulse(x,98)
            depth-=.024*pulse(y-888,46)
            depth+=.061*pulse(x-201-max(0,622-y)*.36,29)*pulse(y-557,81)
            depth+=.011*pulse(x-177,27)*pulse(y-637,38)
        return depth
    def point(x,y):return V(x*factor,peak-y*factor,-relief(x,y))
    def UV(u,v):
        x,y=sample(u,v)
        return ((mid+x)/1774,1-y/887)
    a.grid(lambda u,v:point(*sample(u,v)),92,87,0xffffff,MENPO,uv=UV)
    # A gilded rolled rim and interior shell. The long side profile stays stout in the three-quarter shot.
    for s in sides:
        def rim(u,v):
            x,y=sample(0 if s<0 else 1,v)
            return point(x,y)+V(-s*.018*u,0,.041*u)
        a.grid(rim,3,56,0x3a1e1b if demon else 0x624838,LACQUER,flip=s<0)
        a.tube([rim(0,j/60) for j in range(61)],.00285,bronze,BRASS,5)
        if not demon:
            # The inner pinna is concave and tapers behind the temple.
            def ear(u,v):
                x=lerp(158,384,u)
                y=lerp(lerp(65,20,u)+4*sin(3*pi*u),112+u**2*137,v)
                return x*s,y
            def pinna(u,v):
                x,y=ear(u,v)
                return point(x,y)+V(0,0,-.002-.019*sin(u*pi)*sin(pi*v)-.024*v**2*u)
            a.grid(pinna,18,14,0xffefd6,MENPO,uv=lambda u,v:((mid+ear(u,v)[0])/1774,1-ear(u,v)[1]/887),flip=s<0)
        # Small eyes remain recessed in the black socket and never cover the painted eyelid.
        center=206 if demon else 184
        def vision(v):
            dx=(v-.5)*(144 if demon else 112)
            x=(center+dx)*s
            y=(279 if demon else 381)-dx*(.247 if demon else .35)-.003*dx**2
            return point(x,y)-V(0,0,.0178 if demon else .0044)
        eye=[vision(i/18) for i in range(19)]
        a.tube(eye,lambda t:(.0064 if demon else .0029)*sin(t*pi)**.92+.00028,
               0xff3a08 if demon else 0x52acda,LIGHT,7,guide=V(0,1,0),flat=.57)
        a.orb(vision(.492)-V(0,0,.0013),(.0026,.0049,.002),0xffca4d if demon else 0xdaffff,LIGHT,10,6)
        if demon:
            pts=[V(s*x,.216-y*.000373,-.144-z) for x,y,z in
                 [(.068,650,.024),(.073,609,.064),(.085,559,.083),(.092,518,.084),(.097,459,.074)]]
            a.silk(pts,lambda t:.0168*(1-t**1.58)+.00025,0xd1ae7f,IVORY,13,12,.742,shade=lambda u,v:.67+.27*v+.08*cos(9*u))
            a.silk([(s*.146,.026,-.006),(s*.148,-.043,-.079),(s*.13,-.09,-.133),(s*.031,-.101,-.143)],.007,rope,SATIN,11,6)
            for n in range(13):
                p=V(.017*s+rnd(-.012,.018),-.101,-.163)
                a.silk([p,p+V(.014*s,-.032,.007),p+V(.018*s,-rnd(.045,.061),.051)],lambda t:.004*(1-t)+.0001,bone,HAIR,7,4)
    if not demon:
        # A small jointed tassel attached to the side of the mask.
        for s in sides:
            a.orb((.111*s,.071,-.058),(.008,.009,.009),brass,BRASS,9,5)
            a.silk([(.11*s,.075,-.051),(.127*s,.007,-.041),(.112*s,-.039,-.07)],.004,scarlet,SATIN,8,5)
            a.orb((.112*s,-.041,-.07),(.0075,.013,.0075),hiGold,BRASS,9,5)
