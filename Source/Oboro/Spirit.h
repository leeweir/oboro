#pragma once
#include "Pose.h"

namespace Oboro
{
// A three-tailed messenger. Each paw has a two-bone solve and a compensating ankle.
constexpr int SpiritStart=2*BoneCount;
constexpr int SpiritBones=33;
constexpr int SpiritParent[SpiritBones]={
    -1,0,1, 1,3,4, 1,6,7, 0,9,10, 0,12,13,
    0,15,16,17,18,19, 0,21,22,23,24,25, 0,27,28,29,30,31
};
struct SpiritFrame
{
    Joint pose[SpiritBones];
    float glow=0,phase=0;
    // The same fox that cut across the arena steps back into the final shot.
    // Solve contacts in body space while it comes to a stop, then lower the head
    // with the swordsman's bow. The three tails settle at different rates.
    void returnToShrine(const Match& m)
    {
        const float t=m.endTime-1.956f;
        const float approach=ease(t/.923f);
        const float moving=1-ease((t-.464f)/.589f);
        const float look=ease((t-.334f)/.544f);
        const float bow=ease((t-.976f)/.614f);
        const float breath=sinf(t*4.15f);
        const float steps=t*11.247f;
        const V face=dir(m.you.facing),side=face.right();
        const V forward=face*.423f-side*.906f;
        const V pos=m.you.p+face*.213f+side*1.552f-forward*(1.192f*(1-approach));
        glow=ease(t/.497f);
        phase=.1f;
        const float lift=.733f+.046f*moving*sinf(steps*2.f)+.021f*breath-.046f*bow;
        const float lean=.04f*breath-.084f*bow;
        pose[0]={pos.x,lift,pos.z,lean,-forward.angle(),.045f*moving*cosf(steps)};
        const float roll=.061f*sinf(steps)*moving;
        pose[1]={0,.036f,-.415f,.048f+look*.12f-bow*.317f,roll,roll*.41f};
        pose[2]={0,.316f,-.342f,-.166f+look*.338f-bow*.548f+.024f*breath,
            .308f*look-.076f*bow,.112f*sinf(t*2.67f)};
        for(int leg=0;leg<4;++leg)
        {
            const bool rear=leg>1;
            const float s=(leg&1)?1.f:-1.f;
            const int k=3+leg*3;
            const P hip=rear?P{s*.159f,.021f,.364f}:P{s*.143f,-.009f,-.042f};
            // Alternate diagonals at half a stride. Each planted paw stays in
            // world space, including while the shoulders tip forward to bow.
            const float strides=3*approach;
            const int n=int(strides);
            const float fraction=strides-float(n);
            const bool late=(s>0)!=rear;
            const float step=ease((fraction-(late?.419f:.019f))/.562f);
            const float travel=(strides-n-step)*(1.192f/3.f);
            const float rise=.112f*sinf(step*Pi);
            const Axes body=Axes::rotate(lean,0,pose[0].rz);
            const Axes chest=body*Axes::rotate(pose[1].rx,pose[1].ry,pose[1].rz);
            const Axes toLocal=(rear?body:chest).inv();
            const P offset=rear?P{}:body*P{0,.036f,-.415f};
            const P goal={s*(rear?.187f:.178f),.09f-lift+rise,
                (rear?.397f:-.513f)+travel-s*.039f};
            const P plant=toLocal*(goal-offset);
            const Axes foot=toLocal*Axes::rotate(rise*.852f,-s*.091f,0);
            twoBone(pose[k],pose[k+1],&pose[k+2],hip,plant,{s*.227f,-.28f,rear?-1.f:1.f},
                {1,0,0},rear?.394f:.368f,rear?.407f:.412f,foot);
        }
        for(int i=0;i<3;++i)
        {
            const int root=15+i*6;
            const float s=float(i-1);
            for(int j=0;j<6;++j)
            {
                const float curve=t*3.671f-j*.796f+s*1.141f;
                if(!j)pose[root]={s*.083f,.049f,.478f,-1.037f+.172f*s-.098f*look+.116f*sinf(curve),
                    .886f*s-.238f,s*.123f};
                else pose[root+j]={0,0,.334f,.242f+s*.026f+.106f*sinf(curve)-.048f*bow-(i==1?.022f:0.f),
                    -.054f*s+.123f*cosf(curve),.024f*s};
            }
        }
    }
    void build(const Match& m)
    {
        if(m.result>0&&m.endTime>1.956f){returnToShrine(m);return;}
        float time=m.spiritAge;
        const float tether=m.heldByFox()?ease((time-.422f)/.208f)*(1-ease((m.bindAge-1.106f)/.413f)):0;
        glow=maxf(tether*.78f,ease(time/.113f)*(1-ease((time-.689f)/.364f)));
        // Let the strike dissolve before the last-cut camera passes the tails.
        if(m.lastStand)glow*=1-ease(m.judgementAge/.185f);
        phase=sat(time);
        if(glow<=0)return;
        const V direction=m.spiritDir;
        float u=sat((time-.096f)/.71f);
        const float spring=sinf(Pi*u);
        const float tuck=1-ease(time/.193f);
        const float attack=sat(time/.478f);
        const float settle=ease((time-.631f)/.346f);
        const float run=-2.047f+(m.spiritDistance+.618f)*attack*(.643f+.357f*attack)
            +maxf(0,time-.478f)*(8.45f+minf(6,m.spiritDistance*1.42f))*(1-.418f*settle);
        const float side=-.91f-.434f*ease((time-.176f)/.346f)-.579f*settle;
        V p=m.spiritOrigin+direction*run+direction.right()*side;
        // Circle the pinned enemy instead of running through the scenery.
        const float circleAngle=ease((time-.463f)/1.247f)*2.691f-.441f;
        const V otherSide=m.oni.p+direction*(1.466f*sinf(circleAngle))-direction.right()*(1.533f*cosf(circleAngle));
        const float circle=m.heldByFox()?ease((time-.449f)/.238f):0;
        p=p+(otherSide-p)*circle;
        const float lift=.817f-.177f*tuck+1.376f*spring-.136f*settle;
        const float pitch=-.14f*tuck+.228f*sinf(2*Pi*u)+.069f*spring;
        const float bank=.063f*sinf(Pi*u*1.67f);
        const float turn=-direction.angle()+.18f*tuck+.089f*spring-.234f*settle-circleAngle*circle;
        pose[0]={p.x,lift,p.z,pitch,turn,bank};
        const float chestPitch=.039f+.13f*sinf(tauPhase(u)+.54f)-.143f*tuck;
        pose[1]={0,.034f,-.415f,chestPitch,bank*.75f,0};
        pose[2]={0,.316f,-.342f,-.173f-pitch*.77f-chestPitch*.53f,-bank*.77f,-bank*.84f};
        for(int sideIndex=0;sideIndex<2;++sideIndex)
        {
            const float s=sideIndex?1.f:-1.f;
            for(int pair=0;pair<2;++pair)
            {
                bool rear=pair!=0;
                int k=3+pair*6+sideIndex*3;
                P pivot=rear?P{s*.159f,.021f,.364f}:P{s*.143f,-.009f,-.042f};
                float stride=settle*sinf((time-.679f)*17.37f+s*1.57f+(rear?1.61f:0.f));
                float stretch=spring*(.877f+s*.095f);
                float height=.091f-lift+spring*(rear?1.998f:1.942f)+maxf(0,stride)*.162f;
                float push=(rear?.83f:-.817f)*stretch+stride*.214f;
                push+=(rear?.026f:-.03f)+tuck*(rear?.142f:-.047f);
                float rollPaw=(rear?.59f:-.596f)*spring-.14f*stride;
                P target=pivot+P{s*(.026f+.056f*spring),height-(rear?0:.027f),push};
                Axes foot=Axes::rotate(rollPaw,-s*.063f,0);
                twoBone(pose[k],pose[k+1],&pose[k+2],pivot,target,{s*.23f,-.27f,rear?-1.f:1.f},
                    {1,0,0},rear?.394f:.368f,rear?.407f:.412f,foot);
            }
        }
        for(int tail=0;tail<3;++tail)
        {
            int root=15+tail*6;
            float s=float(tail-1);
            float arc=tail==1?1.f:.703f;
            for(int k=0;k<6;++k)
            {
                float wave=sinf(time*8.18f-k*1.025f+1.69f*s);
                if(!k)pose[root]={s*.083f,.049f,.478f,-.873f*arc+.36f*spring+.071f*wave,
                    s*(.614f-.126f*spring),s*.11f};
                else pose[root+k]={0,0,.334f,.191f*arc+.221f*wave-(k==5?.38f:0.f),
                    -.056f*s+.137f*cosf(time*7.22f-k*1.21f+s),0};
            }
        }
    }
    static float tauPhase(float u){return 2*Pi*u;}
};
static_assert(sizeof(SpiritFrame)==sizeof(float)*(SpiritBones*6+2),"Spirit pose ABI");
}
