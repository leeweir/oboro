from masonry import *

def stem(a,detailed):
    # Weathered black metal foundations held with riveted gold bands.
    a.lathe([(-.54,.739),(.02,.728),(.043,.68),(.079,.64),(.137,.61),(.169,.542),(.21,.516),(.225,.483)],stone,STONE,16)
    a.lathe([(.131,.47),(.21,.491),(.338,.467),(.37,.427),(1.388,.402),(1.462,.41),(1.505,.399)],
            lead,METAL,28,shade=lambda u,v:.73+.21*sin(pi*v))
    a.lathe([(1.445,.398),(1.52,.384),(1.84,.367),(4.37,.313),(6.201,.296),(6.351,.302)],
             lambda u,v:fade(cedar,verm,.62+.18*sin(u*17+v)+.075*sin(u*tau*11)),
             WOOD,32,uv=lambda u,v:(v*1.53,u*1.8),shade=lambda u,v:.71+.29*sin(pi*v))
    a.lathe([(5.8,.307),(6.13,.331),(6.161,.424),(6.221,.499),(6.311,.499),(6.378,.468),(6.394,.386)],
            teal,LACQUER,24)
    for y,w,h in [(.201,.517,.059),(.343,.482,.047),(1.227,.424,.043),(1.431,.444,.064),(1.523,.406,.034),
                (4.08,.352,.037),(4.84,.348,.032),(5.891,.357,.052),(6.204,.501,.04)]:
        a.lathe([(y-h,w-.021),(y-h*.68,w),(y+h*.41,w),(y+h*.92,w-.022)],gilt if y not in (4.08,4.84) else patina,BRASS,24 if detailed else 14)
    if detailed:
        for n in range(17):
            theta=n*tau/17
            p=ring(theta,1.343,.405)
            a.orb(p,(.035,.033,.034),brass,BRASS,8,4)
            with a.at(rot=roll(y=theta)):
                if n%2==0: 
                    a.silk([(-.09,.368,.428),(-.044,.481,.447),(0,.563,.451),(.046,.474,.445),(.09,.368,.428)],.009,gilt,BRASS,6,4)
                a.mesh([(-.036,1.559,.386),(0,1.668,.387),(.036,1.559,.386)],[(0,2,1)],bronze,BRASS)

def sign(a):
    a.select('Kamon · golden chrysanthemum')
    beam(a,(0,5.535,.169),(1.097,1.652,.33),lead,LACQUER,.061)
    beam(a,(0,5.53,.353),(.995,1.514,.079),0x121e23,WOOD,.027)
    for side in sides:
        beam(a,(0,5.533+.797*side,.331),(1.219,.061,.202),gilt,BRASS,.013)
        with a.at((side*.512,5.539,.34),roll(z=pi/2)):
            beam(a,(0,0,0),(1.696,.051,.115),brass,BRASS,.011)
        for k in range(2):
            a.silk([(side*.479,4.817+k*1.415,.412),(side*.309,4.859+k*1.335,.419),
                  (side*.182,4.967+k*1.141,.431),(side*.001,5.008+k*1.06,.433)],.016,bronze,BRASS,8,6)
            for x in (.033,.304,.506):
                disc(a,x*side,4.736+1.588*k,.419,.021,brass,BRASS,8)
    with a.at((0,5.515,.389)):crest(a,1.087)

def rope(a,detail):
    def path(t):return V(t*6.18-3.09,3.84-.79*(1-(2*t-1)**2),.323+.178*sin(pi*t))
    pts=[path(i/8) for i in range(9)]
    twist_rope(a,pts,.094,0xc29354,SATIN,3,31 if detail else 14,5)
    a.tube([path(i/24)+V(0,-.183*sin(i/24*pi),-.04) for i in range(25)],.024,0xb07746,SATIN,6)
    for j in range(11):
        with a.at(path((j+1)/12),roll(z=.113*cos(j*.83))):
            if j%2:
                # Zigzag votive papers, planes folded into alternating pleats.
                for k in range(2 if detail else 1):
                    with a.at((k*.052,0,-k*.057),roll(.18+k*.23,.138+.227*k)):
                        for n in range(3):
                            with a.at((-.079*n,-.088-.145*n,0)):
                                a.mesh([(-.064,0,-.027),(.12,0,-.024),(.052,-.084,.023),(-.116,-.084,.027),
                                     (-.17,-.169,-.004),(.02,-.159,-.017)],[(0,3,2,1),(3,4,5,2)],0xf1d8bc,IVORY,shades=[.83,.84,1,.95,.79,.78])
            else:
                a.lathe([(-.532,.094),(-.296,.061),(-.253,.039),(-.147,.043),(-.067,.019)],0xc79151,SATIN,9)
                a.hoop(-.248,.062,.062,.015,brass,BRASS,9)
                if detail:
                    for p in range(12):
                        a.tube([ring(p*.524,-.261,.046),ring(p*.524,rnd(-.586,-.478),.099)],[.009,.003],0x8e4a24,SATIN,3)
                a.orb((0,-.116,0),(.06,.084,.071),gilt,BRASS,9,5)

