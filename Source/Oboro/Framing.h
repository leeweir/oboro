#pragma once
#include "Pose.h"

namespace Oboro
{
// Horizontal coverage is expressed relative to the shot's authored height.
// Pull the lens back first, then widen it. The same projection drives both
// browsers, and never changes the input axes or a photographer's own orbit.
struct Framing
{
    float vertical,back,side;
    static Framing fit(const float* s,float aspect)
    {
        const float lens=s[Stat::CameraFov];
        if(aspect>=1.25f||aspect<=0)return {lens,0,0};
        const float narrow=ease((1.25f-aspect)/.805f);
        const float hold=s[Stat::Bars];
        const float echo=s[Stat::EchoT];
        const float shadow=echo<0?0:ease(echo/.19f)*(1-ease((echo-1)/.44f));
        const float impact=s[Stat::FinalTime];
        const float finalShot=s[Stat::LastStand]&&!s[Stat::Result]?ease(s[Stat::JudgementAge]/.42f):0.f;
        const float reveal=s[Stat::ChangeTime]>0?hold:0;
        float coverage=mix(.786f,.868f,hold);
        coverage=mix(coverage,1.129f,shadow);
        coverage=mix(coverage,s[Stat::Mirror]?1.183f:1.29f,reveal);
        coverage=mix(coverage,mix(.756f,1.161f,ease((impact-.138f)/.435f)),finalShot);
        if(s[Stat::Result])coverage=1.148f;
        const float distance=maxf(1.1f,s[Stat::FocusDistance]);
        const float bow=s[Stat::Result]>0?ease((s[Stat::EndTime]-1.86f)/.46f):0;
        float side=narrow*(-.234f*(1-hold)*(1-shadow)+.298f*reveal*s[Stat::Mirror]-.234f*bow);
        float back=narrow*minf(1.59f,distance*.266f);
        // Portrait pullback shares the same scenery clearance. Widen the
        // lens for any missing distance, without changing the combat axes.
        const V eye{s[Stat::CameraX],s[Stat::CameraZ]},look=dir(s[Stat::CameraYaw]);
        const V offset=look.right()*side-look*(cosf(s[Stat::CameraPitch])*back);
        const float rise=sinf(s[Stat::CameraPitch])*back;
        auto clear=[&](float t)
        {
            const float y=s[Stat::CameraY]+rise*t,r=(eye+offset*t).length();
            return r<=Frame::clearRadius(y)+.027f&&y<=Frame::canopy(r)+.034f;
        };
        if(!clear(1))
        {
            float low=0,high=1;
            for(int i=0;i<10;++i)
            {
                const float mid=.5f*(low+high);
                if(clear(mid))low=mid;
                else high=mid;
            }
            back*=low;side*=low;
        }
        const float half=lens*Pi/360.f;
        const float tangent=sinf(half)/cosf(half);
        const float magnify=maxf(1.f,coverage/maxf(.328f,aspect));
        const float angle=atan2f(tangent*magnify*distance,distance+back)*360.f/Pi;
        const float width=maxf(lens,minf(97.5f,angle));
        return {width,back,side};
    }
};
}
