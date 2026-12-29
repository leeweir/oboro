#pragma once
#include "Kinematics.h"

namespace Oboro
{
// Independent rigid meshes authored around their centres of mass in Blender.
// One deterministic transform stream drives Unreal, WebGL and the source reel.
constexpr int RuinCount=24;
struct Relic { Joint transform; float scale; };
struct Ruins
{
    Relic parts[RuinCount]{};
    void build(const Match& m)
    {
        const float sky=m.realm(),t=m.realmTime;
        const float clear=m.afterglow();
        // Four votive lanterns. The lower stone remains embedded in the plaza.
        // An impulse throws each cap and bell on its own arc. A rebound settles
        // them on the wet slate before the mirror pulls them back into the air.
        for(int i=0;i<4;++i)
        {
            const float age=m.fracture[i];
            const V base=Match::monument(i),radial=base.unit();
            const float yaw=-base.angle();
            parts[i*3]={{base.x,0,base.z,0,yaw,0},1};
            for(int j=0;j<2;++j)
            {
                const float time=maxf(0,age-.037f*j);
                const float initial=j?1.464f:.883f;
                const float rest=j?.264f:.279f;
                const float impulse=j?4.8f:2.5f;
                const float impact=(impulse+sqrtf(impulse*impulse+19.62f*(initial-rest)))/9.81f;
                const float u=minf(time,impact);
                const float bounce=minf(.293f,maxf(0,time-impact));
                const float lift=initial+impulse*u-4.905f*u*u+4.905f*bounce*(.293f-bounce);
                const float theta=(i*1.191f+j*3.471f);
                const float bell=(1-clear)*sky*ease(time/.486f);
                const float height=lift+bell*((j?3.27f:1.77f)+.29f*sinf(t*1.49f+theta));
                const V drift=radial.right()*((j?-1:1)*(.68f+.25f*cosf(theta)))+radial*.274f;
                const V pos=base+drift*(u+.36f*bounce+bell*.473f);
                const float angle=ease((u+bounce)/(impact+.293f))*(j?3.21f:1.65f)+bell*(t*.378f+theta);
                parts[i*3+1+j]={{pos.x,height,pos.z,angle,yaw+u*2.13f,angle*.121f},1};
            }
        }
        // An inverted procession of gates over basalt islands. Their silhouettes
        // appear in sequence as the horizon opens, then separate on the last cut.
        const float release=m.finalTime>0?ease((m.finalTime-LastImpact)/.93f):0;
        for(int i=0;i<3;++i)
        {
            const float angle=i==0?.678f:i==1?2.214f:-2.314f;
            const float size=(i==0?.766f:.923f);
            const float arrive=ease((t-.298f-i*.166f)/1.638f);
            const V pos=dir(angle)*(i==0?6.563f:18.556f);
            const float y=4.271f+size*7.1f+1.159f*i+16*(1-arrive)+.288f*sinf(t*.641f+i)+release*8.2f;
            parts[12+i]={{pos.x,y,pos.z,.052f*cosf(t*.461f+i),-angle,Pi+.026f*sinf(t*.31f+i)},sky*size};
        }
        for(int i=0;i<9;++i)
        {
            const float angle=i*2*Pi/9+.37f;
            const float rise=ease((t-.38f-.053f*i)/1.207f);
            const float twist=t*.048f;
            const V pos=dir(angle+twist)*(12.867f+1.67f*sinf(5.71f*i)+release*7.4f);
            const float y=rise*(1.23f+1.19f*(i%4)+.38f*sinf(t*.728f+angle))+release*(3.46f+i*.852f);
            parts[15+i]={{pos.x,y,pos.z,.156f*sinf(t*.523f+i)+release*1.285f,-angle-twist,
                .135f*cosf(t*.814f+i)+release*.729f},sky*rise*(.491f+.117f*(i%3))};
        }
    }
};
static_assert(sizeof(Relic)==7*sizeof(float),"Rigid sculpture pose ABI");
}
