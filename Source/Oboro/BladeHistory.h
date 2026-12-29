#pragma once
#include "Pose.h"

namespace Oboro
{
struct BladeStamp
{
    P base,tip;
    float brightness=0,age=100,ttl=0;
};
// A fixed-tick world-space ribbon. Both renderers see every sample even at low display rates.
struct BladeHistory
{
    static constexpr int Capacity=48;
    BladeStamp track[2][Capacity];
    float last=0;
    void record(const Match& m)
    {
        float delta=m.clock-last;
        if(delta<=0)return;
        last=m.clock;
        Frame sample;
        for(int i=0;i<2;++i)
        {
            const Fighter& f=i?m.oni:m.you;
            float phase=f.progress();
            bool art=f.act==Art;
            bool slash=f.act==Cut||f.act==Cleave||art;
            BladeStamp* t=track[i];
            for(int k=0;k<Capacity;++k)
            {
                if(t[k].ttl<=0)continue;
                t[k].age+=delta;
                t[k].brightness=1-ease(t[k].age/t[k].ttl);
                if(t[k].brightness<=0)t[k].ttl=0;
            }
            if(!slash||phase<.134f||phase>.769f)continue;
            sample.actor(f,i,m);
            const Joint* j=sample.pose[i];
            Axes rotation=Axes::rotate();P origin;
            const float scale=i?1.17f:1.f;
            constexpr int path[]={Root,Body,RArm,RFore,Katana};
            for(int k:path)
            {
                const auto& q=j[k];
                const P offset=k==Root?P{q.x,q.y*scale,q.z}:P{q.x*scale,q.y*scale,q.z*scale};
                origin=origin+rotation*offset;
                rotation=rotation*Axes::rotate(q.rx,q.ry,q.rz);
            }
            P base=origin+rotation.x*(.181f*scale);
            float extra=art?1.84f:i&&f.variant==BloodMoon?1.656f:1.f;
            P tip=origin+(rotation*P{i?1.456f:1.326f,.028f,0})*scale;
            tip=base+(tip-base)*extra;
            if(t[0].brightness>0&&(t[0].tip-tip).length()<.005f)continue;
            for(int n=Capacity-1;n>0;--n)t[n]=t[n-1];
            t[0]={base,tip,1,0,art?.262f:.154f};
        }
    }
};
static_assert(sizeof(BladeStamp)==sizeof(float)*9,"Blade history ABI");
}
