"""Low ponytail, tucked side locks and loose wind-driven strands."""
from groom import *
from bindings import braid
color=[0x090910,0x12111a,0x171720,0x2b2932,0x73685e]
def make(p):
    g=C3+'/3.1   |   鸦发'
    rng=Random(247)
    hair=Groom('Sakuya   /   wet sable',color,seed=6391,sheen=.131,rough=.327)
    mt=mat('Sakuya   /   scalp',color[1],.428,sheen=.079,bump=.151)
    orb('Sakuya   /   chignon',g,(0,44,11),(92,111,123),mt,49,31,par=p)
    tie=V((0,156,-54))
    roll=rx(-2.31)
    for s in both:
        for j in range(18):
            u=(j+.5)/18
            a=u*pi/2
            k=rng.uniform(-5,6)
            x=cos(a)*s
            y=sin(a)
            shift=rng.uniform(-12,13)
            path=[(54*x,-47+73*y,85+k),(81*x,-28+124*y,82+shift),
                  (96*x,12+126*y,46+k),(94*x,65+94*y,12+shift),
                  (66*x,103+66*y,-24+shift),(x*24,143+y*15,-51+13*y+k),tie+roll@V((x*18,y*17,13))]
            hair.lock('Sakuya   /   combed crown',g,p,path,17+3*y,thick=.613,curl=.427,root=.831,
                      tip=.296,guide=X*y-Y*x,density=6.71,n=28,rand=.471,shade=rng.uniform(.69,1.17))
        for i in range(7):
            k=i/6
            hair.lock('Sakuya   /   neck',g,p,[(87*s,-6+69*k,.5),(91*s,36+62*k,-28-51*k),
                (68*s,77+34*k,-58-26*k),(43*s,114+17*k,-69-21*k),tie+V((10*s,-1,0))],
                rng.uniform(15,23),thick=.751,root=.71,turn=-.671*s,tip=.477,curl=1.131,guide=Z,shade=.763)
    for i in range(16):
        a=tau*i/16
        path=[(59*sin(a),17-51*cos(a),97),(48*sin(a),41-52*cos(a),123),(26*sin(a),77-37*cos(a),123),
              (17*sin(a),111,84),(11*sin(a),146,34),tie]
        hair.lock('Sakuya   /   crown',g,p,path,23.5,thick=.36,density=3.384,curl=.521,n=29,shade=.91)
    g=C3+'/3.2   |   细绳'
    orb('Sakuya   /   gather',g,tie,(27,31,24),mt,33,19,roll,par=p)
    for i in range(5):
        center=tie+roll@Z*(i*4.63-8.96)
        braid('Sakuya   /   tie',g,p,lambda t:center+roll@(radial(t*tau)*25.86+Z*(1.563*sin(t*tau+i*.43))),
              3.05,cords if i in [0,4] else wax,loop=True,pitch=4.03,thread=True)
    g=C3+'/3.3   |   束发'
    for j in range(36):
        a=tau*j/36
        x=sin(a);y=cos(a)
        plume=rng.uniform(39,64)
        bend=rng.uniform(-18,14)
        asym=sin(a*3)*.11
        drift=V((.79,.53,.123))*138 if hero else V((0,0,0))
        path=[tie+roll@(V((x*14,y*15,0))),
              V((x*24,173+7*y,-66-24*y))+drift*.161,
              V((x*plume*.82,202+18*y,-87-37*y))+drift*.381,
              V((x*plume,209+34*y,-122-16*y))+drift*.731,
              V((x*37+bend,215+20*y,-154-17*y))+drift*.902,
              V((x*27+bend,197+24*y,-187-23*y))+drift,
              V((x*16+bend,211+27*y,-221-19*y+rng.uniform(-17,31)))+drift*1.059]
        hair.lock('Sakuya   /   ponytail',g,p,path,rng.uniform(11.6,19.3),guide=V((y,-x,.31)),
                  root=.556,thick=.812,curl=1.267,loose=1.141,tip=.907,rand=.749,turn=rng.uniform(-1.,1.6)+asym,
                  n=31,k=14,density=5.63,shade=rng.uniform(.77,1.15))
    g=C3+'/3.4   |   碎发'
    for s in both:
        for i in range(15):
            t=i/14
            dist=rng.uniform(-7.,8.)
            v=rng.uniform(-12,7)
            hem=rng.uniform(-173,-123)
            gust=36*t if hero and s==-1 else 6*t
            def q(x,y,z,u=0): return V(((x+dist+gust*u)*s,y+v,z))
            route=[q(71,-61+27*t,67),q(86,-65+46*t,27),q(86,-57+38*t,-6),
                   q(95,-41+25*t,-43,.043),q(94,-57+32*t,-62,.227),q(82,-73+24*t,-87,.527),
                   q(71,-81+33*t,-116,.881),q(76,-72+53*t,hem,1.)]
            hair.lock('Sakuya   /   sideburn',g,p,route,rng.uniform(6,13),guide=Y,turn=s*.471,thick=.641,curl=1.03,root=.651,
                      tip=.781,density=8.78,loose=1.26,shade=rng.uniform(.68,1.084),wire=.083)
        for i in range(13):
            t=rng.random()
            v=rng.uniform(-11,13)
            tip=rng.uniform(-117,-62)
            a=rng.uniform(.653,1.26)
            wind=(94 if s<0 else 51)*a if hero else 41*a
            route=[(76*s,-44+53*t,44),(88*s,-38+77*t,11+v),(101*s,-42+91*t,-13+v*.53),
                ((106+wind*.144)*s,-48+107*t,-33+v),((98+wind*.361)*s,-61+109*t,-46+v),
                ((89+wind*.659)*s,-88+139*t,-65+v),((81+wind*.931)*s,-92+129*t,tip+15+v),
                ((75+wind*1.23)*s,-101+141*t,tip+v)]
            hair.lock('Sakuya   /   flying strands',g,p,route,rng.uniform(1.5,4.43),guide=Y,thick=.526,curl=1.18,
                      root=.86,tip=1.026,rand=.823,loose=1.69,wire=.082,n=34,density=7.118)
    phase('Ponytail')
