// Emit a library of editable in-place takes using the actual runtime solver.
// The pose stream contains absolute component transforms, in artist metres.
#include "GuardianMotion.h"
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cmath>
#include <fstream>
#include <vector>
#include <string>
using namespace Oboro;
using namespace Oboro::Ward;

namespace
{
struct Beat {Action act;int frames;int move=0;};
struct Take
{
    const char* name;
    std::vector<Beat> beats;
    bool armed=false;
};
std::vector<Take> program(int role)
{
    std::vector<Take> reel={
        {"01 Breathing",{{Idle,126}}},
        {"02 Approach",{{Idle,96}}},
        {"03 Stagger",{{Idle,11},{Stagger,19},{Idle,21}}},
        {"04 Fallen",{{Idle,9},{Fallen,64}}}
    };
    if(!role)reel.insert(reel.end(),{
        {"05 First draw",{{Idle,94}}},
        {"06 Three cuts",{{Idle,7},{Cut,15},{Cut,15,1},{Cut,21,2},{Idle,21}}},
        {"07 Deflect",{{Idle,10},{Guard,27},{Cut,17,1},{Idle,20}}},
        {"08 Quickdraw",{{Idle,13},{Prepare,26},{Iaido,24},{Idle,21}}},
        {"09 Evade",{{Idle,9},{Dash,14,2},{Idle,12},{Dash,14,3},{Idle,21}}},
        {"10 Step counter",{{Idle,9},{StepCounter,19},{Impale,27},{Idle,16}}},
        {"11 Moon fox",{{Idle,12},{Art,42},{Idle,24}}},
        {"12 Last cut",{{Prepare,21},{LastCut,49},{Idle,27}}},
        {"13 Noto",{{Idle,116}}}
    });
    else
    {
        for(int k=0;k<5;++k)
        {
            const char* names[]={"05 Sweep","06 Backcut","07 Overhead","08 Blood moon","09 Thrust"};
            reel.push_back({names[k],{{Idle,9},{Windup,31,k},{Cleave,16,k},{Recover,18,k},{Idle,13}},k>=3});
        }
        reel.push_back({"10 Ascension",{{Ascend,73},{Idle,17}},true});
        if(role==1)
        {
            reel.push_back({"11 Four vows",{{Idle,114}},true});
            reel.push_back({"12 Broken vow",{{Windup,32,Spear},{Cleave,14,Spear},{Stagger,23},{Idle,16}},true});
        }
        else reel.push_back({role==2?"11 Falling wind":"11 Seven peals",{{Idle,11},{Invoke,53},{Recover,18},{Idle,19}},true});
    }
    return reel;
}
void check(const Motion& sol,bool pair,bool hero,float reveal)
{
    const auto& rig=sol.rig;
    const auto& pose=sol.pose;
    for(int i=0;i<rig.count;++i)
    {
        const auto& t=pose[rig.order[i]];
        assert(t.scale>0.f&&t.scale<=1.001f&&t.p.length()<7.f);
        assert(std::abs(t.q.x.dot(t.q.y.cross(t.q.z))-1)<.001f);
        for(P axis:{t.q.x,t.q.y,t.q.z})assert(std::abs(axis.length()-1)<.001f);
    }
    for(int i=0;i<2;++i)
    {
        const int grip=i?Grip_L:Grip_R,wrist=i?Wrist_L:Wrist_R;
        assert((pose[wrist].apply(rig.ref[grip]-rig.ref[wrist])-pose[grip].p).length()<.0001f);
        assert((pose[grip].apply(rig.ref[grip+1]-rig.ref[grip])-pose[grip+1].p).length()<.0001f);
        const float span=(rig.ref[grip+2]-rig.ref[grip+1]).length();
        assert(std::abs((pose[grip+2].p-pose[grip+1].p).length()-span*(hero&&!i?reveal:1))<.0003f);
    }
    if(pair)assert((pose[Grip_R].apply(rig.ref[Grip_L]-rig.ref[Grip_R])-pose[Grip_L].p).length()<.0001f);
    if(hero&&reveal<.0001f)assert((pose[Edge_R].p-pose[Edge_L].p).length()<.001f);
}

void run(int role,const std::string& file)
{
    const int lord=role<2?0:role==2?1:3;
    const auto library=program(role);
    const bool write=!file.empty();
    std::ofstream anim,log;
    if(write){anim.open(file+"/samples.bin",std::ios::binary);log.open(file+"/actions.tsv");}
    std::vector<float> turn,flex;
    float low=0,high=0,maxReach=0;
    int total=0;
    for(const auto& take:library)
    {
        Motion sol;
        sol.init(role?opponent(lord):Kind::Sakuya);
        Match m(Trial{lord,1,0});
        const std::string label=take.name;
        m.rage=take.armed;m.started=label!="05 First draw";m.cinematic=!m.started;
        m.clock=m.cinematic?0.f:5.f;
        Fighter& f=role?m.oni:m.you;
        f.facing=0;
        int count=0;
        Transform before[2]{};
        for(auto beat:take.beats)
        {
            // Four combat ticks per editable Blender frame. Validate each tick.
            constexpr int steps=4;
            for(int tick=0;tick<beat.frames*steps;++tick)
            {
                Stance prev=f;
                constexpr float dt=1.f/120;
                if(tick==0)f.enter(beat.act,beat.frames*steps*dt,beat.move);
                f.tick(dt);m.clock+=dt;
                if(label=="02 Approach")f.move({.001f,-2.88f},dt);
                if(f.act==Dash)f.move({f.variant==2?-4.f:4.f,-.14f},dt);
                if(label=="12 Broken vow"&&count==34&&tick%steps==0)m.sever();
                if(label=="13 Noto"){m.result=1;m.endTime+=dt;}
                if(f.act==Ascend)m.change=f.time;
                if(f.act==Invoke)m.burstAge=maxf(0,f.time-1.523f);
                m.severAge+=dt;
                f.animate(prev,dt,role?1.17f:1.f,m.cinematic,false);
                Frame source{};
                source.build(m);
                const float reveal=source.stats[Stat::BladeReveal];
                const float halo=source.stats[Stat::Halo];
                if(tick%steps==0){before[0]=sol.pose[Wrist_R];before[1]=sol.pose[Wrist_L];}
                sol.solve(source.pose[role?1:0],m,reveal,halo);
                check(sol,role==1,!role,reveal);
                if((tick+1)%steps)continue;
                const auto& r=sol.rig.ref;
                const auto& t=sol.pose;
                for(int i=0;i<2;++i)
                {
                    const int a=i?Shoulder_L:Shoulder_R,b=i?Elbow_L:Elbow_R,c=i?Wrist_L:Wrist_R;
                    const P arm=(t[c].p-t[b].p).norm();
                    const P hand=t[c].q*(r[c]-r[b]).norm();
                    flex.push_back(57.2958f*acosf(limit(arm.dot(hand),-1,1)));
                    const auto diff=before[i].q.inv()*t[c].q;
                    if(count)turn.push_back(57.2958f*acosf(limit((diff.x.x+diff.y.y+diff.z.z-1)*.5f,-1,1)));
                    maxReach=std::max(maxReach,(t[b].p-t[a].p).length()-(r[b]-r[a]).length());
                    low=std::min(low,t[i?Tip_L:Tip_R].p.y);
                    high=std::max(high,t[Skull].p.y);
                }
                if(write)
                {
                    static_assert(sizeof(Transform)==sizeof(float)*13);
                    for(int i=0;i<sol.rig.count;++i)
                        anim.write(reinterpret_cast<const char*>(&t[sol.rig.order[i]]),sizeof(Transform));
                }
                ++count;++total;
            }
        }
        if(write)log<<take.name<<"\t"<<count<<"\n";
    }
    if(write)assert(anim.good()&&log.good());
    auto report=[](std::vector<float>& v){
        std::sort(v.begin(),v.end());
        std::printf(" p95=%.1f p99=%.1f max=%.1f",v[v.size()*95/100],v[v.size()*99/100],v.back());
    };
    std::printf("role %d   %d takes   %d frames   wrist",role,int(library.size()),total);
    report(flex);std::printf("   twist");report(turn);
    assert(flex[flex.size()*95/100]<75.f&&turn.back()<85.f);
    assert(maxReach<.0005f&&low>-.005f);
    assert(total==(role==0?1109:role==1?1070:972));
    std::printf("   max stretch=%.1fmm min tip=%.3fm top=%.3fm\n",1000*maxReach,low,high);
}
}
int main(int argc,char** argv)
{
    const char* names[]={"Sakuya","Akaki","Tengu","Raijin"};
    for(int i=0;i<4;++i)run(i,argc==2?std::string(argv[1])+"/"+names[i]:"");
}
