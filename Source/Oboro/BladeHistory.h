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
    void record(const Match& m,const Frame::Edge* edges=nullptr)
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
            bool slash=f.act==Cut||f.act==Cleave||art||f.act==Iaido||f.act==LastCut||f.act==Impale;
            BladeStamp* t=track[i];
            for(int k=0;k<Capacity;++k)
            {
                if(t[k].ttl<=0)continue;
                t[k].age+=delta;
                t[k].brightness=1-ease(t[k].age/t[k].ttl);
                if(t[k].brightness<=0)t[k].ttl=0;
            }
            if(!slash||phase<.134f||phase>.769f)continue;
            if(!edges)sample.actor(f,i,m);
            Frame::Edge edge=edges?edges[i]:Frame::bladeEdge(sample.pose[i],i);
            P base=edge.base;
            float extra=art?1.84f:f.act==LastCut?2.7f:f.act==Iaido?1+m.charge*.54f:
                i&&f.variant==BloodMoon?1.656f:1.f;
            P tip=base+(edge.tip-base)*extra;
            if(t[0].brightness>0&&(t[0].tip-tip).length()<.005f)continue;
            for(int n=Capacity-1;n>0;--n)t[n]=t[n-1];
            t[0]={base,tip,1,0,art?.262f:.154f};
        }
    }
};
static_assert(sizeof(BladeStamp)==sizeof(float)*9,"Blade history ABI");
}
