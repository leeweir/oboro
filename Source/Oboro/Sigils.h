#pragma once
#include "Kinematics.h"

namespace Oboro
{
// The same geometry marks the hit volume on the stone in UE and Three.
// Coordinates stay in arena metres even when the player rotates the camera.
struct Sigil
{
    P corners[4];
    unsigned rgb;
    float head,tail;
};
constexpr int MaxSigils=768;
struct Sigils
{
    Sigil items[MaxSigils];
    int count=0;
    static P ground(V p,float y=.032f){return {p.x,y,p.z};}
    static P ray(float a){return {cosf(a),0,sinf(a)};}
    static P normal(P p){return {-p.z,0,p.x};}
    void face(P a,P b,P c,P d,unsigned rgb,float alpha,float tail)
    {
        if(count>=MaxSigils||maxf(alpha,tail)<.003f)return;
        items[count++]={{a,b,c,d},rgb,sat(alpha),sat(tail)};
    }
    void line(P a,P b,P wide,unsigned rgb,float alpha,float tail)
    {
        face(a-wide,a+wide,b+wide,b-wide,rgb,alpha,tail);
    }
    void circle(P centre,float r,float width,unsigned rgb,float alpha,float phase=0,int skip=0)
    {
        if(r<=.01f)return;
        const float inside=maxf(.001f,r-width);
        P a=ray(phase);
        for(int k=1;k<=84;k++)
        {
            const P b=ray(phase+2*Pi*k/84);
            if(!skip||k%skip)face(centre+a*inside,centre+b*inside,centre+b*r,centre+a*r,rgb,.016f*alpha,alpha);
            a=b;
        }
    }
    void pinion(P p,P d,P w,unsigned color,float alpha)
    {
        const P end=p+d,mid=p+d*.42f;
        face(p,mid+w,end,mid-w,color,alpha,.02f);
        line(p,end,w*.068f,0xffdab2,alpha*.926f,.03f);
    }
    // The weather turns with the second phase. Evaluate world-space paths
    // from the match clock so pausing, photo mode and scrubbing agree.
    void weather(const Match& m,float strength)
    {
        if(strength<=.001f)return;
        const P up={0,1,0};
        const float t=m.clock;
        if(m.trial.boss==Yuki)
        {
            // Each flake has a different fall period. Fade both ends before
            // wrapping to keep the snowfield continuous over the wet stone.
            for(int k=0;k<224;++k)
            {
                const float a=k*2.3999632f+t*(.081f+.011f*(k%7));
                const float f=k*.4613f+t*(.165f+.012f*(k%9));
                const float u=f-float(int(f));
                const float depth=sqrtf((k+.5f)/224.f)*9.1f;
                const float scale=depth<4?.009f:.017f;
                const float size=scale*(.876f+.239f*(k%4));
                const float opacity=.636f*strength*ease(u*7)*ease((1-u)*11);
                const P p=ray(a)*depth+up*(5*(1-u))+ray(t*1.47f+k)*.277f;
                const P side=ray(k*7.352f+t*2.147f)*size;
                face(p+side,p+up*size,p-side,p-up*(1.76f*size),k%5?0xc8eeffu:0x73bdffu,opacity,opacity*.31f);
            }
        }
        else if(m.trial.boss==Tengu)
        {
            for(int k=0;k<51;++k)
            {
                const float h=t*(.33f+.063f*(k%5))+k*2.3999632f;
                const P d=ray(h),w=normal(d);
                const float y=1.55f+1.433f*sinf(h*.89f+float(k));
                const P root=d*(4.9f+3.81f*cosf(2.3f*k+1.2f*t))+up*y;
                pinion(root,w*(.29f+.197f*cosf(h))+up*(.12f*cosf(t*2+k)),
                    up*(.041f+.016f*cosf(h*5.7f))+d*.036f,0xff8335u,.64f*strength);
            }
        }
        else if(m.trial.boss==Raijin)
        {
            // Distant forked flashes in the clouds, separate from the
            // travelling ground wave. A soft envelope avoids a hard strobe.
            for(int k=0;k<3;++k)
            {
                const float cycle=t*.278f+k*.331f;
                const float u=cycle-float(int(cycle));
                if(u>.219f)continue;
                const float power=strength*ease(u/.039f)*(1-ease((u-.039f)/.18f));
                const float a=k*1.94f+int(cycle)*2.39996f-1.57f;
                const P n=ray(a),w=normal(n);
                const P high=n*18.3f+up*15.1f;
                P last=high,branch=high;
                for(int j=1;j<=28;++j)
                {
                    const float offset=.46f*sinf(j*3.66f+a)+.611f*cosf(a+j*.613f);
                    const P next=high+w*(offset+j*.071f)-up*(j*.468f);
                    line(last,next,w*.021f,0xe2fff8u,power,power);
                    line(last,next,w*.17f,0x46ffccu,.154f*power,.051f*power);
                    if(j==9)branch=next;
                    if(j>9&&j<22)
                    {
                        const P fork=high+w*(offset*.61f-.326f*(j-9))-up*(j*.468f);
                        line(branch,fork,w*.014f,0xa5ffefu,.737f*power,.443f*power);
                        branch=fork;
                    }
                    last=next;
                }
            }
        }
    }
    void build(const Match& m)
    {
        count=0;
        if(m.trial.boss==Akaki||m.lastStand||m.result)return;
        const bool bird=m.trial.boss==Tengu,snow=m.trial.boss==Yuki;
        const float t=m.clock,age=m.burstAge;
        const P up={0,1,0},ctr=ground(m.centreMark),enemy=ground(m.oni.p);
        const unsigned ink=bird?0xff6535u:snow?0x53b8ffu:0x2cffc9u;
        const unsigned edge=bird?0xffdc97u:snow?0xe0fbffu:0xe2ffaeu;
        if(snow)
        {
            // A bell of falling ice motes around the snow dancer.
            for(int k=0;k<68;++k)
            {
                const float a=k*2.3999632f+.8f*t;
                const float life=(1+sinf(t*1.39f+k))*.5f;
                const float size=(.006f+.016f*life)*(m.rage?1.712f:1.f);
                const P p=enemy+ray(a)*(.721f+.577f*life)+up*(1.17f+1.11f*cosf(t*1.39f+k));
                const P r=ray(1.71f*a)*size;
                face(p-up*size*2,p-r,p+up*size*2,p+r,k%4?edge:ink,.24f+.534f*life,.136f);
            }
        }
        if(m.rage)weather(m,m.change>0?ease((m.change-.23f)/1.2f):1.f);
        if(!m.casting()&&age>.516f)return;
        const float warn=m.warning(),focus=maxf(0,warn);
        const float erupt=age<.516f?1-ease(age/.516f):0;
        const float strength=warn>=0?.37f+.59f*focus:erupt;
        const float radius=m.radius();
        if(bird)
        {
            const P d=ground(m.markLine,0),w=normal(d);
            const float along=ctr.dot(d),dist=ctr.dot(w);
            for(int side=-1;side<=1;side+=2)
            {
                const float off=radius*side;
                const float extent=sqrtf(maxf(0,8.44f*8.44f-(dist+off)*(dist+off)));
                const P a=ctr+d*(-along-extent),b=ctr+d*(extent-along);
                face(a,b,b+w*off,a+w*off,ink,.026f*strength,.253f*strength);
                line(a+w*off,b+w*off,w*.017f,ink,strength,strength);
                const float near=off*(1-focus);
                line(a+w*near,b+w*near,w*.006f,edge,strength,strength);
                for(int k=0;k<23;k++)
                {
                    const float u=(k+.4f)/23.f;
                    P tip=blend(a,b,u)+w*off;
                    line(tip-d*.116f-w*(.104f*side),tip,(w-d*side)*.007f,edge,.18f*strength,strength);
                    const float h=t*4.15f+2.399f*k;
                    P pos=ctr+d*(6.91f*u-3.453f)+w*(side*(radius*(.42f+.524f*cosf(h))+erupt));
                    pos.y+=.114f+.098f*sinf(h)+erupt*(.6f+.503f*sinf(17*u));
                    pinion(pos,d*(.241f+erupt*.447f)+up*.119f,w*.049f+up*(.051f*cosf(h)),ink,strength);
                }
            }
            if(erupt>.01f)
                for(int n=0;n<8;n++)
                {
                    P p=ctr+w*(.71f*sinf(n*3.32f))+up*(.141f+n*.087f);
                    line(p-d*4.81f,p+d*3.121f,(up+w*.71f)*(.044f*erupt),n%2?ink:edge,erupt,.017f);
                }
            return;
        }
        if(snow)
        {
            circle(ctr,radius,.201f,ink,.672f*strength);
            circle(ctr,radius,.022f,edge,strength);
            circle(ctr,radius*(1-focus),.061f,edge,strength,t,7);
            for(int k=0;k<6;k++)
            {
                const float a=Pi*k/3+t*.306f;
                const P d=ray(a),w=normal(d);
                line(ctr,ctr+d*radius,w*.012f,ink,.213f*strength,strength);
                for(int j=0;j<3;j++)
                    for(int s=-1;s<=1;s+=2)
                    {
                        const P p=ctr+d*(radius*(.245f+.176f*j));
                        line(p,p+d*.22f+w*(s*.187f),(w-d*s)*.009f,edge,.871f*strength,.146f*strength);
                    }
            }
            for(int k=0;k<26;k++)
            {
                const float a=k*2.3999632f;
                const P d=ray(a),w=normal(d)*(.041f+.06f*erupt);
                const P root=ctr+d*(radius*sqrtf((k+.2f)/26.f));
                const float height=(.096f*focus*focus+erupt*(.75f+.647f*cosf(k*5.16f)))*strength;
                const P tip=root+up*height+d*(height*.401f);
                face(root-w,root+d*.083f,tip,tip,ink,.787f*strength,.047f);
                face(root+d*.083f,root+w,tip,tip,edge,.966f*strength,.161f*strength);
                line(root-w,tip,w*.056f,edge,strength,.104f*strength);
            }
            return;
        }
        // The crest is the actual travelling impact. Its outer limit is fixed.
        const float r=m.casting()?m.waveRadius():radius;
        const float magnitude=m.casting()?1.f:erupt;
        circle(ctr,radius,.117f,ink,.59f*magnitude);
        circle(ctr,r>.01f?r:radius*(1-focus),.29f,ink,.66f*magnitude);
        if(r>.01f)circle(ctr,r,.043f,edge,magnitude);
        const float crack=m.casting()?ease((m.oni.time-m.oni.duration+.114f)/.133f)*magnitude:0;
        for(int j=0;j<7;j++)
        {
            P previous=ctr+up*.073f;
            for(int k=1;k<=23;k++)
            {
                const float h=k/23.f;
                const float a=j*2*Pi/7;
                const float jagged=.087f*sinf(k*13.71f+j+t*37)+.037f*cosf(k*8.799f+t*72.31f);
                const P next=ctr+ray(a)*((r>.01f?r:1.08f)*h)+normal(ray(a))*jagged+up*(.081f+jagged);
                line(previous,next,normal(ray(a))*.022f,ink,.3f+.7f*crack,.177f+.36f*crack);
                previous=next;
            }
        }
        for(int n=0;n<3;n++)
        {
            P previous=ctr;
            for(int k=1;k<=26;k++)
            {
                const float u=k/26.f;
                const float a=k*5.31f+4*n+float(int(30*t));
                const P next=ctr+ray(a)*(.243f*u+.034f)+up*(u*10.3f)+ray(n*2.11f)*(u*1.76f);
                const float power=.149f*focus+crack;
                line(previous,next,P{.029f,0,.017f},edge,power,power);
                line(previous,next,P{.104f,0,.127f},ink,power*.208f,power*.111f);
                previous=next;
            }
        }
    }
};
}
