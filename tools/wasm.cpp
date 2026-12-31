#define OBORO_FREESTANDING 1
#include "../Source/Oboro/BladeHistory.h"
#include "../Source/Oboro/Spirit.h"
#include "../Source/Oboro/Ruins.h"
#include "../Source/Oboro/Framing.h"
#include "../Source/Oboro/RainTrace.h"
#include "../Source/Oboro/OboroPhoto.h"
#include "../Source/Oboro/Sigils.h"
using namespace Oboro;
static_assert(sizeof(Joint)==6*sizeof(float)&&__builtin_offsetof(Joint,rx)==3*sizeof(float));
static_assert(__builtin_offsetof(Frame,stats)==2*BoneCount*sizeof(Joint));
static_assert(sizeof(Frame)==2*BoneCount*sizeof(Joint)+Stat::Count*sizeof(float));
static_assert(__builtin_offsetof(SpiritFrame,glow)==SpiritBones*sizeof(Joint));
static_assert(__builtin_offsetof(SpiritFrame,phase)==SpiritBones*sizeof(Joint)+sizeof(float));
static_assert(sizeof(SpiritFrame)==SpiritBones*sizeof(Joint)+2*sizeof(float));
static_assert(sizeof(BladeStamp)==9*sizeof(float)&&__builtin_offsetof(BladeStamp,tip)==3*sizeof(float));
static_assert(__builtin_offsetof(BladeStamp,brightness)==6*sizeof(float));
static_assert(__builtin_offsetof(BladeStamp,age)==7*sizeof(float)&&__builtin_offsetof(BladeStamp,ttl)==8*sizeof(float));
static_assert(sizeof(Ripple)==3*sizeof(float)&&__builtin_offsetof(Ripple,age)==2*sizeof(float));
static Match game;
static Sigils casting;
static_assert(sizeof(Sigil)==sizeof(float)*15);
static Frame frame,reflection;
static SpiritFrame spirit;
static Ruins court;
static BladeHistory history;
static RainTrace rain;
static Orbit lens;
static Framing shot;
static_assert(sizeof(Framing)==sizeof(float)*3);
extern "C" {
unsigned layoutId(){return OBORO_LAYOUT_ID;}
void selectTrial(int code){
    game=Match(Trial::decode(code));reflection=Frame{};history=BladeHistory{};rain=RainTrace{};
    spirit=SpiritFrame{};lens=Orbit{};
}
void restart(){selectTrial(4);}
void practice(int on){game.practice=on!=0;}
void drill(int mode){game.practiceDrill=mode;}
int control(int packed){
    game.input(packed);history.record(game);rain.record(game);
    return game.result?2:game.started?1:0;
}
float startTime(){return game.clock;}
int opening(){return int(game.cinematic);}
void startAt(float t,int opening){game.clock=t;game.cinematic=opening!=0;}
Sigil* glyphs(){return casting.items;}
int glyphCount(){casting.build(game);return casting.count;}
int glyphLimit(){return MaxSigils;}
Ripple* waves(){return &rain.rings[0];}
BladeStamp* ribbon(){return &history.track[0][0];}
void skip(){game.cinematic=false;game.cues=0;}
void advance(float dt,float x,float y,int pressed,int held){game.step(dt,x,y,pressed,held);history.record(game);rain.record(game);}
const int* spiritParents(){return SpiritParent;}
SpiritFrame* companion(){return &spirit;}
Framing* framing(float aspect){shot=Framing::fit(frame.stats,aspect);return &shot;}
Relic* ruins(){return court.parts;}
Joint* echo(){return reflection.pose[1];}
Frame* sample(){frame.build(game);court.build(game);if(game.shadowLive())reflection.buildEcho(game);spirit.build(game);game.cues=0;return &frame;}
const int* parents(){return Parent;}
int bones(){return BoneCount;}
void photo(int target,float x,float y,float zoom,float height)
{
    frame.build(game);
    if(target>=0)lens.open(game,frame,target);
    lens.change(x,y,zoom,height);
    lens.apply(frame);
}
void* memset(void* dst,int c,unsigned long len)
{
    volatile char* p=(volatile char*)dst;
    for(unsigned long n=0;n<len;++n)p[n]=(char)c;
    return dst;
}
void* memcpy(void* dst,const void* src,unsigned long len)
{
    volatile char* p=(volatile char*)dst;
    for(unsigned long n=0;n<len;++n)p[n]=((const char*)src)[n];
    return dst;
}
}
