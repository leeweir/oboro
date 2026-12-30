#include "../Source/Oboro/Framing.h"
#include "../Source/Oboro/Spirit.h"
#include <cassert>
#include <vector>
#include <algorithm>
#include <cstdio>
#include <cmath>
using namespace Oboro;
using List=std::vector<float>;
float quantile(List v,float pct){
    std::sort(v.begin(),v.end());
    return v.empty()?0:v[size_t((v.size()-1)*pct)];
}
struct Limb {P pos;Axes rot;};
Limb point(const Joint *j,int k){
    auto& q=j[k];P p={q.x,q.y,q.z};Axes r=Axes::rotate(q.rx,q.ry,q.rz);
    if(!k)return {p,r};
    auto prev=point(j,Parent[k]);return {prev.pos+prev.rot*p,prev.rot*r};
}
// Sweep a summon around the entire ring in both directions, with both
// phone and landscape pullbacks. Test the final eye, not only its pivot.
void scenery(){
    Match m;
    Frame frame{};
    m.cinematic=false;
    m.started=true;
    for(int n=0;n<48;++n){
        m.you.p=dir(n*Pi/24.f)*8.22f;
        m.spiritOrigin=m.you.p;
        for(float angle:{-1.19f,-.852f,0.f,.852f,1.19f}){
            m.camera=n*Pi/24.f+Pi+angle;
            m.spiritDir=dir(m.camera);
            m.oni.p=m.you.p+m.spiritDir*2.32f;
            m.spiritDistance=2.32f;
            for(int k=0;k<=60;++k){
                m.spiritAge=k/60.f;
                frame.build(m);
                const auto* s=frame.stats;
                const V eye{s[Stat::CameraX],s[Stat::CameraZ]},look=dir(s[Stat::CameraYaw]);
                assert(std::isfinite(s[Stat::CameraPitch])&&std::abs(s[Stat::CameraPitch])<1.55f);
                assert(s[Stat::FocusDistance]>.1f&&s[Stat::CameraY]>.4f);
                for(float aspect:{.46f,.76f,1.29f,1.79f}){
                    const auto shot=Framing::fit(s,aspect);
                    const V lens=eye+look.right()*shot.side-look*(cosf(s[Stat::CameraPitch])*shot.back);
                    const float y=s[Stat::CameraY]+sinf(s[Stat::CameraPitch])*shot.back;
                    assert(lens.length()<Frame::clearRadius(y)+.029f);
                    assert(y<Frame::canopy(lens.length())+.035f);
                    assert(shot.vertical>=s[Stat::CameraFov]&&shot.vertical<98);
                }
            }
        }
    }
    SpiritFrame fox{};
    m.spiritAge=.682f;
    fox.build(m);assert(fox.glow>.985f);
    m.lastStand=true;
    m.judgementAge=.19f;
    fox.build(m);assert(fox.glow==0);
}
int main(){
    scenery();
    constexpr float dt=1.f/120;
    for(int run=0;run<3;++run){
        Match game;Frame frame{}; P oldTip{},oldHead{},oldFoot[2]{};game.cinematic=false;
        List slip,cut,boundary,head; float largest=0;int at=0;
        int changes=0;
        for(int i=0;i<1440;++i){
            auto act=game.you.act;
            int hold=0,press=0;float x=0,y=0;
            game.oni.enter(Stagger,30);game.oni.hp=1660;game.poise=0;
            if(run==0){x=i%540<270?.86f:-.86f;y=i%223<110?.35f:-.25f;}
            if(run==1){hold=Strike;if(i%182==120)press=Deflect;if(i%256==42)press=Evade;}
            if(run==2){hold=i%193<90?Heavy:Strike;press=i%193==0?Heavy:0;}
            game.step(dt,x,y,press,hold);frame.build(game);
            auto& j=frame.pose[0];auto edge=frame.bladeEdge(j,0);
            P face=point(j,Head).pos;
            if(i>=6){
                const float jump=(edge.tip-oldTip).length();
                if(jump>largest){largest=jump;at=i;}
                cut.push_back(jump);head.push_back((face-oldHead).length());
                if(act!=game.you.act){boundary.push_back(jump);changes++;}
            }
            for(int k=0;k<2;++k){
                P foot=point(j,k?RFoot:LFoot).pos;
                float dx=foot.x-oldFoot[k].x,dz=foot.z-oldFoot[k].z;
                if(i>8&&foot.y<.107f&&oldFoot[k].y<.107f)slip.push_back(sqrtf(dx*dx+dz*dz)/dt);
                oldFoot[k]=foot;
            }
            oldTip=edge.tip;oldHead=face;game.cues=0;
        }
        // Speeds below the sole threshold include both planted and lifting
        // feet. Check the median during walking, not airborne/dashing poses.
        if(!run){
            assert(slip.size()>1100);
            assert(quantile(slip,.5)<.005f&&quantile(slip,.8)<.06f);
        }else{
            assert(changes>=19);
            assert(quantile(boundary,.5)<.082f);
            assert(quantile(boundary,1)<.24f);
        }
        assert(largest<.75f&&quantile(head,1)<.17f);
        printf("trial %d sole N=%zu 50%% %.4f 80%% %.4f 95%% %.4f, transitions N=%d median %.4f max %.4f, blade max %.4f@%d, head max %.4f\n",
            run,slip.size(),quantile(slip,.5),quantile(slip,.8),quantile(slip,.95),changes,quantile(boundary,.5),quantile(boundary,1),largest,at,quantile(head,1));
    }
}
