#include "../Source/Oboro/BladeHistory.h"
#include "../Source/Oboro/Spirit.h"
#include "../Source/Oboro/Ruins.h"
#include "../Source/Oboro/RainTrace.h"
#include "../Source/Oboro/OboroPhoto.h"
#include <cstdio>
#include <cmath>
#include <initializer_list>

// The same commands are sent to the UE C++ simulation and the small browser build.
int main(int argc,char**)
{
    Oboro::Match game;
    Oboro::BladeHistory history{};
    Oboro::RainTrace rain{};
    Oboro::Frame frame{},echo{};
    Oboro::Ruins ruins{};
    Oboro::SpiritFrame spirit{};
    constexpr float dt=1.f/120;
    for(int i=0;argc>1||i<4700;++i)
    {
        int pressed=0,held=0;
        float x=0,y=0;
        if(argc>1){
            float a[4];
            if(std::fread(a,sizeof(a),1,stdin)!=1)break;
            x=a[0];y=a[1];pressed=int(a[2]);held=int(a[3]);
        }
        else if(i>=601){
            x=(i%617<148)?.53f:0;
            y=(i%421<66)?-.57f:0;
            if(i%210==68)pressed|=Oboro::Evade;
            if(i%271==37)pressed|=Oboro::Deflect;
            if(i%712==219)pressed|=Oboro::Special;
            if(i%447<365)held|=Oboro::Strike;
        }
        game.step(dt,x,y,pressed,held);
        history.record(game);rain.record(game);
        frame.build(game);spirit.build(game);ruins.build(game);
        if(game.shadowLive())echo.buildEcho(game);
        game.cues=0;
        if(i%20==0){
            for(auto& actor:frame.pose)for(auto& bone:actor)
            {
                for(float value:{bone.x,bone.y,bone.z,bone.rx,bone.ry,bone.rz})
                    if(!std::isfinite(value))return 3;
            }
            for(auto& channel:history.track)for(auto& item:channel)
                if(!std::isfinite(item.tip.x)||item.brightness<0||item.brightness>1.0001)return 4;
            std::fwrite(frame.stats,sizeof(float),Oboro::Frame::StatCount,stdout);
            std::fwrite(frame.pose,sizeof(frame.pose),1,stdout);
            std::fwrite(&spirit,sizeof(spirit),1,stdout);
            for(auto& t:history.track)std::fwrite(&t[0],sizeof(Oboro::BladeStamp),1,stdout);
            std::fwrite(&rain.rings,sizeof(rain.rings),1,stdout);
            std::fwrite(&ruins,sizeof(ruins),1,stdout);
            std::fwrite(echo.pose[1],sizeof(echo.pose[1]),1,stdout);
            Oboro::Orbit orbit;
            orbit.open(game,frame,(i/20)%4);
            orbit.change(.21f,-.015f,-.24f,.105f);
            orbit.apply(frame);
            std::fwrite(frame.stats+Oboro::Stat::CameraX,sizeof(float),Oboro::Stat::CameraFov-Oboro::Stat::CameraX+1,stdout);
        }
    }
    if(argc>1&&(game.result!=1||game.received||game.seals!=2))return 5;
}
