// No network or rendering dependencies. Use precisely the same fixed-step
// rules as the two clients. Skip animation, which is downstream of hit tests.
#define OBORO_FREESTANDING 1
#include "../Source/Oboro/Duel.h"

using namespace Oboro;
static int stream[ReplayLimit];
static int report[6];
extern "C" {
int* controls(){return stream;}
int* replay(int code,int frames)
{
    auto trial=Trial::decode(code);
    if(code!=trial.code()||frames<1||frames>ReplayLimit)return nullptr;
    Match game(trial);
    for(int k=0;k<frames;k++)
    {
        int key=stream[k];
        if((unsigned)key>=1u<<26||((key>>10)&255)==128||((key>>18)&255)==128)return nullptr;
        game.simulate(1.f/120,unpackAxis(key,10),unpackAxis(key,18),(key>>5)&31,key&31);
        if(!game.started||(game.result&&k+1!=frames))return nullptr;
    }
    if(!game.result)return nullptr;
    report[0]=game.result;report[1]=game.parries;report[2]=game.received;
    report[3]=game.best;report[4]=game.evades;report[5]=game.draws;
    return report;
}
void* memset(void* dst,int c,unsigned long count)
{
    volatile char* p=(volatile char*)dst;
    for(unsigned long i=0;i<count;i++)p[i]=(char)c;
    return dst;
}
void* memcpy(void* dest,const void* src,unsigned long count)
{
    volatile char* p=(volatile char*)dest;
    for(unsigned long i=0;i<count;i++)p[i]=((const char*)src)[i];
    return dest;
}
}
