#pragma once
#include "SwordMath.h"
namespace Oboro
{
enum Lord { Akaki, Tengu, Yuki, Raijin };
enum Rank { Pilgrim, Asura, Abyss };
enum Vow { Free, Gale, Drought, Wrath, Iron };
struct Trial
{
    int boss=Akaki,level=Asura,day=0;
    int vow()const{return day?1+(day/4+day)%4:Free;}
    int code()const{return boss|(level<<2)|(day<<4);}
    static Trial decode(int raw)
    {
        Trial result;
        if(raw<0||raw>1599999)return result;
        result.day=raw>>4;
        result.level=result.day?Asura:minRank((raw>>2)&3);
        result.boss=result.day?(result.day+2)%4:raw&3;
        return result;
    }
    static int minRank(int level){return level<=Abyss?level:Asura;}
    float vitality()const
    {
        return boss==Tengu?1380.f:boss==Yuki?1440.f:boss==Raijin?1710.f:1660.f;
    }
    float tempo()const
    {
        return (level==Pilgrim?1.086f:level==Abyss?.916f:1.f)*(vow()==Gale?.923f:1.f);
    }
    float parry()const{return level==Pilgrim?.284f:level==Abyss?.158f:.219f;}
    float evade()const{return level==Pilgrim?.319f:level==Abyss?.193f:.254f;}
    int damage(int amount)const
    {
        return int(amount*(level==Pilgrim?.789f:level==Abyss?1.31f:1.105f)*(vow()==Wrath?1.143f:1.f)+.5f);
    }
    float regeneration()const{return (level==Pilgrim?31.f:level==Abyss?21.f:25.f)*(vow()==Drought?.769f:1.f);}
    float posture()const{return (level==Pilgrim?1.15f:level==Abyss?.878f:1.f)*(vow()==Iron?.753f:1.f);}
};

// A replay consists only of fixed-step controls. Use the quantized stick
// during the original fight too. There is no state injection on playback.
constexpr int ReplayLimit=120*60*8;
inline int axisByte(float x)
{
    float q=maxf(-1,minf(1,x))*127;
    return int(q+(q<0?-.5f:.5f))&255;
}
inline int packInput(float side,float front,int press,int held)
{
    return (held&31)|((press&31)<<5)|(axisByte(side)<<10)|(axisByte(front)<<18);
}
inline float unpackAxis(int sample,int offset)
{
    const int k=(sample>>offset)&255;
    return (k>=128?k-256:k)*(1.f/127.f);
}
}
