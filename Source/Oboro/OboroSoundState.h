#pragma once
#include "RainTrace.h"

namespace OboroSFX
{
enum Theme { Mist, Moon, Blood, Resolve };

// Tick the timeline even when no sound can play. A silent phase change replaces
// the pending theme. Unmuting starts only the current theme, never missed effects.
struct Timeline
{
    int phase=-1;
    bool pending=false;
    float lastRain[Oboro::RainTrace::Count]={2,2,2,2,2};

    struct Transition { bool changed,start,draw; };
    Transition sync(const Oboro::Match& fight,bool audible)
    {
        const int next=fight.result?Resolve:fight.rage?Blood:fight.started?Moon:Mist;
        const bool changed=phase!=next;
        phase=next;
        pending=pending||changed;
        const bool start=audible&&pending;
        if(start)pending=false;
        return {changed,start,changed&&audible&&next==Moon};
    }
    int contacts(const Oboro::RainTrace& rain)
    {
        int mask=0;
        for(int i=0;i<Oboro::RainTrace::Count;++i)
        {
            const float age=rain.rings[i].age;
            if(age+.001f<lastRain[i]&&age<.135f)mask|=1<<i;
            lastRain[i]=age;
        }
        return mask;
    }
};
}
