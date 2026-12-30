#pragma once
#include "Pose.h"

namespace Oboro
{
// A ripple begins at contact and stays there when a foot slides or lifts.
// xy = point on the stone in metres. z = time since contact in game seconds.
struct Ripple { float x=0,z=0,age=2; };
struct RainTrace
{
    static constexpr int Count=5;
    Ripple rings[Count];
    float last=0;
    float lifts[4]={};
    Action action[2]={Idle,Idle};
    bool landed[2]={};
    int counters=0;
    bool eclipse=false;
    static V plant(const Match& m,int actor,int side)
    {
        Frame sample;
        sample.actor(actor?m.oni:m.you,actor,m);
        const float scale=actor?1.17f:1.f;
        const Joint* joins=sample.pose[actor];
        int path[]={Root,side?RThigh:LThigh,side?RShin:LShin,side?RFoot:LFoot};
        Axes axes=Axes::rotate();
        P point;
        for(int id:path)
        {
            const Joint& j=joins[id];
            const float s=id==Root?1.f:scale;
            point=point+(axes*P{j.x*s,j.y*scale,j.z*s});
            axes=axes*Axes::rotate(j.rx,j.ry,j.rz);
        }
        point=point+axes*P{0,0,-.044f*scale};
        return {point.x,point.z};
    }
    void strike(V centre){rings[4]={centre.x,centre.z,.001f};}
    void record(const Match& m,const V* soles=nullptr)
    {
        const float dt=m.clock-last;
        last=m.clock;
        if(dt<=0)return;
        for(auto& r:rings)r.age=minf(2.f,r.age+dt);
        if(m.result||!m.started)return;
        for(int i=0;i<2;++i)
        {
            const Fighter& f=i?m.oni:m.you;
            bool contact=(f.act==Art||f.act==Cleave||f.act==Cut||f.act==Iaido||f.act==Impale)&&f.landed&&!landed[i];
            const bool dash=f.act==Dash&&action[i]!=Dash;
            for(int side=0;side<2;++side)
            {
                const int k=i*2+side;
                float lift=f.feet.height[side]*8*f.feet.grounded;
                if((lifts[k]>.138f&&lift<=.138f)||(contact&&side==(i?1:0))||dash)
                {
                    const V at=soles?soles[k]:plant(m,i,side);
                    rings[k]={at.x,at.z,.001f};
                }
                lifts[k]=lift;
            }
            if((contact&&(f.act==Art||(f.act==Cleave&&(f.variant==HelmSplitter||f.variant==BloodMoon))))||dash)
                strike(f.p);
            action[i]=f.act;
            landed[i]=f.landed;
        }
        if(counters!=m.parries)strike(m.contact);
        if(!eclipse&&m.change>.423f)strike(m.oni.p);
        eclipse=m.change>.423f;
        counters=m.parries;
    }
};
static_assert(sizeof(Ripple)==sizeof(float)*3,"Ripple ABI");
}
