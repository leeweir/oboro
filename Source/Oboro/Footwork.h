#pragma once
#include "SwordMath.h"

namespace Oboro
{
// Ground contacts are stored in world space. Only the free foot swings to a
// predicted support point. Both the rain and the skeleton use this same gait.
struct Footwork
{
    V sole[2],origin,landing,velocity,lean;
    float height[2]={},roll[2]={},yaw[2]={},swing=1,duration=.17f;
    float walk=0,load=0,drop=0,turn=0,heading=0,grounded=0;
    int moving=0;
    bool ready=false;
    static V rest(int i,float size,float run,bool low,bool draw)
    {
        const float side=i?1.f:-1.f;
        return {side*(.307f-.145f*run),
                (size>1?.149f:-.129f)*side+.124f*side*float(draw)+
                (low?(i?.17f:-.236f):0)};
    }
    void update(V before,V p,float direction,float dt,float size,bool step,bool low,bool draw,float width=1)
    {
        const float delta=ready?angleDiff(heading,direction):0;
        if(!ready)heading=direction;
        heading+=delta*sat(dt*29);
        turn=mix(turn,maxf(-1,minf(1,delta*3.8f)),dt*12);
        const V axis=dir(heading),right=axis.right();
        V speed=(p-before)*(1/dt);
        if(speed.length()>6.1f)speed=speed.unit()*6.1f;
        velocity=velocity+(speed-velocity)*sat(dt*19);
        lean=lean+(velocity-lean)*sat(dt*9);
        const float run=sat(velocity.length()*.219f);
        walk=mix(walk,run,dt*15);
        const float support=step?1.f:0.f;
        grounded=ready?mix(grounded,support,dt*(step?16.f:26.f)):support;
        V desired[2];float error[2];
        for(int i=0;i<2;++i)
        {
            V offset=rest(i,size,walk,low,draw);
            offset.x*=width;offset.z*=.61f+.39f*width;
            desired[i]=p+(right*offset.x-axis*offset.z)*size;
            if(!ready||!step){sole[i]=desired[i];yaw[i]=heading;roll[i]=height[i]=0;}
            error[i]=(desired[i]-sole[i]).length()+.183f*size*sat(1.23f*angleDiff(yaw[i],heading)*angleDiff(yaw[i],heading));
        }
        ready=true;
        if(!step){swing=1;load=mix(load,0,dt*9);drop=mix(drop,0,dt*15);return;}
        if(swing>=1)
        {
            int k=1-moving;
            if(error[moving]>error[k]+.19f*size)k=moving;
            if(error[k]>(.137f-.07f*run)*size)
            {
                moving=k;
                duration=mix(.21f,.108f,run);
                origin=sole[k];swing=0;
                landing=desired[k]+velocity*(duration*1.36f);
            }
        }
        if(swing<1)
        {
            const int k=moving;
            swing=sat(swing+dt/duration);
            const float arc=sinf(swing*Pi);
            // Ease into the contact. A sudden reversal can retarget a foot
            // while it is airborne, never while it is carrying weight.
            V lead=desired[k]+velocity*(duration*(1.36f-swing));
            landing=landing+(lead-landing)*sat(22.f*dt*(1-swing));
            sole[k]=origin+(landing-origin)*ease(swing)+right*((k?1.f:-1.f)*.036f*arc);
            float stride=sat((landing-origin).length()/(size*.71f));
            height[k]=maxf(0,arc)*(.054f+.099f*stride);
            roll[k]=-.351f*arc*cosf(Pi*swing)*stride;
            yaw[k]+=angleDiff(yaw[k],heading)*sat(dt*36);
            load=mix(load,(k?-1.f:1.f)*arc,dt*24);
            drop=mix(drop,arc*stride,dt*34);
        }
        else {load=mix(load,0,dt*12);drop=mix(drop,0,dt*19);}
        // Let a foot release its grip on an explosive lunge or knockback.
        for(int i=0;i<2;++i)
        {
            const V deltaFoot=sole[i]-p-right*((i?.117f:-.117f)*size);
            float maxReach=(.524f+.039f*run)*size;
            if(deltaFoot.length()>maxReach)
                sole[i]=sole[i]+deltaFoot.unit()*(maxReach-deltaFoot.length());
        }
    }
};
}
