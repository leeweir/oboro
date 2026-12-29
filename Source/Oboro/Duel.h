#pragma once

// Freestanding simulation. Units: metres, seconds, radians. Y is up, forward is -Z.
#if defined(OBORO_FREESTANDING)
extern "C" float sinf(float), cosf(float), atan2f(float,float);
inline float sqrtf(float f) { return __builtin_sqrtf(f); }
#else
#include <cmath>
#endif

namespace Oboro
{
constexpr float Pi = 3.14159265f;
inline float minf(float a,float b){return a<b?a:b;}
inline float maxf(float a,float b){return a>b?a:b;}
inline float sat(float x){return minf(1,maxf(0,x));}
inline float mix(float a,float b,float t){return a+(b-a)*sat(t);}
inline float ease(float x){x=sat(x);return x*x*(3-2*x);}
inline float angleDiff(float a, float b){return atan2f(sinf(b-a),cosf(b-a));}
struct V
{
    float x=0,z=0;
    V operator+(V b)const{return {x+b.x,z+b.z};}
    V operator-(V b)const{return {x-b.x,z-b.z};}
    V operator*(float b)const{return {x*b,z*b};}
    float length()const{return sqrtf(x*x+z*z);}
    V unit()const{return *this*(1/maxf(.0001f,length()));}
    V right()const{return {-z,x};}
    float angle()const{return atan2f(x,-z);}
};
inline V dir(float angle){return {sinf(angle),-cosf(angle)};}
enum Action { Idle, Cut, Dash, Guard, Art, Stagger, Windup, Cleave, Recover, Fallen, Ascend, Recoil };
enum Button { Strike=1, Evade=2, Deflect=4, Special=8 };
enum Cue { Slash=1, Hurt=2, Hit=4, Dodge=8, Parry=16, Cast=32, Tell=64,
           Block=128, Enrage=256, Finish=512, Perfect=1024, Riposte=2048,
           Glint=4096, BreakGuard=8192, Emerge=16384, Draw=32768, Rush=65536, Sheathe=131072 };
struct Fighter
{
    V p, momentum, strideDir;
    float facing=0, hp=100, flash=0, step=0, speed=0;
    Action act=Idle;
    float time=0, duration=0;
    int variant=0;
    bool landed=false, glint=false;
    void enter(Action a,float seconds,int kind=0)
    {act=a; time=0; duration=seconds; landed=false;glint=false; variant=kind;}
    void tick(float dt)
    {time+=dt; flash=maxf(0,flash-dt);speed=mix(speed,0,dt*13);}
    void move(V velocity,float dt)
    {
        p=p+velocity*dt;
        float s=velocity.length();
        step+=s*dt*4.31f;
        if(s>.015f)strideDir=strideDir+(velocity.unit()-strideDir)*sat(dt*16);
        speed=maxf(speed,sat(s*.32f));
    }
    float progress()const{return duration>0?sat(time/duration):0;}
};
constexpr float MaxBoss=890;
constexpr float GuardMinimum=.29f, GuardDrain=6.f;
constexpr float IntroLength=4.3f, ChangeLength=2.35f, EndLength=3.87f;
inline float endingLength(int result){return result>0?EndLength:2.36f;}
enum AttackKind { Sweep, Backcut, HelmSplitter, BloodMoon, Spear };
inline float reach(int kind)
{
    return kind==BloodMoon?4.37f:kind==Spear?3.49f:kind==HelmSplitter?3.21f:2.94f;
}
inline float cleaveAt(int kind){return kind==Spear?.131f:.151f;}
struct Match
{
    Fighter you,oni;
    float energy=100,focus=100,clock=0,elapsed=0,freeze=0,camera=0;
    float wait=0,chainWindow=0,queueTime=0,cooldown=0,guardLock=0,reward=0;
    float parryFX=0,change=0,endTime=0,slow=1,scoreTime=0,comboTime=0;
    float buffered[3]={},invincible=0,poise=0;
    int chain=0,attackNo=0,cues=0,combo=0,best=0,lastDamage=0;
    int result=0,parries=0,evades=0,artCasts=0,received=0,succession=0;
    bool started=false,rage=false,cinematic=true;
    V contact,retreat,spiritOrigin,spiritDir;
    float spiritAge=90,spiritDistance=0;
    Match()
    {
        you.p={-1.38f,4.55f}; oni.p={1.13f,-2.48f};
        you.facing=(oni.p-you.p).angle();
        oni.facing=you.facing-Pi;
        oni.hp=MaxBoss;
    }
    void limit()
    {
        V d=oni.p-you.p;
        if(d.length()<1.26f)
        {
            V push=(d.length()<.001f?dir(you.facing):d.unit())*((1.26f-d.length())*.5f);
            you.p=you.p-push;oni.p=oni.p+push;
        }
        constexpr float bossRadius=7.84f, playerRadius=8.22f, gap=1.235f;
        if(oni.p.length()>bossRadius)oni.p=oni.p.unit()*bossRadius;
        if(you.p.length()>playerRadius)you.p=you.p.unit()*playerRadius;
        d=oni.p-you.p;
        if(d.length()<gap)
        {
            const V separation=(d.length()<.001f?dir(you.facing):d.unit())*gap;
            oni.p=you.p+separation;
            if(oni.p.length()>bossRadius)
            {
                // Translate the pair inward together, preserving their separation.
                oni.p=oni.p.unit()*bossRadius;
                you.p=oni.p-separation;
            }
        }
    }
    void eclipse()
    {
        rage=true;cues|=Enrage;change=.0001f;
        // A radial pressure wave opens the arena again even if the fighters were at the edge.
        retreat=(you.p-oni.p).unit();
        oni.enter(Ascend,ChangeLength);you.enter(Recoil,ChangeLength);
        oni.facing=retreat.angle();you.facing=retreat.angle()+Pi;
        attackNo=0;succession=0;poise=0;wait=.15f;
        focus=minf(100,focus+22);energy=100;reward=0;
        queueTime=0;parryFX=0;
        freeze=.096f;
    }
    void hitOni(int amount,float stun)
    {
        const bool armoured=oni.act==Windup||oni.act==Cleave;
        if(stun<.28f&&armoured)amount=int(amount*.57f+.5f);
        // A break in the guard opens a short punish window. Heavy attacks count more.
        if(stun<.28f&&!armoured&&oni.act!=Stagger)
        {
            poise+=amount;
            if(poise>=100){stun=.47f;poise=0;cues|=BreakGuard;}
        }
        amount=amount<int(oni.hp)?amount:int(oni.hp);
        oni.hp=maxf(0,oni.hp-float(amount));oni.flash=.157f;
        contact=oni.p+(you.p-oni.p).unit()*.47f;
        cues|=Hit;lastDamage=amount;++combo;comboTime=2.1f;
        best=best<combo?combo:best;
        focus=minf(100,focus+(you.act==Art?0:6));
        freeze=amount>=28?.093f:.047f;
        if(stun>0 && (oni.act==Idle||oni.act==Recover||stun>.29f))
        {
            oni.enter(Stagger,stun);wait=.037f;
            oni.momentum=(oni.p-you.p).unit()*minf(3.2f,stun*7);
        }
        if(!rage&&oni.hp<=MaxBoss*.51f&&oni.hp>0)eclipse();
    }
    void hitPlayer()
    {
        V dv=you.p-oni.p;
        const int kind=oni.variant;
        const bool peril=kind==BloodMoon;
        if(dv.length()>reach(kind))return;
        const float diff=angleDiff(oni.facing,dv.angle());
        const float spread=kind==Spear?.60f:kind==HelmSplitter?.87f:1.42f;
        if(!peril&&(diff>spread||diff< -spread))return;
        if(you.act==Art||invincible>0)return;
        if(you.act==Dash&&you.time<.312f)
        {
            cues|=Perfect;focus=minf(100,focus+20);reward=1;freeze=.041f;
            ++evades;parryFX=.33f;invincible=.27f;return;
        }
        contact=you.p-dv.unit()*.43f;
        if(!peril&&you.act==Guard&&you.time<=.266f)
        {
            ++parries;
            parryFX=.612f;reward=1.33f;focus=minf(100,focus+25);energy=100;
            hitOni(kind==HelmSplitter?36:23,.91f);cues|=Parry;freeze=.119f;guardLock=0;
            if(!change)contact=you.p-dv.unit()*.66f;
            return;
        }
        int damage=peril?29:kind==HelmSplitter?24:kind==Spear?21:16;
        if(!peril&&you.act==Guard&&energy>=24)
        {
            energy-=kind==HelmSplitter?34:24;
            energy=maxf(0,energy);
            if(energy<=0)you.enter(Idle,0);
            damage=kind==HelmSplitter?5:2;cues|=Block;
            you.p=you.p+dv.unit()*.207f;
        }
        else
        {
            you.enter(Stagger,peril?.45f:.352f);you.momentum=dv.unit()*(peril?8.f:4.91f);
            combo=0;cues|=Hurt;you.flash=.253f;++received;
            invincible=.38f;
        }
        you.hp=maxf(0,you.hp-damage);focus=minf(100,focus+12);freeze=.074f;
    }
    void buffer(int pressed)
    {
        if(pressed&Strike)queueTime=.243f;
        if(pressed&Evade)buffered[0]=.169f;
        if(pressed&Deflect)buffered[1]=.161f;
        if(pressed&Special)buffered[2]=.233f;
    }
    void clearBuffer()
    {for(float& b:buffered)b=0;queueTime=0;}
    void player(float dt,V input,int held)
    {
        Fighter& f=you;
        V diff=oni.p-f.p;
        float distance=diff.length();
        V aim=diff.unit();
        if(f.act!=Idle&&f.act!=Guard&&f.time>=f.duration)f.enter(Idle,0);
        bool free=f.act==Idle||f.act==Guard||(f.act==Cut&&f.progress()>.56f);
        if(buffered[0]>0&&energy>=24&&cooldown<=0&&f.act!=Art&&f.act!=Stagger)
        {
            f.enter(Dash,.381f);f.momentum=input.length()>.1f?input.unit():aim*(-1);
            cues|=Dodge;cooldown=.536f;energy-=24;clearBuffer();
        }
        else if(free&&buffered[2]>0&&focus>=100)
        {
            f.enter(Art,.973f);f.facing=diff.angle();focus=0;clearBuffer();
            spiritOrigin=you.p;spiritDir=aim;spiritAge=0;spiritDistance=distance;
            cues|=Cast;++artCasts;
        }
        else if((free||f.act==Cut)&&buffered[1]>0&&guardLock<=0)
        {
            // Only a new press opens a parry window. Holding never resets f.time.
            f.enter(Guard,GuardMinimum);guardLock=.437f;clearBuffer();
        }
        else if(free&&(queueTime>0||(held&Strike))&&
                (f.act!=Cut||f.progress()>.858f)&&
                (f.act!=Guard||!(held&Deflect)||reward>0)&&
                (f.act!=Guard||f.time>.286f||reward>0))
        {
            if(chainWindow<=0)chain=0;
            f.enter(Cut,chain==2?.603f:.434f,chain);
            chain=(chain+1)%3;chainWindow=.91f;queueTime=0;
            f.facing=diff.angle();
        }
        if(f.act!=Stagger&&f.act!=Dash)
            f.facing+=angleDiff(f.facing,diff.angle())*sat(16*dt);
        switch(f.act)
        {
            case Idle:f.move(input*4.91f,dt);break;
            case Guard:
                f.move(input*1.7f,dt);
                if(f.time>GuardMinimum)
                {
                    if(held&Deflect)energy=maxf(0,energy-GuardDrain*dt);
                    if(!(held&Deflect)||energy<=0)f.enter(Idle,0);
                }
                break;
            case Dash:
                f.p=f.p+f.momentum*(dt*16.1f*(1-f.progress())*(1-f.progress()*.46f));break;
            case Stagger:f.p=f.p+f.momentum*(dt*(1-f.progress()));break;
            case Cut:
            case Art:
            {
                bool special=f.act==Art;
                float u=f.progress(),trigger=special?.474f:.394f;
                f.p=f.p+input*(1.19f*dt);
                if(u<trigger&&distance>1.764f)
                    f.p=f.p+aim*minf(distance-1.764f,(special?13.47f:6.43f)*dt);
                if(!f.landed&&u>=trigger)
                {
                    cues|=Slash;f.landed=true;
                    if(distance<(special?4.83f:2.842f))
                    {
                        int damage=special?84:(f.variant==2?23:14);
                        if(!special&&reward>0){damage+=28;reward=0;cues|=Riposte;}
                        hitOni(damage,special?.624f:(f.variant==2?.136f:0));
                    }
                }
                break;
            }
            default:break;
        }
    }
    int nextAttack()const
    {
        constexpr int opening[]={Sweep,Backcut,HelmSplitter,Sweep,HelmSplitter,Spear,Backcut,Sweep};
        constexpr int eclipsePattern[]={Spear,Sweep,BloodMoon,Backcut,HelmSplitter,BloodMoon,Spear,HelmSplitter};
        return rage?eclipsePattern[attackNo%8]:opening[attackNo%8];
    }
    void windup(int kind,bool quick)
    {
        float t=(kind==BloodMoon?1.145f:kind==HelmSplitter?1.018f:kind==Spear?.873f:.734f);
        ++attackNo;
        oni.enter(Windup,t*(quick?.715f:rage&&kind!=BloodMoon?.86f:1.f),kind);
        cues|=Tell;
    }
    void enemy(float dt)
    {
        Fighter& f=oni;
        V diff=you.p-f.p;
        float distance=diff.length();
        if(f.act==Idle||(f.act==Windup&&f.progress()<.695f))
            f.facing+=angleDiff(f.facing,diff.angle())*sat(dt*11);
        switch(f.act)
        {
            case Idle:
            {
                int kind=nextAttack();
                float stop=kind==Spear?6.48f:kind==BloodMoon?3.61f:3.13f;
                if(distance>stop)f.move(diff.unit()*(rage?3.85f:2.61f),dt);
                else if(wait>0)
                    f.move(diff.unit().right()*(attackNo%2?1.69f:-1.44f)-diff.unit()*.49f,dt);
                else windup(kind,false);
                break;
            }
            case Stagger:
                f.p=f.p+f.momentum*(dt*(1-f.progress()));
                if(f.progress()>=1){f.enter(Idle,0);succession=0;}
                break;
            case Windup:
                if(!f.glint&&f.duration-f.time<.107f){f.glint=true;cues|=Glint;}
                if(f.variant==Spear&&f.progress()<.43f&&distance<4.65f)
                    f.p=f.p-diff.unit()*(dt*4.7f);
                if(f.progress()>=1)
                {
                    f.enter(Cleave,f.variant==BloodMoon?.596f:.404f,f.variant);
                    if(f.variant==Spear)cues|=Rush;
                }
                break;
            case Cleave:
                if(f.time<cleaveAt(f.variant)&&distance>1.574f)
                    f.p=f.p+dir(f.facing)*minf(distance-1.574f,dt*(f.variant==Spear?31.7f:f.variant==BloodMoon?2.97f:10.83f));
                if(f.time>=cleaveAt(f.variant)&&!f.landed)
                {f.landed=true;cues|=Slash;hitPlayer();}
                if(f.act==Cleave&&f.progress()>=1)f.enter(Recover,rage?.341f:.559f,f.variant);
                break;
            case Recover:
                if(f.progress()>=1)
                {
                    if(rage&&!succession&&distance<3.66f&&(f.variant==Spear||f.variant==Backcut))
                    {succession=1;windup(nextAttack(),true);}
                    else {f.enter(Idle,0);wait=rage?.179f:.384f;succession=0;}
                }
                break;
            default:break;
        }
    }
    void step(float realDt,float x,float forward,int pressed,int held)
    {
        if(result)
        {
            if(result>0&&endTime<2.93f&&endTime+realDt>=2.93f)cues|=Sheathe;
            endTime+=realDt;
            slow=.077f+.923f*ease((endTime-.513f)/.803f);
            float dt=realDt*slow;
            clock+=dt;spiritAge+=dt;you.tick(dt);oni.tick(dt);
            return;
        }
        if(!started)
        {
            if(x*x+forward*forward<.01f&&!pressed&&!held)
            {
                if(cinematic&&clock<.89f&&clock+realDt>=.89f)cues|=Draw;
                clock+=realDt;
                if(clock>=IntroLength)cinematic=false;
                return;
            }
            cinematic=false;started=true;
        }
        elapsed+=realDt;
        buffer(pressed);
        if(freeze>0){freeze-=realDt;slow=0;return;}
        slow=parryFX>0?.329f+.671f*ease(1-parryFX/.43f):1.f;
        parryFX=maxf(0,parryFX-realDt);
        if(you.act==Art&&you.progress()>.19f&&you.progress()<.64f)slow=minf(slow,.681f);
        const float dt=realDt*slow;
        clock+=dt;scoreTime+=dt;spiritAge+=dt;
        you.tick(dt);oni.tick(dt);
        if(change>0)
        {
            change+=dt;
            if(change<1.52f)clearBuffer();
            const float rush=1-ease((change-.218f)/.87f);
            V center=(you.p+oni.p)*.5f;
            float distance=(you.p-oni.p).length();
            if(distance<6.82f)
            {
                you.p=you.p+retreat*(dt*rush*4.34f);
                oni.p=oni.p-retreat*(dt*rush*3.27f);
            }
            you.p=you.p-center*(dt*.892f);oni.p=oni.p-center*(dt*.892f);
            if(change>=ChangeLength)
            {
                you.enter(Idle,0);oni.enter(Idle,0);change=0;combo=0;cues|=Emerge;
                cooldown=0;guardLock=0;invincible=.126f;
            }
        }
        else
        {
            wait-=dt;queueTime-=dt;cooldown-=dt;guardLock-=dt;reward-=dt;chainWindow-=dt;
            invincible-=dt;poise=maxf(0,poise-7*dt);
            comboTime-=dt;if(comboTime<=0)combo=0;
            if(cooldown<=0&&you.act!=Guard)energy=minf(100,energy+dt*26);
            V input=dir(camera)*forward+dir(camera).right()*x;
            if(input.length()>1)input=input.unit();
            player(dt,input,held);
            if(oni.hp>0&&!change)enemy(dt);
            for(float& b:buffered)b-=dt;
        }
        limit();
        float d=(oni.p-you.p).length();
        float goal=(oni.p-you.p).angle()-mix(.924f,.344f,(d-1.54f)/5.91f);
        camera+=angleDiff(camera,goal)*sat(dt*6.43f);
        if(you.hp<=0||oni.hp<=0)
        {
            result=oni.hp<=0?1:-1;cues|=Finish;
            (result>0?oni:you).enter(Fallen,1.237f);
            parryFX=0;
        }
    }
};
}

