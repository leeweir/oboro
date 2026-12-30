"""Measurements for the front/side/back plates and the open-fan key pose."""
from studio import *
class Pose:
    def __init__(self,hero=False):
        self.hero=hero
        self.g='00  |  Articulation'
        self.anchor=empty('舞    •    On guard' if hero else '静    •    Rest',self.g,O,size=142)
        self.yaw=radians(19.16 if hero else 0)
        self.body_rot=rz(self.yaw)@ry(-.037 if hero else 0)
        self.body_off=V((58,-2,0)) if hero else O.copy()
        self.body=parent(empty('Silk   |   obi pivot',self.g,self.body_off,self.body_rot,size=35),self.anchor)
        neck=V((0,8,1517))
        self.head_rot=rz(radians(-4))@rx(radians(6.68))@ry(radians(.25)) if hero else Matrix.Identity(3)
        self.head=parent(empty('Moon   |   head',self.g,self.frombody(neck)-self.head_rot@neck,self.head_rot,29),self.anchor)
        self.arms={};self.feet={};self.fans={}
        for s in (-1,1):
            shoulder=self.frombody((s*153,8,1433))
            if hero:
                if s<0:
                    elbow,hand,grip=(-277,-148,1283),(-550,-252,1423),(-575,-262,1473)
                    block=(-79,-200,0);a=.057
                else:
                    elbow,hand,grip=(270,54,1196),(391,-53,971),(419,-165,890)
                    block=(89,170,0);a=.768
                self.fans[s]=V(grip)
            else:
                elbow,hand=(s*277,-.4,1216),(s*387,-54,964)
                block=(s*98,0,0);a=.078*s
            self.arms[s]=(shoulder,V(elbow),V(hand))
            self.feet[s]=(V(block),a)
    def frombody(self,p):return self.body_off+self.body_rot@V(p)
    def tobody(self,p):return self.body_rot.transposed()@(V(p)-self.body_off)
    def socket(self,name,loc,rot=None):
        return parent(empty(name,self.g,loc,rot,22),self.anchor)
