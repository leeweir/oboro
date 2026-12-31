#pragma once
#include "Footwork.h"
#include "Trial.h"

namespace Oboro
{
enum Action { Idle, Cut, Dash, Guard, Art, Stagger, Windup, Cleave, Recover, Fallen, Ascend, Recoil,
              Prepare, Iaido, StepCounter, Impale, Kneel, LastCut, Invoke };
enum Button { Strike=1, Evade=2, Deflect=4, Special=8, Heavy=16 };
enum Cue { Slash=1, Hurt=2, Hit=4, Dodge=8, Parry=16, Cast=32, Tell=64,
           Block=128, Enrage=256, Finish=512, Perfect=1024, Riposte=2048,
           Glint=4096, BreakGuard=8192, Emerge=16384, Draw=32768, Rush=65536, Sheathe=131072,
           Quickdraw=262144, Sever=524288, Mikiri=1048576, Rift=2097152,
           EchoStrike=4194304, Judgement=8388608 };
// The cue field crosses the JS ABI as a float. Never exceed the 24-bit mantissa.
static_assert((Judgement<<1)==(1<<24));
struct Stance
{
    V p, momentum, strideDir;
    float facing=0, hp=100, flash=0, step=0, speed=0;
    Action act=Idle;
    float time=0, duration=0;
    int variant=0;
    int moveID=0;
    bool landed=false, glint=false;
    float progress()const{return duration>0?sat(time/duration):0;}
};
struct Fighter : Stance
{
    Stance previous,interrupted;
    float interruption=1;
    bool olderIntro=false,olderFeint=false;
    Footwork feet;
    float blendTime=1,blendSpan=.1f;
    bool fromIntro=false,wasFeint=false;
    void enter(Action a,float seconds,int kind=0)
    {++moveID;act=a; time=0; duration=seconds; landed=false;glint=false; variant=kind;}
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
    void animate(const Stance& before,float dt,float scale,bool opening,bool feigned,float width=1)
    {
        if(before.moveID!=moveID)
        {
            interruption=ease(blendTime/blendSpan);
            if(interruption<1)
            {
                interrupted=previous;olderIntro=fromIntro;olderFeint=wasFeint;
            }
            previous=before;blendTime=0;fromIntro=opening;wasFeint=feigned;
            blendSpan=act==Guard?.083f:act==Dash?.097f:act==Cleave?.049f:act==Cut?.111f:
                      act==Stagger?.083f:act==LastCut?.133f:act==Idle?.186f:.119f;
        }
        blendTime=minf(1,blendTime+dt);
        if(dt<=0)return;
        const bool freeStep=act==Idle||act==Guard||act==Prepare||act==Windup||act==Recover||
                            act==Kneel||act==Cut||act==Cleave||act==Stagger||act==Invoke||
                            act==Dash||act==Art||act==Iaido||act==Impale||act==StepCounter||act==LastCut;
        feet.update(before.p,p,facing,dt,scale,freeStep,act==Kneel,act==Prepare,width);
    }
};
constexpr float MaxBoss=1660;
constexpr float BloodThreshold=.704f, MirrorThreshold=.283f;
constexpr float DrawLength=.644f, BreakLength=1.57f, MirrorLength=3.14f;
constexpr float ShadowDelay=.989f, ShadowWidth=.96f, ShadowFade=.443f;
constexpr float LastLength=1.617f, LastImpact=.641f;
constexpr int SealCount=2;
constexpr float GuardMinimum=.29f, GuardDrain=6.f;
constexpr float IntroLength=4.3f, ChangeLength=2.35f, EndLength=3.87f;
inline float endingLength(int result){return result>0?EndLength:2.36f;}
enum AttackKind { Sweep, Backcut, HelmSplitter, BloodMoon, Spear };
// Each supernatural arm owns a move. Destroying it retires that move from
// the pool and removes its follow-up. The two real hands retain the red spin.
inline int armOf(int attack)
{
    return attack==Spear?0:attack==HelmSplitter?1:attack==Sweep?2:attack==Backcut?3:-1;
}
inline float reach(int kind)
{
    return kind==BloodMoon?4.37f:kind==Spear?3.49f:kind==HelmSplitter?3.21f:2.94f;
}
inline float cleaveAt(int kind){return kind==Spear?.131f:.151f;}
struct Match
{
    Trial trial;
    Fighter you,oni;
    V originMark,centreMark,markLine;
    int invocations=0,volley=0,avoided=0;
    float burstAge=9;
    float maximum()const{return trial.vitality();}
    float secondPhase()const{return trial.boss==Akaki?BloodThreshold:.558f;}
    float energy=100,focus=100,clock=0,elapsed=0,freeze=0,camera=0;
    float wait=0,chainWindow=0,queueTime=0,cooldown=0,guardLock=0,reward=0;
    float parryFX=0,change=0,endTime=0,slow=1,scoreTime=0,comboTime=0;
    float buffered[4]={},invincible=0,poise=0;
    int chain=0,attackNo=0,cues=0,combo=0,best=0,lastDamage=0;
    int result=0,parries=0,evades=0,artCasts=0,received=0,succession=0;
    bool started=false,rage=false,cinematic=true;
    // Blade and guard. The AI only observes completed exchanges, never raw input.
    float fracture[4]={-1,-1,-1,-1};
    float charge=0,breakTime=0,breakAge=9,severAge=9,stepAge=9,bindAge=9,flankAge=9;
    int lastArm=-1,armMask=15,preferred=0,habits=0,lastAttack=-1,executions=0,draws=0;
    bool feint=false,mirror=false,lastStand=false,practice=false;
    V contact,retreat,spiritOrigin,spiritDir;
    V echoTarget,echoAxis,centre,endingDir;
    float echoAge=9,realmTime=0,finalTime=0,judgementAge=0,rainStop=0;
    int seals=0,echoes=0;
    bool shadowMiss=false,strikeHeld=false;
    float transformation()const{return mirror?MirrorLength:ChangeLength;}
    float realm()const
    {
        return mirror?ease((realmTime-.398f)/1.71f)*(result>0?1-ease((endTime-.221f)/1.636f):1.f):0;
    }
    float afterglow()const{return result>0?ease((endTime-.687f)/1.526f):0;}
    float monochrome()const
    {
        return lastStand?ease(judgementAge/.52f)*(result?1-ease(endTime/.921f):1.f):0;
    }
    bool shadowLive()const{return echoAge<ShadowDelay+ShadowFade;}
    float chargeLevel()const{return you.act==Prepare?sat(you.time/DrawLength):you.act==Iaido?charge:0.f;}
    bool heldByFox()const{return bindAge<1.52f;}
    float lostArmSize()const{return 1-ease((severAge-.236f)/.331f);}
    float armSize(int n)const{return trial.boss!=Akaki?1.f:(armMask&(1<<n))?1.f:n==lastArm?lostArmSize():0.f;}
    int activeArm()const
    {
        if(trial.boss!=Akaki||!rage||change||lastStand||result||(oni.act!=Windup&&oni.act!=Cleave))return -1;
        const int arm=armOf(oni.variant);
        return arm>=0&&(armMask&(1<<arm))?arm:-1;
    }
    float spiritAge=90,spiritDistance=0;
    Match() : Match(Trial{}) {}
    explicit Match(Trial selection) : trial(selection)
    {
        you.p={-1.38f,4.55f}; oni.p={1.13f,-2.48f};
        you.facing=(oni.p-you.p).angle();
        oni.facing=you.facing-Pi;
        oni.hp=maximum();
        if(trial.boss!=Akaki)armMask=0;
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
    void remember(int response)
    {
        habits=response==preferred?habits+1:1;
        preferred=response;
    }
    static V monument(int index)
    {
        return dir((.21f+.5f*index)*Pi)*9.46f;
    }
    void shatter(V at,float radius)
    {
        for(int i=0;i<4;++i)
            if(fracture[i]<0&&(monument(i)-at).length()<radius)fracture[i]=0;
    }
    void sever()
    {
        const int arm=activeArm();
        if(arm<0)return;
        if(fracture[arm]<0)fracture[arm]=0;
        lastArm=arm;armMask&=~(1<<arm);severAge=0;
        cues|=Sever;
    }
    void eclipse()
    {
        if(rage){mirror=true;cues|=Rift;realmTime=0;rainStop=clock+1.19f;}
        else {rage=true;cues|=Enrage;}
        change=.0001f;
        retreat=(you.p-oni.p).unit();
        oni.enter(Ascend,transformation());you.enter(Recoil,transformation());
        oni.facing=retreat.angle();you.facing=retreat.angle()+Pi;
        attackNo=0;succession=0;poise=0;wait=.15f;lastAttack=-1;
        focus=minf(100,focus+22);energy=100;reward=0;
        clearBuffer();parryFX=0;breakTime=0;bindAge=9;feint=false;
        freeze=.096f;
    }
    void summonEcho()
    {
        if(!mirror||shadowLive()||lastStand)return;
        // Lock to the footprint at the real strike. Neither tracking nor the
        // player's facing can bend this line once it is visible in the water.
        echoTarget=you.p;
        echoAxis=(you.p-oni.p).unit();
        echoAge=0;shadowMiss=false;++echoes;
    }
    void judgement()
    {
        if(oni.hp>1||lastStand||you.hp<=0)return;
        if(trial.boss==Akaki&&(!mirror||seals<SealCount))return;
        if(echoAge<ShadowDelay)return;
        lastStand=true;judgementAge=0;finalTime=0;breakTime=0;echoAge=9;
        parryFX=0;freeze=0;bindAge=9;reward=0;clearBuffer();feint=false;
        endingDir=(oni.p-you.p).unit();
        // Bring the final tableau inside the lantern ring for every kill angle.
        centre=endingDir*(-1.14f);
        oni.enter(Kneel,1);you.enter(Prepare,DrawLength);
        you.facing=endingDir.angle();oni.facing=you.facing+Pi;
    }
    void conclude(float dt,int pressed)
    {
        // Committed once, entirely on player input. A held combo does not fire
        // the finisher, even if it delivered the last point of damage.
        elapsed+=dt;judgementAge+=dt;clock+=dt*.247f;slow=.247f;spiritAge+=dt;
        you.tick(dt);oni.tick(dt);
        if(!finalTime)
        {
            const float pull=sat(dt*8.7f);
            you.p=you.p+(centre-endingDir*2.54f-you.p)*pull;
            oni.p=oni.p+(centre+endingDir*.37f-oni.p)*pull;
            if(judgementAge>.462f&&((pressed&Strike)||judgementAge>10.f))
            {
                finalTime=.0001f;you.enter(LastCut,LastLength);cues|=Quickdraw;
            }
            return;
        }
        const float previous=finalTime;
        finalTime+=dt;
        const float pass=ease((finalTime-.391f)/.456f);
        const float skim=sinf(Pi*pass);
        you.p=centre+endingDir*mix(-2.54f,2.677f,pass)+endingDir.right()*(.854f*skim);
        oni.p=centre+endingDir*.37f;
        if(previous<LastImpact&&finalTime>=LastImpact)
        {
            contact=oni.p;cues|=Judgement|Slash;oni.flash=.31f;oni.hp=0;
            ++executions;lastDamage=1;
        }
        if(finalTime>=LastLength)
        {
            result=1;cues|=Finish;oni.enter(Fallen,1.237f);you.enter(Idle,0);
        }
    }
    void hitOni(int amount,float stun,float pressure=0)
    {
        const bool armoured=oni.act==Windup||oni.act==Cleave||casting();
        if(stun<.28f&&armoured)amount=int(amount*.57f+.5f);
        const bool execute=you.act==Impale;
        if(casting())
        {
            // A ward may be weakened, but its telegraphed pattern is never
            // silently cancelled by an ordinary hit.
            poise=minf(99,poise+.207f*amount);
            stun=0;
        }
        else if(breakTime<=0&&!execute)
        {
            poise=minf(100,poise+trial.posture()*(pressure>0?pressure:(armoured?.31f:.48f)*amount));
            if(poise>=100)
            {
                stun=BreakLength;breakAge=0;breakTime=BreakLength;cues|=BreakGuard;
            }
        }
        else if(!execute)stun=0;
        // Carry no damage across a transformation. Even a perfect riposte must
        // play both stages, and the last hit belongs to the player's final cut.
        const float floorHP=!rage?float(int(maximum()*secondPhase())):
            trial.boss==Akaki&&!mirror?float(int(maximum()*MirrorThreshold)):1.f;
        amount=int(minf(float(amount),maxf(0,oni.hp-floorHP)));
        oni.hp-=float(amount);oni.flash=.157f;
        contact=oni.p+(you.p-oni.p).unit()*.47f;
        cues|=Hit;lastDamage=amount;
        if(amount>0){++combo;comboTime=2.1f;best=best<combo?combo:best;}
        focus=minf(100,focus+(you.act==Art?0:6));
        freeze=amount>=28?.093f:.047f;
        if(stun>0&&(oni.act==Idle||oni.act==Recover||stun>.29f))
        {
            oni.enter(breakTime>0?Kneel:Stagger,stun);wait=.037f;
            oni.momentum=(oni.p-you.p).unit()*minf(3.2f,stun*7);
            feint=false;
        }
        if(oni.hp<=floorHP)
        {
            if(!rage||(trial.boss==Akaki&&!mirror))eclipse();
            else judgement();
        }
    }
    void wound(int damage,V push,bool heavy)
    {
        you.enter(Stagger,heavy?.45f:.352f);you.momentum=push*(heavy?8.f:4.91f);
        combo=0;cues|=Hurt;you.flash=.253f;++received;
        invincible=.38f;clearBuffer();remember(0);
        you.hp=maxf(0,you.hp-trial.damage(damage));focus=minf(100,focus+12);freeze=.074f;
    }
    void shadow(float dt)
    {
        if(!shadowLive())return;
        float previous=echoAge;echoAge+=dt;
        if(previous>=ShadowDelay||echoAge<ShadowDelay)return;
        cues|=EchoStrike;
        const V lateral=echoAxis.right();
        const float offset=(you.p-echoTarget).dot(lateral);
        shadowMiss=offset>ShadowWidth||offset< -ShadowWidth;
        if(shadowMiss)
        {
            if(seals<SealCount)++seals;
            cues|=Perfect;reward=1.24f;energy=minf(100,energy+22);
            focus=minf(100,focus+19);++evades;parryFX=.29f;
            contact=you.p;judgement();
        }
        else
        {
            // The reflection cuts the entire marked lane, including a backstep,
            // guard or a stationary spell. Only stepping off the mark is safe.
            contact=you.p;wound(19,echoAxis,true);
        }
    }
    void hitPlayer()
    {
        V dv=you.p-oni.p;
        const int kind=oni.variant;
        const bool peril=kind==BloodMoon;
        summonEcho();
        if(dv.length()>reach(kind))return;
        const float diff=angleDiff(oni.facing,dv.angle());
        const float spread=kind==Spear?.60f:kind==HelmSplitter?.87f:1.42f;
        if(!peril&&(diff>spread||diff< -spread))return;
        if(you.act==Art||invincible>0)return;
        if(you.act==Dash&&you.time<trial.evade())
        {
            if(kind==Spear&&you.momentum.dot(dv.unit())<-.43f)
            {
                ++parries;stepAge=0;cues|=Mikiri|Parry;remember(Deflect);
                sever();you.enter(StepCounter,.613f);you.facing=(oni.p-you.p).angle();
                energy=100;focus=minf(100,focus+32);reward=1.51f;
                hitOni(55,1.032f,58);contact=you.p-dv.unit()*.421f;
                parryFX=.54f;invincible=.51f;freeze=.137f;
            }
            else
            {
                cues|=Perfect;focus=minf(100,focus+20);reward=1;freeze=.041f;
                ++evades;parryFX=.33f;invincible=.27f;remember(Evade);
            }
            return;
        }
        contact=you.p-dv.unit()*.43f;
        if(!peril&&you.act==Guard&&you.time<=trial.parry())
        {
            ++parries;remember(Deflect);sever();
            parryFX=.612f;reward=1.33f;focus=minf(100,focus+25);energy=100;
            hitOni(kind==HelmSplitter?36:23,.91f,kind==HelmSplitter?42:33);
            cues|=Parry;freeze=.119f;guardLock=0;
            if(!change)contact=you.p-dv.unit()*.66f;
            return;
        }
        if(!peril&&you.act==Guard&&energy>=24)
        {
            energy=maxf(0,energy-(kind==HelmSplitter?34:24));
            if(energy<=0)you.enter(Idle,0);
            const int damage=kind==HelmSplitter?5:2;cues|=Block;remember(0);
            you.p=you.p+dv.unit()*.207f;
            you.hp=maxf(0,you.hp-damage);focus=minf(100,focus+12);freeze=.074f;
        }
        else wound(peril?29:kind==HelmSplitter?24:kind==Spear?21:16,dv.unit(),peril);
    }
    void buffer(int pressed)
    {
        if(pressed&Strike)queueTime=.243f;
        if(pressed&Evade)buffered[0]=.169f;
        if(pressed&Deflect)buffered[1]=.161f;
        if(pressed&Special)buffered[2]=.233f;
        if(pressed&Heavy)buffered[3]=.284f;
    }
    void clearBuffer()
    {for(float& b:buffered)b=0;queueTime=0;}
    void player(float dt,V input,int held)
    {
        Fighter& f=you;
        V diff=oni.p-f.p;
        float distance=diff.length();
        V aim=diff.unit();
        if(f.act!=Idle&&f.act!=Guard&&f.act!=Prepare&&f.time>=f.duration)f.enter(Idle,0);
        const bool free=f.act==Idle||f.act==Guard||(f.act==Cut&&f.progress()>.56f);
        const bool mobile=f.act!=Art&&f.act!=Stagger&&f.act!=Impale&&f.act!=StepCounter;
        if(buffered[0]>0&&energy>=24&&cooldown<=0&&mobile)
        {
            V velocity=input.length()>.1f?input.unit():aim*(-1);
            // The camera is offset over the shoulder. A deliberate forward
            // dash meets a thrust head-on instead of glancing off its axis.
            if(oni.variant==Spear&&(oni.act==Windup||oni.act==Cleave)&&
               input.dot(dir(camera))>.68f&&velocity.dot(aim)>.424f)
                velocity=aim;
            const float along=aim.dot(velocity),across=aim.right().dot(velocity);
            f.enter(Dash,.381f,along>.712f?1:along<-.712f?0:across>0?3:2);
            f.momentum=velocity;
            cues|=Dodge;cooldown=.536f;energy-=24;clearBuffer();
        }
        else if(breakTime>0&&queueTime>0&&distance<4.63f&&(free||f.act==Cut||f.act==Prepare))
        {
            f.enter(Impale,.837f);f.facing=diff.angle();clearBuffer();
            oni.enter(Kneel,.986f);breakTime=0;poise=0;reward=0;
            ++executions;invincible=.672f;energy=100;
        }
        else if(free&&buffered[2]>0&&focus>=100)
        {
            f.enter(Art,.973f);f.facing=diff.angle();focus=0;clearBuffer();
            spiritOrigin=you.p;spiritDir=aim;spiritAge=0;spiritDistance=distance;
            cues|=Cast;++artCasts;
        }
        else if((free||f.act==Cut||f.act==Prepare)&&buffered[1]>0&&guardLock<=0)
        {
            // Only a new press opens a parry window. Holding never resets f.time.
            f.enter(Guard,GuardMinimum);guardLock=.5f;energy=maxf(0,energy-6);clearBuffer();
        }
        else if(f.act==Prepare&&!(held&Heavy))
        {
            charge=sat(f.time/DrawLength);f.enter(Iaido,.638f);f.facing=diff.angle();
            cues|=Quickdraw;energy=maxf(0,energy-18);++draws;
        }
        else if(free&&energy>=18&&buffered[3]>0)
        {
            f.enter(Prepare,DrawLength);f.facing=diff.angle();clearBuffer();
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
            case Prepare:
                f.move(input*1.83f,dt);
                if(f.progress()>=1&&!f.glint){cues|=Glint;f.glint=true;}
                break;
            case Dash:
                f.p=f.p+f.momentum*(dt*16.1f*(1-f.progress())*(1-f.progress()*.46f));break;
            case Stagger:f.p=f.p+f.momentum*(dt*(1-f.progress()));break;
            case Iaido:
            case Impale:
            {
                const bool thrust=f.act==Impale;
                const float trigger=thrust?.471f:.348f;
                if(f.progress()<trigger&&(!casting()||thrust))
                {
                    const float gap=thrust?1.28f:1.54f;
                    f.p=f.p+aim*minf(maxf(0,distance-gap),dt*(thrust?11.7f:7.f+charge*11.f));
                }
                if(!f.landed&&f.progress()>=trigger)
                {
                    f.landed=true;cues|=Slash;
                    if(thrust||charge>=.98f)shatter(f.p,3.322f);
                    if(distance>(thrust?3.44f:2.81f+.77f*charge))break;
                    const float t=oni.act==Windup?(oni.duration-oni.time+cleaveAt(oni.variant)):
                        oni.act==Cleave&&!oni.landed?cleaveAt(oni.variant)-oni.time:10.f;
                    const bool precise=!thrust&&charge>=.985f&&t>=0&&t<.252f&&oni.variant!=BloodMoon;
                    if(precise)
                    {
                        summonEcho();sever();cues|=Parry;parryFX=.521f;++parries;
                        remember(Heavy);energy=100;
                    }
                    if(thrust||precise)cues|=Riposte;
                    hitOni(thrust?124:precise?102:16+int(51*charge*charge),
                        thrust?.592f:precise?.893f:charge>=.985f?.198f:0,
                        thrust?0:precise?62:6+charge*27);
                    if(thrust||precise)freeze=.137f;
                }
                break;
            }
            case Cut:
            case Art:
            {
                bool special=f.act==Art;
                float u=f.progress(),trigger=special?.58f:.52f;
                f.p=f.p+input*((casting()?3.97f:shadowLive()?3.31f:heldByFox()?3.86f:1.19f)*dt);
                if(u<trigger&&distance>1.764f&&!shadowLive()&&!casting())
                    f.p=f.p+aim*minf(distance-1.764f,(special?13.47f:6.43f)*dt);
                if(!f.landed&&u>=trigger)
                {
                    cues|=Slash;f.landed=true;
                    if(special)shatter(f.p,4.2f);
                    if(distance<(special?6.17f:2.842f))
                    {
                        int damage=special?78:(f.variant==2?23:14);
                        if(!special&&reward>0){damage+=28;reward=0;cues|=Riposte;}
                        // The fox pins the target facing the direction of its leap.
                        // Carry your momentum around the flank to cash in the bind.
                        if(special)
                        {
                            bindAge=0;oni.facing=(spiritDir*(-1)).angle();
                        }
                        else if(heldByFox()&&aim.dot(spiritDir)<.641f)
                        {
                            damage+=47;flankAge=0;bindAge=9;cues|=Riposte;
                        }
                        hitOni(damage,special?1.52f:(f.variant==2?.136f:0),special?22:0);
                    }
                }
                break;
            }
            default:break;
        }
    }
    // Signature techniques are committed to the stage before the hit. Wind
    // cuts a line, snow closes over a footprint and thunder crosses the floor.
    bool casting()const{return oni.act==Invoke;}
    int pulses()const{return (trial.boss==Yuki?2:1)+int(rage);}
    float radius()const
    {
        return trial.boss==Yuki?(rage?1.53f:1.32f):trial.boss==Raijin?5.86f:(rage?1.12f:.949f);
    }
    float waveRadius()const
    {
        return trial.boss==Raijin?maxf(0,(oni.time-oni.duration)*11.2f):0;
    }
    float timeToBurst()const
    {
        if(!casting()||oni.landed)return -1;
        const float travel=trial.boss==Raijin?minf(radius(),(you.p-centreMark).length())/11.2f:0;
        return maxf(0,oni.duration+travel-oni.time);
    }
    float warning()const
    {
        if(!casting()||oni.landed)return -1;
        return sat(1-timeToBurst()/(oni.duration+(trial.boss==Raijin?.247f:0)));
    }
    void invoke(int pulse)
    {
        volley=pulse;
        const bool raven=trial.boss==Tengu,snow=trial.boss==Yuki;
        const float delay=raven?(pulse?.839f:1.126f):snow?(pulse?.724f:1.032f):(pulse?.743f:1.14f);
        originMark=oni.p;
        centreMark=trial.boss==Raijin?oni.p:you.p;
        markLine=(you.p-oni.p).unit();
        oni.facing=markLine.angle();
        oni.enter(Invoke,delay*trial.tempo(),BloodMoon);
        feint=false;cues|=Tell;burstAge=9;
        if(!pulse){++invocations;++attackNo;lastAttack=BloodMoon;succession=0;}
    }
    void spell(float dt)
    {
        const bool raven=trial.boss==Tengu,snow=trial.boss==Yuki;
        const float elapsedRelease=oni.time-oni.duration;
        if(!oni.glint&&timeToBurst()<.152f){oni.glint=true;cues|=Glint;}
        if(raven)
        {
            const float dive=ease((elapsedRelease+.219f)/.43f);
            const V takeoff=originMark-markLine*(.621f*ease(oni.time/.38f));
            const V exit=centreMark+markLine*2.158f;
            oni.p=takeoff+(exit-takeoff)*dive;
            if(oni.p.length()>7.84f)oni.p=oni.p.unit()*7.84f;
        }
        else if(snow)
        {
            const float drift=sat((oni.duration-oni.time)*4);
            oni.p=oni.p+markLine.right()*(dt*(volley%2?2.213f:-2.213f)*drift);
        }
        if(!oni.landed&&timeToBurst()<=0)
        {
            oni.landed=true;burstAge=0;cues|=Slash;
            contact=centreMark;
            const V path=you.p-centreMark;
            const float across=path.dot(markLine.right());
            const bool outside=raven?(across>radius()||across< -radius()):path.length()>radius();
            // Storm and frost punish stationary invincibility. A thunderclap
            // has a real travelling front and can be dodged on the beat.
            const bool rolled=!raven&&!snow&&you.act==Dash&&you.time<trial.evade();
            shatter(centreMark,radius()+.74f);
            if(outside||rolled)
            {
                ++evades;++avoided;cues|=Perfect;reward=1.35f;
                energy=minf(100,energy+22);focus=minf(100,focus+16);
                parryFX=.219f;
                contact=you.p;
            }
            else
            {
                contact=you.p;wound(raven?23:snow?15:27,markLine,!snow);
            }
        }
        const float rest=raven?.328f:snow?.215f:radius()/11.2f+.158f;
        if(elapsedRelease>rest)
        {
            if(volley+1<pulses())invoke(volley+1);
            else
            {
                oni.enter(Recover,(raven?.844f:snow?.938f:1.119f)*trial.tempo(),BloodMoon);
                wait=.182f;
            }
        }
    }
    int lordMove()const
    {
        constexpr int pairs[3][10]={
            {Spear,Sweep,Backcut,HelmSplitter,Backcut,Spear,Sweep,Backcut,BloodMoon,Spear},
            {Sweep,Backcut,Spear,Backcut,HelmSplitter,Sweep,Spear,Sweep,BloodMoon,Backcut},
            {HelmSplitter,Sweep,HelmSplitter,BloodMoon,Spear,Backcut,HelmSplitter,Sweep,Backcut,BloodMoon}
        };
        const int index=(attackNo+(rage?3:0)+(trial.day?trial.day%7:0))%10;
        int move=pairs[trial.boss-1][index];
        // Vary the sequence: never repeat the last move, and step around the
        // ring when the player's distance makes the pattern move awkward.
        const float gap=(you.p-oni.p).length();
        for(int n=1;n<5&&move==lastAttack;n++)move=pairs[trial.boss-1][(index+n)%10];
        if(gap>5.38f&&lastAttack!=Spear&&trial.boss!=Raijin)move=Spear;
        else if(gap<2.85f&&move==Spear)move=attackNo%2?Sweep:Backcut;
        if(habits>=2&&attackNo%3==2)
            move=preferred==Evade?Spear:preferred==Deflect?BloodMoon:HelmSplitter;
        if((you.p-oni.p).length()>5.38f&&lastAttack!=Spear&&trial.boss!=Raijin)move=Spear;
        return move;
    }
    bool nextInvocation()const
    {
        if(trial.boss==Akaki)return false;
        // Signature first appears after a short, readable opening. Ascending
        // begins a fresh pattern rather than continuing the previous combo.
        const int period=rage?(trial.boss==Yuki?3:4):trial.boss==Tengu?5:4;
        return attackNo%period==(rage?0:trial.boss==Raijin?2:1);
    }
    int nextAttack()const
    {
        if(trial.boss!=Akaki)return lordMove();
        constexpr int opening[]={Sweep,Backcut,HelmSplitter,Sweep,HelmSplitter,Spear,Backcut,Sweep};
        constexpr int eclipsePattern[]={Spear,Sweep,BloodMoon,Backcut,HelmSplitter,BloodMoon,Spear,HelmSplitter};
        constexpr int reflection[]={HelmSplitter,BloodMoon,Sweep,Spear,Backcut,Sweep,BloodMoon,Spear};
        if(!rage&&attackNo<3)return opening[attackNo];
        const int* moves=mirror?reflection:rage?eclipsePattern:opening;
        const float gap=(you.p-oni.p).length();
        int wanted=moves[(attackNo+(trial.day?trial.day%7:0))%8];
        if(habits>=2&&attackNo%3==1)
            wanted=preferred==Evade?Spear:preferred==Deflect&&rage?BloodMoon:HelmSplitter;
        if(attackNo>1&&gap>4.8f&&lastAttack!=Spear)wanted=Spear;
        if(!rage)return wanted;
        // A broken arsenal is permanent. With no bronze arms left the guardian
        // fights with the odachi alone, no feints or extra attacks.
        if(!armMask)return attackNo%3==1?BloodMoon:attackNo%2?Sweep:HelmSplitter;
        for(int n=-1;n<8;++n)
        {
            const int k=n<0?wanted:moves[(attackNo+n+1+(trial.day?trial.day%7:0))%8];
            const int arm=armOf(k);
            if(k==lastAttack)continue;
            if(arm<0||(armMask&(1<<arm)))return k;
        }
        return BloodMoon;
    }
    void windup(int kind,bool quick)
    {
        float t=(kind==BloodMoon?1.145f:kind==HelmSplitter?1.018f:kind==Spear?.873f:.734f);
        feint=!quick&&(armMask||trial.boss!=Akaki)&&attackNo>=2&&kind!=BloodMoon&&
            (attackNo%5==3||(habits>=2&&attackNo%3==2));
        if(quick)t*=.786f;
        else if(rage&&kind!=BloodMoon)t*=.93f;
        if(feint)t+=.337f;
        if(trial.boss==Tengu)t*=kind==Spear?.91f:.887f;
        if(trial.boss==Yuki)t*=kind==Backcut?1.187f:.944f;
        if(trial.boss==Raijin)t*=kind==HelmSplitter?1.173f:1.024f;
        if(trial.boss==Akaki&&rage&&!armMask)t+=.113f;
        t=maxf(.433f,t*trial.tempo());
        ++attackNo;lastAttack=kind;
        oni.enter(Windup,t,kind);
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
                if(shadowLive())break;
                if(wait<=0&&nextInvocation()){invoke(0);break;}
                int kind=nextAttack();
                float stop=kind==Spear?6.48f:kind==BloodMoon?3.61f:3.13f;
                if(distance>stop)
                {
                    const float pace=trial.boss==Tengu?1.297f:trial.boss==Raijin?.928f:1.f;
                    f.move(diff.unit()*((rage?3.96f:2.61f)*pace),dt);
                }
                else if(wait>0)
                    f.move(diff.unit().right()*(attackNo%2?1.69f:-1.44f)-diff.unit()*.49f,dt);
                else windup(kind,false);
                break;
            }
            case Invoke:spell(dt);break;
            case Kneel:
                if(f.progress()>=1){f.enter(Idle,0);succession=0;wait=.144f;breakTime=0;poise=0;}
                break;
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
                    feint=false;f.enter(Cleave,f.variant==BloodMoon?.596f:.404f,f.variant);
                    if(f.variant==Spear)cues|=Rush;
                }
                break;
            case Cleave:
                if(f.time<cleaveAt(f.variant)&&distance>1.574f)
                    f.p=f.p+dir(f.facing)*minf(distance-1.574f,dt*(f.variant==Spear?31.7f:f.variant==BloodMoon?2.97f:10.83f));
                if(f.time>=cleaveAt(f.variant)&&!f.landed)
                {
                    f.landed=true;cues|=Slash;
                    if(f.variant==BloodMoon||f.variant==HelmSplitter)shatter(f.p,reach(f.variant));
                    hitPlayer();
                }
                if(f.act==Cleave&&f.progress()>=1)f.enter(Recover,(rage?.306f:.533f)*trial.tempo(),f.variant);
                break;
            case Recover:
                if(f.progress()>=1)
                {
                    if(trial.boss!=Akaki&&!nextInvocation()&&distance<4.61f&&succession<(rage&&trial.boss==Tengu?2:1)&&
                       (trial.boss==Tengu||rage||f.variant==Sweep))
                    {++succession;windup(nextAttack(),true);}
                    else if(rage&&!mirror&&armMask&&!succession&&distance<3.66f&&
                       (f.variant==Spear||f.variant==Backcut||(habits>=2&&f.variant==Sweep)))
                    {succession=1;windup(nextAttack(),true);}
                    else {f.enter(Idle,0);wait=(rage?.153f:.34f)*trial.tempo();succession=0;}
                }
                break;
            default:break;
        }
    }
    void step(float realDt,float x,float forward,int pressed,int held)
    {
        const Stance a=you,b=oni;
        const bool opening=cinematic,feigned=feint;
        const float previous=clock;
        simulate(realDt,x,forward,pressed,held);
        // Motion advances with combat time so hit-stop never drifts the soles.
        const float dt=maxf(0,clock-previous);
        you.animate(a,dt,1,opening,feigned);
        oni.animate(b,dt,1.17f,opening,feigned,trial.boss==Yuki?.536f:1.f);
    }
    void input(int value)
    {
        step(1.f/120,unpackAxis(value,10),unpackAxis(value,18),(value>>5)&31,value&31);
    }
    void simulate(float realDt,float x,float forward,int pressed,int held)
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
        const bool heldBefore=strikeHeld;
        strikeHeld=(held&Strike)!=0;
        // A paused/resumed physical button may be reported as a fresh edge.
        if(lastStand){conclude(realDt,heldBefore?0:pressed);return;}
        elapsed+=realDt;
        buffer(pressed);
        if(freeze>0){freeze-=realDt;slow=0;return;}
        slow=parryFX>0?.329f+.671f*ease(1-parryFX/.43f):1.f;
        parryFX=maxf(0,parryFX-realDt);
        if(you.act==Art&&you.progress()>.19f&&you.progress()<.64f)slow=minf(slow,.681f);
        const float dt=realDt*slow;
        clock+=dt;scoreTime+=dt;spiritAge+=dt;
        if(mirror)realmTime+=dt;
        for(int k=0;k<4;++k)
        {
            if(fracture[k]>=0)fracture[k]+=dt;
            else if(mirror&&realmTime>.34f+k*.127f)fracture[k]=0;
        }
        burstAge+=dt;stepAge+=dt;flankAge+=dt;severAge+=dt;bindAge+=dt;breakAge+=dt;
        you.tick(dt);oni.tick(dt);
        if(change>0)
        {
            change+=dt;
            if(change<transformation()-.633f)clearBuffer();
            const float rush=1-ease((change-.218f)/.87f);
            V center=(you.p+oni.p)*.5f;
            float distance=(you.p-oni.p).length();
            if(distance<6.82f)
            {
                you.p=you.p+retreat*(dt*rush*4.34f);
                oni.p=oni.p-retreat*(dt*rush*3.27f);
            }
            you.p=you.p-center*(dt*.892f);oni.p=oni.p-center*(dt*.892f);
            if(change>=transformation())
            {
                you.enter(Idle,0);oni.enter(Idle,0);change=0;combo=0;cues|=Emerge;
                cooldown=0;guardLock=0;invincible=.126f;
            }
        }
        else
        {
            wait-=dt;queueTime-=dt;cooldown-=dt;guardLock-=dt;reward-=dt;chainWindow-=dt;
            invincible-=dt;
            if(breakTime>0)breakTime=maxf(0,breakTime-dt);
            else if(comboTime<=0)poise=maxf(0,poise-6.5f*dt);
            comboTime-=dt;if(comboTime<=0)combo=0;
            if(cooldown<=0&&you.act!=Guard&&you.act!=Prepare&&you.act!=Iaido)energy=minf(100,energy+dt*trial.regeneration());
            V input=dir(camera)*forward+dir(camera).right()*x;
            // The screen left/right keys map to the line normal during the echo.
            if(shadowLive()&&echoAge<ShadowDelay)
                input=echoAxis*(-forward)-echoAxis.right()*x;
            else if(casting()&&trial.boss!=Raijin)
                input=markLine*(-forward)-markLine.right()*x;
            if(input.length()>1)input=input.unit();
            player(dt,input,held);
            if(!change&&!lastStand)
            {
                shadow(dt);
                if(you.hp>0&&!lastStand)enemy(dt);
            }
            for(float& b:buffered)b-=dt;
        }
        limit();
        if(practice)
        {
            you.hp=100.f;
            energy=100;focus=100;
        }
        float d=(oni.p-you.p).length();
        float goal=(oni.p-you.p).angle()-mix(.924f,.344f,(d-1.54f)/5.91f);
        camera+=angleDiff(camera,goal)*sat(dt*6.43f);
        if(you.hp<=0)
        {
            result=-1;cues|=Finish;echoAge=9;breakTime=0;
            you.enter(Fallen,1.237f);
            parryFX=0;
        }
    }
};
}

