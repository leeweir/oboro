#include "../Source/Oboro/OboroSoundState.h"
#include <cassert>
#include <cstdio>

using namespace Oboro;
constexpr float dt=1.f/120;

static void guard()
{
    Match game;
    game.oni.enter(Stagger,100);
    for(int i=0;i<4*120;++i)game.step(dt,0,0,i?0:Deflect,Deflect);
    assert(game.you.act==Guard&&game.you.time>3.9f);
    assert(game.energy>75&&game.energy<80);
    const float stamina=game.energy;
    game.oni.p=game.you.p+V{0,-1.9f};
    game.oni.facing=Pi;
    game.hitPlayer();
    assert(game.you.hp==98&&game.parries==0&&(game.cues&Block));
    assert(std::abs(game.energy-(stamina-24))<.001f);
    game.freeze=0;
    game.step(dt,0,0,0,0);
    assert(game.you.act==Idle);
    game.step(dt,0,0,Deflect,Deflect);
    game.hitPlayer();
    assert(game.parries==1&&game.energy==100);
    Match tired;
    tired.oni.enter(Stagger,100);
    for(int i=0;i<2200;++i)tired.step(dt,0,0,i?0:Deflect,Deflect);
    assert(tired.you.act==Idle&&tired.energy>0&&tired.energy<100);
    // Spending the remainder to absorb a heavy blow must also lower the guard immediately.
    game.energy=32;game.you.time=.4f;
    game.oni.variant=HelmSplitter;
    game.hitPlayer();
    assert(game.energy==0&&game.you.act==Idle);
}

static void edge()
{
    Match game;
    for(int i=0;i<60;i++)for(int j=0;j<90;j++)for(int k=0;k<25;k++)
    {
        game.you.p=dir(i*Pi/30)*(7.f+.11f*k);
        game.you.facing=i*Pi/30;
        game.oni.p=game.you.p+dir(j*Pi/45)*(.234f*(k%9));
        game.limit();
        assert(game.you.p.length()<=8.22001f);
        assert(game.oni.p.length()<=7.84001f);
        assert((game.oni.p-game.you.p).length()>=1.23499f);
    }
}

static void music()
{
    OboroSFX::Timeline audio;
    Match game;
    assert(audio.sync(game,true).start&&audio.phase==OboroSFX::Mist);
    game.started=true;
    auto silent=audio.sync(game,false);
    assert(silent.changed&&!silent.start&&!silent.draw&&audio.phase==OboroSFX::Moon);
    auto resume=audio.sync(game,true);
    assert(!resume.changed&&resume.start&&!resume.draw);
    assert(!audio.sync(game,true).start);
    game.rage=true;
    assert(!audio.sync(game,false).start&&audio.phase==OboroSFX::Blood);
    game.result=-1;
    assert(!audio.sync(game,false).start&&audio.phase==OboroSFX::Resolve);
    assert(audio.sync(game,true).start&&audio.phase==OboroSFX::Resolve);
    assert(!audio.sync(game,false).start&&!audio.sync(game,true).start);
    audio={};
    game.rage=false;game.result=0;
    assert(audio.sync(game,true).draw);
    RainTrace rain;
    assert(audio.contacts(rain)==0);
    for(auto& ring:rain.rings)ring.age=.01f;
    assert(audio.contacts(rain)==31);
    assert(audio.contacts(rain)==0);
    for(auto& ring:rain.rings)ring.age=.6f;
    assert(audio.contacts(rain)==0);
    rain.rings[4].age=0;
    assert(audio.contacts(rain)==16);
}

int main()
{
    edge();
    guard();
    music();
    std::puts("combat invariants passed");
}