def torii(a,spots,detail):
    a.select('Myojin · columns')
    for s in sides:
        with a.at((3.165*s,0,0),roll(z=.032*s)):
            stem(a,detail)
    a.select('Myojin · nuki')
    beam(a,(0,4.527,0),(9.125,.464,.306),russet,WOOD,.038,n=11,uvscale=.56)
    beam(a,(0,4.777,0),(9.136,.049,.357),0x5d2b20,WOOD,.012)
    for s in sides:
        beam(a,(4.507*s,4.55,0),(.273,.537,.39),teal,METAL,.03)
        for d in (-1,1):beam(a,(4.524*s+.096*d,4.548,0),(.032,.563,.409),gilt,BRASS,.008)
        disc(a,4.522*s,4.573,.209,.092,brass,BRASS,14)
        with a.at((s*3.938,3.481,.019)):
            chochin(a,detail)
            spots.append((*a.point((0,0,0)),a.rot.col[0].length))
        # Carved supports at the joints.
        with a.at((3.076*s,4.112,0)):
            for n in range(3):
                w=.748+.354*n
                beam(a,(0,n*.078,.011),(w,.096,.433),cedar if n==1 else pine,WOOD,.018)
                for j in sides:
                    disc(a,j*(w*.5-.047),n*.078,.235,.036,gilt,BRASS,8)
    a.select('Myojin · curved ridge')
    for y,w,h,d,r,c,m in [
        (6.314,9.913,.072,.442,.308,gilt,BRASS),(6.455,10.217,.227,.581,.362,cedar,WOOD),
        (6.616,10.512,.092,.695,.42,verm,WOOD),(6.672,10.632,.045,.728,.46,bronze,BRASS),
        (6.754,10.857,.144,.837,.521,teal,LACQUER),(6.832,11.031,.044,.853,.573,gilt,BRASS),
        (6.915,11.19,.144,.739,.607,pine,LACQUER),(7.026,11.268,.095,.463,.643,lead,METAL)]:
        beam(a,(0,y,0),(w,h,d),c,m,.016,lambda u:r*(2*u-1)**4,26,.46)
    if detail:
        for s in sides:
            with a.at((s*5.316,7.137,0),roll(z=.337*s)):
                for n in range(3):
                    beam(a,(s*(n-.8)*.112,.052+.064*n,0),(.123,.279,.902-.048*n),gilt if not n else teal,BRASS if n!=1 else METAL,.017)
                a.silk([(-s*.328,0,.084),(s*.149,.142,0),(s*.472,.272,0),(s*.608,.483,0)],lambda u:.1*(1-u)+.004,bronze,BRASS,12,7)
                disc(a,0,.091,.431,.047,hiGold,BRASS,12)
            for n in range(23):
                t=n/23
                disc(a,(.18+4.778*t)*s,6.495+.36*t**4,.298,.023,brass,BRASS,8)
    a.select('Shimenawa · bound straw')
    rope(a,detail)
    if detail:sign(a)

def balustrade(a):
    a.select('Koran · west and east rails')
    for i in range(16):
        if i in (7,8):continue
        ang=(i+.5)*tau/16
        with a.at(ring(ang,-.062,10.502),roll(y=ang)):
            for h,y,d,c,m in [(.141,.285,.096,cedar,WOOD),(.087,.583,.107,russet,WOOD),(.062,.683,.183,lead,LACQUER)]:
                beam(a,(0,y,0),(4.251,h,d),c,m,.012)
            for j in range(1,8):
                with a.at(((j-4)*.493,.44,0),roll(z=pi/2)):
                    beam(a,(0,0,0),(.26,.042,.047),cedar,WOOD,.006)
        ang=i*pi/8
        with a.at(ring(ang,-.048,10.702),roll(y=ang)):
            beam(a,(0,.033,0),(.567,.317,.522),charcoal,STONE,.023)
            beam(a,(0,.543,0),(.241,.816,.26),russet,WOOD,.023)
            beam(a,(0,.939,0),(.334,.088,.363),pine,LACQUER,.01)
            a.lathe([(.946,.159),(.998,.132),(1.051,.086),(1.116,.142),(1.171,.121),(1.261,.029),(1.293,.009)],gilt,BRASS,13)
            a.hoop(.996,.149,.149,.013,brass,BRASS,12,segments=4)
    # Paired sloping rails following the stair stringers.
    for s in sides:
        for j in range(5):
            with a.at((s*4.316,j*.625,-9.14-j*1.718)):
                beam(a,(0,.543,0),(.267,1.041,.28),cedar,WOOD,.032)
                beam(a,(0,1.035,0),(.355,.084,.37),teal,METAL,.021)
                a.lathe([(1.072,.132),(1.143,.084),(1.192,.13),(1.241,.131),(1.329,.034)],bronze,BRASS,13)
        with a.at((4.315*s,1.248,-12.582),roll(y=pi/2)@roll(z=.347)):
            for y,c in [(.415,russet),(.872,cedar),(.96,pine)]:
                beam(a,(0,y,0),(7.42,.113,.161),c,WOOD,.015)

def shrine(a,spots):
    steps(a)
    place_lights(a,spots)
    balustrade(a)
    for j,(z,y,k) in enumerate([(-11.671,1.019,1.005),(-18.82,2.302,.806),(-23.43,2.27,.745)]):
        with a.at((0,y,z),scale=k):
            torii(a,spots,not j)

