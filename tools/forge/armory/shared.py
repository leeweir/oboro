"""Authoring coordinate system: millimetres, Z up, -Y forward, character's left at +X."""
from pathlib import Path
import sys, re, math, numpy as np
ROOT=Path(__file__).resolve().parents[3]
STUDY=ROOT/'Art/Studies/Guardians-02'
ART=ROOT/'Art/Studies/Guardians-Combat'
WORK=ROOT/'Intermediate/Guardians'
CAST=('Sakuya','Akaki','Tengu','Raijin')
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
def chosen():
    names=[n for n in ARGS if n in CAST] or CAST
    return names
def clean(s):return ' '.join(s.split())
def unit(p):return p/np.maximum(1.e-10,np.linalg.norm(p,axis=-1,keepdims=True))
def clip(u):return np.clip(u,0.,1.)
def ease(x,a,b):
    t=clip((x-a)/(b-a))
    return t*t*(3.-2.*t)
def norm(a):return np.linalg.norm(a,axis=-1)
def side(s):return '_L' if s>0 else '_R'
def vec(*args):return np.array(args,dtype='d')
def ue(t):return np.asarray(t)[...,[1,0,2]]*[-1.,-1.,1.]
def to_world(t):return np.asarray(t)[...,[0,2,1]]*[-1.,1.,1.]
def fwd(x):return vec(0,-math.cos(x),math.sin(x))
def ry(a):
    c=math.cos(a);s=math.sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rx(a):
    c=math.cos(a);s=math.sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a):
    c=math.cos(a);s=math.sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
WAIST={'Sakuya':1083,'Akaki':1231,'Tengu':1201,'Raijin':1053}
HEAD={'Sakuya':(0,-46,1598),'Akaki':(0,-70,1809),'Tengu':(0,-44,1716),'Raijin':(0,-114,1966)}
HIPS={'Sakuya':(95,9,961),'Akaki':(123,12,1077),'Tengu':(116,0,1065),'Raijin':(178,0,1008)}
KNEE={'Sakuya':(146,-36,531),'Akaki':(206,-28,534),'Tengu':(153,-18,616),'Raijin':(322,-43,681)}
FEET={'Sakuya':(152,0,121,.146),'Akaki':(251,11,129,.218),'Tengu':(165,16,168.35,.177),'Raijin':(364,21,149,.298)}
SHOULDER={'Sakuya':(172,-1,295),'Akaki':(234,-14,324),'Tengu':(192,0,288),'Raijin':(381,3,553)}
ELBOW={'Sakuya':((-315,-128,1093),(412,-68,1154)),'Akaki':((-185,-280,1188),(339,-184,1195)),
       'Tengu':((-357,-62,1236),(338,-70,1247)),'Raijin':((-718,-161,1531),(671,-151,1187))}
