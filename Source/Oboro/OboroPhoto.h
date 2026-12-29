#pragma once
#include "Pose.h"

namespace Oboro
{
// All calculations use the same artist-space camera and UE/browser conventions as Frame.
struct Orbit
{
    P centre;
    float yaw=0, pitch=0, distance=4, vfov=44;
    static P forward(float angle,float down)
    {
        float cp=cosf(down);
        return {sinf(angle)*cp,-sinf(down),-cosf(angle)*cp};
    }
    void open(const Match& m,const Frame& frame,int target)
    {
        const float* s=frame.stats;
        yaw=s[Stat::CameraYaw];pitch=s[Stat::CameraPitch];vfov=s[Stat::CameraFov];
        distance=maxf(1,s[Stat::FocusDistance]);
        centre=P{s[Stat::CameraX],s[Stat::CameraY],s[Stat::CameraZ]}+forward(yaw,pitch)*distance;
        centre.y=maxf(.32f,minf(2.3f,centre.y));
        if(target==1||target==2)
        {
            const Fighter& f=target==1?m.you:m.oni;
            centre={f.p.x,target==1?1.285f:1.54f,f.p.z};
            yaw=f.facing+Pi+(target==1?-.394f:.31f);
            pitch=.023f;
            distance=target==1?2.45f:3.92f;
            vfov=37.42f;
        }
        if(target==3)
        {
            V pair=m.oni.p-m.you.p,mid=m.you.p+pair*.5f;
            centre={mid.x,1.131f,mid.z};
            yaw=pair.angle()+1.37f;
            pitch=.157f;
            distance=4.56f+pair.length()*.698f;
            vfov=42.5f;
        }
    }
    void change(float x,float y,float zoom,float height)
    {
        yaw+=x;
        pitch=minf(1.42f,maxf(-1.053f,pitch+y));
        centre.y=minf(4.2f,maxf(.08f,centre.y+height));
        distance=minf(13.72f,maxf(.656f,distance*maxf(.4f,1+zoom)));
    }
    void apply(Frame& f)const
    {
        float* s=f.stats;
        P position=centre-forward(yaw,pitch)*distance;
        position.y=maxf(.113f,position.y);
        const P vector=centre-position;
        float horizontal=sqrtf(vector.x*vector.x+vector.z*vector.z);
        s[Stat::CameraX]=position.x;s[Stat::CameraY]=position.y;s[Stat::CameraZ]=position.z;
        s[Stat::CameraYaw]=yaw;s[Stat::CameraPitch]=atan2f(-vector.y,horizontal);s[Stat::CameraFov]=vfov;
        s[Stat::Cues]=s[Stat::ParryFlash]=0;s[Stat::Bars]=.61f;s[Stat::FocusDistance]=vector.length();
    }
};
}

