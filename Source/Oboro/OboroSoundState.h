#pragma once
#include "RainTrace.h"

namespace OboroSFX
{
enum Theme { Mist, Moon, Blood, Kagami, Resolve };

// Tick the timeline even when no sound can play. A silent phase change replaces
// the pending theme. Unmuting starts only the current theme, never missed effects.
struct Timeline
{
    int phase=-1;
    bool pending=false,still=false;
    float lastEcho=9;
    float musicLevel()const{return still?.059f:.565f;}
    float rainLevel()const{return still?.027f:.189f;}
    float lastRain[Oboro::RainTrace::Count]={2,2,2,2,2};

    struct Transition { bool changed,start,draw,shadow,level; };
    Transition sync(const Oboro::Match& fight,bool audible)
    {
        const int next=fight.result?Resolve:fight.mirror?Kagami:fight.rage?Blood:fight.started?Moon:Mist;
        const bool changed=phase!=next;
        phase=next;
        pending=pending||changed;
        const bool start=audible&&pending;
        if(start)pending=false;
        const bool shadow=fight.echoAge<lastEcho&&fight.echoAge<.18f;
        lastEcho=fight.echoAge;
        const bool quiet=fight.lastStand&&!fight.result;
        const bool level=quiet!=still;
        still=quiet;
        return {changed,start,changed&&audible&&next==Moon,shadow&&audible,level};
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
