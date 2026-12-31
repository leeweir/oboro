#pragma once
#include "Kinematics.h"

namespace Oboro
{
enum Bone { Root, Body, Head, LThigh, LShin, RThigh, RShin, LArm, LFore, RArm, RFore,
            Katana, Belt, Tail, Tail2, Tail3, Tail4, Tail5, Tail6, LFoot, RFoot, Saya, Palm, Aureole, Wheel,
            HighLeft, HighLeftFore, HighLeftBlade, HighRight, HighRightFore, HighRightBlade,
            LowLeft, LowLeftFore, LowLeftBlade, LowRight, LowRightFore, LowRightBlade, BoneCount };
constexpr int Parent[BoneCount]={-1,Root,Body,Root,LThigh,Root,RThigh,Body,LArm,Body,RArm,RFore,Root,Body,Tail,Tail2,Tail3,Tail4,Tail5,LShin,RShin,Root,LFore,
    Root,Aureole,Aureole,HighLeft,HighLeftFore,Aureole,HighRight,HighRightFore,
    Aureole,LowLeft,LowLeftFore,Aureole,LowRight,LowRightFore};
struct Stat
{
    enum Index : int
    {
#define OBORO_STAT(Name, Value) Name,
#include "FrameStats.inl"
#undef OBORO_STAT
        Count
    };
};
struct Frame
{
    Joint pose[2][BoneCount];
    static constexpr int StatCount=Stat::Count;
    float stats[StatCount];
    // Blend desired hand transforms, centre of mass and cloth first. IK is
    // solved afterwards, so a transition never changes limb length.
    struct Targets
    {
        P grip,palm,feet[2];
        float azimuth=0,incline=0,anklePitch[2]={},ankleYaw[2]={};
        Axes left{};
    };
    static void blendStance(Joint* j,Targets& a,const Joint* former,const Targets& b,float weight)
    {
        for(int k=0;k<BoneCount;++k)
        {
            if((k>=LThigh&&k<=Katana)||(k>=LFoot&&k<=RFoot)||k==Palm)continue;
            auto& to=j[k];
            const auto& from=former[k];
            if(k!=Root){to.x=mix(from.x,to.x,weight);to.z=mix(from.z,to.z,weight);}
            to.y=mix(from.y,to.y,weight);
            to.rx=from.rx+angleDiff(from.rx,to.rx)*weight;
            to.ry=from.ry+angleDiff(from.ry,to.ry)*weight;
            to.rz=from.rz+angleDiff(from.rz,to.rz)*weight;
        }
        a.grip=blend(b.grip,a.grip,weight);
        a.palm=blend(b.palm,a.palm,weight);
        a.azimuth=b.azimuth+angleDiff(b.azimuth,a.azimuth)*weight;
        a.incline=mix(b.incline,a.incline,weight);
        a.left=Axes::interpolate(b.left,a.left,weight);
        for(int k=0;k<2;++k)
        {
            a.feet[k]=blend(b.feet[k],a.feet[k],weight);
            a.anklePitch[k]=mix(b.anklePitch[k],a.anklePitch[k],weight);
            a.ankleYaw[k]=mix(b.ankleYaw[k],a.ankleYaw[k],weight);
        }
    }
    void actor(const Fighter& f,int i,const Match& m)
    {
        Joint* j=pose[i];
        Targets goals;
        articulate(f,i,m,j,goals,f.feet,m.cinematic,m.feint);
        if(f.blendTime<f.blendSpan)
        {
            Joint old[BoneCount]{};
            Targets former;
            articulate(f.previous,i,m,old,former,f.feet,f.fromIntro,f.wasFeint);
            if(f.interruption<1)
            {
                Joint base[BoneCount]{};
                Targets last;
                articulate(f.interrupted,i,m,base,last,f.feet,f.olderIntro,f.olderFeint);
                blendStance(old,former,base,last,f.interruption);
            }
            blendStance(j,goals,old,former,ease(f.blendTime/f.blendSpan));
        }
        const P chest{j[Body].x,j[Body].y,j[Body].z};
        const Axes torso=Axes::rotate(j[Body].rx,j[Body].ry,j[Body].rz);
        const Axes blade=Axes::rotate(0,goals.azimuth,goals.incline);
        P pole=torso.inv()*P{1,-.57f,.82f};
        twoBone(j[RArm],j[RFore],&j[Katana],{.213f,.499f,0},torso.inv()*(goals.grip-chest),pole,
                {1,0,.1f},.318f,.335f,torso.inv()*blade);
        twoBone(j[LArm],j[LFore],&j[Palm],{-.213f,.499f,0},torso.inv()*(goals.palm-chest),{-1,-.34f,.85f},
                {1,0,.14f},.318f,.335f,torso.inv()*goals.left);

        const auto& gait=f.feet;
        const float scale=i?1.17f:1.f;
        float blendGround=gait.ready?gait.grounded:0;
        if(f.act==Fallen)blendGround*=1-ease(f.progress()/.48f);
        if(i&&m.trial.boss==Tengu&&f.act==Invoke)blendGround*=1-ease(f.time/.31f);
        const Axes root=Axes::rotate(0,j[Root].ry,0);
        // Bring each planted ankle back to pelvis space. Lower the pelvis if
        // the trailing leg would otherwise stretch through the stone.
        const float oldHeight=j[Root].y;
        float groundY=oldHeight;
        for(int side=0;side<2;++side)
        {
            const float s=side?1.f:-1.f;
            const V v=(gait.sole[side]-f.p)*(1.f/scale);
            const P local=root.inv()*P{v.x,0,v.z};
            auto& foot=goals.feet[side];
            const float above=foot.y+oldHeight;
            foot=blend(foot,{local.x,.092f+gait.height[side]-oldHeight,local.z},blendGround);
            foot.y=mix(above,.092f+gait.height[side],blendGround);
            goals.anklePitch[side]=mix(goals.anklePitch[side],gait.roll[side],blendGround);
            const float steer=angleDiff(gait.yaw[side],-j[Root].ry);
            goals.ankleYaw[side]+=steer*blendGround;
            const float dx=foot.x-s*.117f;
            const float reach=sqrtf(maxf(.16f,.847f*.847f-dx*dx-foot.z*foot.z));
            groundY=minf(groundY,foot.y+reach);
        }
        j[Root].y=mix(oldHeight,groundY,blendGround);
        for(int side=0;side<2;++side)
        {
            const float s=side?1.f:-1.f;
            P foot=goals.feet[side];foot.y-=j[Root].y;
            Axes sole=Axes::rotate(goals.anklePitch[side],goals.ankleYaw[side],0);
            twoBone(j[side?RThigh:LThigh],j[side?RShin:LShin],&j[side?RFoot:LFoot],
                    {s*.117f,0,0},foot,{s*.41f,.12f,-1},sole.x,.425f,.431f,sole);
        }
    }
    static void articulate(const Stance& f,int i,const Match& m,Joint* j,Targets& goals,
                           const Footwork& feet,bool intro,bool feigned)
    {
        const float t=m.clock;
        const bool drawing=f.act==Prepare||f.act==Iaido||f.act==LastCut;
        const float pull=f.act==Prepare?ease(f.time/.232f):
            f.act==Iaido?1-ease((f.time-.044f)/.153f):
            f.act==LastCut?1-ease((f.time-.366f)/.237f):0;
        const float low=f.act==Kneel?ease(f.time/.194f):0;
        const float press=f.act==StepCounter?sinf(Pi*f.progress()):0;
        const float turnAway=f.act==Dash?(f.variant==2?-1.f:f.variant==3?1.f:0.f):0.f;
        const float stamp=press>0?ease(f.time/.124f)*(1-ease((f.time-.314f)/.24f)):0;
        const float thrust=f.act==Impale?ease(f.time/.361f)*(1-ease((f.time-.526f)/.283f)):0;
        const float seal=!i&&m.result>0?ease((m.endTime-.824f)/.908f):0;
        const float unsheathe=seal>0?1.066f-.662f*sat((m.endTime-1.899f)/1.072f):t;
        const float opening=!i&&intro?1-ease((t-.82f)/.44f):seal;
        const float exalt=f.act==Ascend?ease(f.time*2.24f)*(1-ease((f.time-1.53f)/.81f)):0;
        const float repel=f.act==Recoil?ease(f.time*5.4f)*(1-ease((f.time-1.21f)/1.08f)):0;
        const float draw=ease((unsheathe-.411f)/.656f);
        const float cutout=(!i&&intro)?ease((t-.851f)/.42f)*(1-ease((t-1.244f)/.67f)):0;

        float u=f.progress();
        const bool mask=i&&m.trial.boss!=Akaki;
        const bool raven=i&&m.trial.boss==Tengu;
        const bool frost=i&&m.trial.boss==Yuki;
        const bool tempest=i&&m.trial.boss==Raijin;
        const float chant=f.act==Invoke?ease(f.time/.298f)*(1-ease((f.time-f.duration)/.316f)):0;
        const float release=f.act==Invoke?ease((f.time-f.duration+.189f)/.215f):0;
        const float takeoff=raven?chant*(1-release):0;
        const float walk=feet.ready?feet.walk:f.speed;
        float stride=(feet.ready?.83f*feet.load+.33f*sinf(f.step):sinf(f.step))*walk;
        float breath=sinf(t*2.9f+i*1.56f);
        float run=f.act==Dash?sinf(Pi*u):0;
        float hurt=f.act==Stagger?sinf(Pi*sqrtf(u)):0;
        float dead=f.act==Fallen?ease(u):0;
        float guard=f.act==Guard?ease(f.time*15)*(1-seal):repel;
        bool art=f.act==Art;
        bool cutting=f.act==Cut||f.act==Cleave||art;
        float wind=f.act==Windup?ease(u*1.711f):0;
        const float falseStart=f.act==Windup&&feigned?ease((u-.293f)/.152f)*(1-ease((u-.471f)/.208f)):0;
        const float feintDip=f.act==Windup&&feigned?falseStart:0;
        const float spent=f.act==Recover?sinf(Pi*ease(u)):0;
        wind*=1-.62f*falseStart;
        bool vertical=f.variant==HelmSplitter&&!art;
        bool pierce=f.variant==Spear&&(wind>0||cutting);
        bool vortex=f.variant==BloodMoon&&(wind>0||cutting);
        float ready=cutting?1-ease((u-.20f)/.20f):wind;
        if(f.act==Cut||art)ready*=ease(u/.17f);
        const float weightShift=cutting?ease((u-(art?.188f:.096f))/(art?.481f:.458f)):0;
        float slash=cutting?ease((u-(art?.259f:.178f))/(art?.421f:.431f)):0;
        const bool chainCut=f.act==Cut;
        const float recover=cutting?(chainCut?ease((u-.747f)/.321f):ease((u-.623f)/.382f)):0;
        const float flashCut=drawing&&f.act!=Prepare?ease((u-(f.act==LastCut?.29f:.135f))/(f.act==LastCut?.205f:.348f))*
            (1-ease((u-.72f)/.28f)):0;
        float strike=slash*(1-recover)+flashCut+thrust*.61f;
        float active=wind>0?wind:cutting?((f.act==Cleave||chainCut)?1.f:ease(u/.171f))*(1-recover):0;
        float reverse=f.variant==1?-1.f:1.f;
        const float lag=(weightShift-slash)*(1-recover);
        const float brace=guard*(1-ease(f.time/.174f));
        const float settle=cutting?sinf(Pi*ease((u-.487f)/.432f)):0;
        float twist=(ready*.776f-strike*.944f-lag*.537f)*reverse-(i?.16f:.148f)*(1-active)+.72f*guard;
        float spin=art?-2*Pi*ease((u-.012f)/.437f):vortex&&cutting?-2*Pi*ease((u-.047f)/.652f):0;
        twist+=opening*.553f-cutout*.394f+.372f*exalt+.729f*pull+.433f*run*turnAway-.427f*thrust;
        const V heading=dir(f.facing);
        const float sideSpeed=feet.lean.dot(heading.right())*.165f;
        const float front=feet.lean.dot(heading)*.155f;
        twist+=.157f*sideSpeed-.075f*feet.turn+.161f*brace+
               .307f*chant*(1-2*release)+.241f*hurt*reverse;
        float lean=-(i?.183f:.102f)-walk*.093f-front*.129f-run*.553f-strike*.263f+hurt*.422f+exalt*.227f-.36f*repel-.087f*opening+.105f*spent;
        float base=.852f-.199f*run-.064f*walk+.036f*feet.drop+.013f*stride*stride-.115f*strike-.493f*dead+.006f*breath-.163f*repel-.058f*opening-.087f*wind-.05f*spent;
        base-=.281f*low+.223f*pull+.127f*stamp+.064f*thrust;
        lean-=.267f*pull+.476f*low+.16f*press;
        lean+=.075f*settle-.165f*brace+.103f*frost-.113f*tempest-.358f*takeoff;
        base+=.067f*frost*(1-run)+.028f*settle-.033f*hurt-.043f*brace+1.421f*takeoff-.073f*tempest;
        const float still=.011f*breath+.007f*sinf(t*1.16f)-.029f*hurt;
        const float shift=.035f*feet.load-.033f*sideSpeed+.034f*reverse*strike;
        const float liftBack=.016f*brace+.035f*hurt-.031f*lag;
        const float smoothFacing=feet.ready?feet.heading:f.facing;
        const float face=smoothFacing+angleDiff(smoothFacing,Pi+.042f)*exalt;
        j[Root]={f.p.x,base,f.p.z,0,-face+spin,0};
        j[Body]={shift,still,liftBack,lean-dead*1.13f,twist,.029f+stride*.042f-sideSpeed*.173f-.076f*hurt+dead*.22f-.12f*strike*reverse-.37f*run*turnAway+.132f*stamp};
        j[Head]={0,.666f,-.02f,-.121f-lean*.41f+still+.173f*exalt+(intro?.09f:0)-.141f*seal-.169f*ease((m.endTime-2.84f)/.648f),-twist*.742f-.133f*feet.turn,.027f+breath*.026f+.033f*feet.load};
        j[Belt]={shift*.53f,.02f,liftBack*.42f,lean*.48f,twist*.605f-.171f*lag*reverse,.068f*feet.load};
        Axes root=Axes::rotate(0,-f.facing,0);
        P velocity=root.inv()*P{f.strideDir.x,0,f.strideDir.z};
        for(int side=0;side<2;++side)
        {
            const float s=side?1.f:-1.f;
            float lift=walk*maxf(0,s*cosf(f.step));
            P foot={s*((frost?.194f:.369f)+strike*.034f-walk*.183f),-base+.092f+.185f*lift,
                    ((i?.161f:-.077f)+.283f*strike+.213f*run)*s*(1-walk)+.239f*dead};
            foot=foot+velocity*(stride*.371f*s);
            foot.x+=run*turnAway*(side?.21f:-.156f);
            foot.z+=low*(side?.178f:-.285f)+pull*s*.152f;
            if(!side)
            {
                foot.y+=press*.072f+.31f*sinf(Pi*ease(f.time/.184f))*stamp;
                foot.z-=stamp*.41f;
            }
            const float angle=-s*(.38f-.23f*walk)-.147f;
            if(takeoff>0){foot.y+=takeoff*(side?.428f:.21f);foot.z+=takeoff*(side?.23f:-.36f);}
            goals.feet[side]=foot;
            goals.anklePitch[side]=-.37f*lift-.639f*dead;
            goals.ankleYaw[side]=angle;
        }
        P hand={.419f+.012f*breath,.092f+still+.107f*walk,.071f+.195f*stride+.018f*breath};
        P other={-.337f,.146f+.113f*walk,-.314f-.19f*stride};
        float yaw=-.38f,slope=-.318f+still*.8f;
        if(mask)
        {
            if(raven){hand={.469f,.291f+still,-.124f};yaw=.472f+.083f*breath;slope=-.49f;other={-.49f,.316f+still,-.292f};}
            if(frost){hand={.411f,.447f+still*2,-.245f};other={-.396f,.245f-still*2,-.209f};yaw=.367f+breath*.147f;slope=.663f+.088f*breath;}
            if(tempest){hand={.51f,.305f+still,-.104f};other={-.481f,.187f-still,-.326f};yaw=.298f;slope=1.139f+.084f*breath;}
        }
        if(wind>0||cutting)
        {
            float weight=active;
            float swing=(slash-.5f)*reverse*2.91f+Pi*.5f;
            if(vortex)swing=slash*2.38f+.31f;
            float over=vertical?1.f:0;
            P reach=P{.057f+.48f*cosf(swing),.51f+.293f*(.5f-slash)*reverse,-.28f-.322f*sinf(swing)};
            if(vertical)reach=blend({.16f,.93f,-.161f},{.01f,-.027f,-.43f},slash);
            if(pierce)reach=blend({.391f,.352f,.092f},{.166f,.47f,-.655f},slash);
            if(vortex)reach.y=.15f+slash*.35f;
            hand=blend(hand,reach,weight);
            other=blend(other,{-.49f,.28f,.209f},weight);
            if(!mask&&(vertical||art))other=blend(other,hand-P{.083f,.06f,-.07f},weight);
            if(pierce){swing=1.543f;other=blend(other,{-.327f,.41f,-.403f},weight);}
            const float readyAngle=vertical?Pi*.49f:swing;
            // The follow-through returns by the nearest shoulder. Avoid a
            // reverse 360 degree wrist revolution on the way back to rest.
            const float restYaw=yaw;
            if(u>=.62f&&cutting)
            {
                float relaxation=angleDiff(readyAngle,restYaw);
                if(chainCut&&f.variant==0)relaxation=-2.44f;
                yaw=readyAngle+relaxation*(1-weight);
            }
            else yaw=mix(restYaw,readyAngle,weight);
            slope=mix(slope,pierce?.029f:vortex?.072f:over>0?1.45f-slash*2.11f:(.47f-slash*.96f)*reverse,weight);
        }
        // Each guardian lifts its own silhouette in the windup. The shared
        // curve keeps the hit timing; the high point tells who is about to strike.
        if(mask&&wind>0)
        {
            if(raven){hand.y+=.16f*wind;other.y+=.2f*wind;yaw-=.28f*wind;}
            else if(tempest){hand.y+=.14f*wind;other.y+=.1f*wind;lean-=.06f*wind;}
            else if(frost){hand.y+=.12f*wind;other.y+=.18f*wind;yaw+=.26f*wind;}
        }
        // A feint commits half the body: the blade dips forward, then the guard pulls back.
        if(feintDip>0)
        {
            hand=hand+P{0,-.06f*feintDip,-.11f*feintDip};
            other=other+P{0,-.04f*feintDip,-.05f*feintDip};
            slope-=.3f*feintDip;
        }
        // The recovery after a heavy cut leaves the weapon low and the shoulders open.
        if(spent>0)
        {
            hand=blend(hand,{.33f,.06f,-.27f},.55f*spent);
            other=blend(other,{-.4f,.12f,-.2f},.45f*spent);
            yaw=mix(yaw,-.62f,.35f*spent);
            slope=mix(slope,-.42f,.65f*spent);
        }
        hand=blend(hand,{-.06f,.218f,-.47f},guard);
        other=blend(other,{-.232f,.137f,-.424f},guard);
        yaw=mix(yaw,.18f,guard);slope=mix(slope,1.21f,guard);
        hand=blend(hand,{.39f,.001f,.54f},run);
        other=blend(other,{-.45f,.47f,.29f},run);
        yaw=mix(yaw,-1.11f,run);
        slope=mix(slope,-.055f,run);
        if(chant>0)
        {
            const P readyHand=raven?P{.51f,.611f,.18f}:frost?P{.434f,.746f,-.274f}:P{.279f,.964f,.156f};
            const P through=raven?P{-.176f,.332f,-.572f}:frost?P{.318f,.354f,-.617f}:P{.31f,-.014f,-.517f};
            hand=blend(hand,blend(readyHand,through,release),chant);
            other=blend(other,{-.54f,frost?.689f-.415f*release:.489f,-.189f-.264f*release},chant);
            yaw=mix(yaw,raven?-.23f+release*2.781f:frost?.491f+.857f*release:1.458f,chant);
            slope=mix(slope,raven?.291f-release*.64f:frost?.972f-.923f*release:1.68f-release*2.478f,chant);
        }
        hand=blend(hand,{.434f,-.067f,-.297f},dead);
        if(f.act==StepCounter)
        {
            hand=blend(hand,{.526f,.392f,.075f},stamp);
            other=blend(other,{-.389f,.514f,-.373f},stamp);
            slope=mix(slope,.644f,stamp);
        }
        if(f.act==Impale)
        {
            hand=blend(hand,{.132f,.384f,-.615f},thrust);
            other=blend(other,{-.271f,.507f,-.386f},thrust);
            yaw=mix(yaw,1.53f,thrust);slope=mix(slope,.091f,thrust);
        }
        if(cutout>0)
        {
            float q=ease((t-.967f)/.317f);
            hand=blend(hand,{.179f+.307f*q,.428f,-.511f+.45f*q},cutout);
            yaw=mix(yaw,-.047f,cutout);
            slope=mix(slope,.518f,cutout);
        }
        hand=blend(hand,{.288f,.846f,-.32f},exalt);
        other=blend(other,{-.573f,.418f,-.168f},exalt);
        yaw=mix(yaw,1.347f,exalt);
        slope=mix(slope,1.466f,exalt);
        hand=blend(hand,{.456f,.19f,-.19f},hurt);
        other=blend(other,{-.425f,.29f,-.14f},hurt);
        slope=mix(slope,-.082f,hurt);
        yaw=mix(yaw,.1f,dead);slope=mix(slope,-.173f,dead);
        // The sword and saya share a changing tangent while the mune slides through the koiguchi.
        // Pull the saya with the left hand to clear the point before rotating the blade.
        float sayaYaw=-2.038f+twist*.38f;
        float sayaSlope=-.153f+lean*.43f;
        Axes belt=Axes::rotate(j[Belt].rx,j[Belt].ry,0);
        P mouth=P{0,.02f,0}+belt*P{-.193f,.071f,-.268f};
        Axes left=Axes::rotate(0,-.838f,.215f);
        if((!i&&intro&&t<1.58f)||seal>0)
        {
            float drawRelease=seal>0?1-seal:ease((t-1.067f)/.437f);
            float sweep=seal>0?1-seal:ease((t-1.067f)/.268f);
            float curve=.051f*draw*draw;
            const float axis=-2.053f-.945f*draw-.137f*sinf(draw*Pi);
            const float pitch=-.143f+.034f*draw;
            Axes sliding=Axes::rotate(0,axis,pitch);
            P grip=blend({-.118f,.129f,-.396f},{.665f,.332f,-.391f},draw);
            grip=grip+P{.024f,.039f,-.156f}*sinf(draw*Pi);
            mouth=blend(grip+sliding*P{.153f+1.216f*draw,curve,0},mouth,drawRelease);
            sayaYaw=mix(axis,sayaYaw,drawRelease);
            sayaSlope=mix(pitch+.081f*draw,sayaSlope,drawRelease);
            Axes scabbard=Axes::rotate(0,sayaYaw,sayaSlope);
            hand=blend(grip,hand,sweep);
            other=blend(mouth+scabbard.x*.083f,other,drawRelease);
            yaw=mix(axis,yaw-2*Pi,sweep);
            slope=mix(pitch,slope,sweep)+.295f*sinf(sweep*Pi);
            left=Axes::rotate(0,mix(sayaYaw,-.838f,drawRelease),mix(sayaSlope,.215f,drawRelease));
        }
        if(drawing)
        {
            // Hold the edge inside the scabbard, lead with the hips, then clear
            // the mouth before the outward cut. LastCut uses a longer follow-through.
            const float openingArc=f.act==Prepare?0:ease((f.progress()-(f.act==LastCut?.256f:.069f))/
                (f.act==LastCut?.25f:.366f));
            const float swing=f.act==Prepare?0:(1-ease((f.progress()-.746f)/.254f));
            const float aligned=maxf(pull,swing);
            const float tangent=-1.856f;
            P grip={-.122f,.127f,-.354f};
            P scabbard=grip+Axes::rotate(0,tangent,-.211f).x*.158f;
            mouth=blend(mouth,scabbard,pull);
            sayaYaw=mix(sayaYaw,tangent,pull);sayaSlope=mix(sayaSlope,-.211f,pull);
            hand=blend(hand,blend(grip,{.527f,.466f,-.012f},openingArc)+
                P{.13f,.073f,-.24f}*sinf(Pi*openingArc),aligned);
            other=blend(other,mouth+Axes::rotate(0,sayaYaw,sayaSlope).x*.074f,aligned);
            const float edgeAngle=tangent-(2*Pi+tangent+.172f)*openingArc;
            if(openingArc>.999f)yaw=edgeAngle+angleDiff(edgeAngle,yaw)*(1-aligned);
            else yaw=mix(yaw,edgeAngle,aligned);
            slope=mix(slope,-.211f+.47f*openingArc,aligned);
            left=Axes::rotate(0,sayaYaw,sayaSlope);
        }
        if(low>0)
        {
            hand=blend(hand,{.491f,.053f,-.407f},low);
            other=blend(other,{-.271f,-.015f,-.324f},low);
            slope=mix(slope,-.388f,low);yaw=mix(yaw,1.19f,low);
        }
        j[Saya]={mouth.x,mouth.y,mouth.z,0,sayaYaw,sayaSlope};
        Axes blade=Axes::rotate(0,yaw,slope);
        if(!mask&&(vertical||art))
        {
            float clasp=active*(1-recover);
            other=blend(other,hand-blade.x*.118f+blade.y*.016f,clasp);
            left=Axes::rotate(0,mix(-.838f,yaw,clasp),mix(.215f,slope,clasp));
        }
        // Hold the paired weapon in front of the left shoulder. The offhand
        // makes its own shorter counter-arc. Never clasp a two-handed grip
        // on a fan or pull a lightning mallet through the drum rack.
        if(mask)
        {
            other=blend(other,{-.468f,.374f+.143f*wind,-.224f-.239f*strike},active);
            const float turn=(frost?2.981f:raven?2.573f:2.338f)+.14f*breath+.148f*wind-.446f*strike;
            const float pitch=(frost?-.217f:raven?.43f:.318f)+.113f*sinf(t*2.57f)+
                               .247f*wind+.33f*strike+chant*((tempest?.967f:.612f)-.666f*release);
            left=Axes::rotate(frost?.272f:-.19f,turn,pitch);
        }
        goals.grip=hand;
        goals.palm=other;
        goals.azimuth=yaw;goals.incline=slope;goals.left=left;
        // In the second phase, four bronze arms unfold from the back. They open out
        // on the red sweep and fold behind the real blade for parryable attacks.
        j[Aureole]={0,.402f+.023f*breath,.371f,lean*.185f,twist*.171f,0};
        j[Wheel]={0,.164f,.159f,0,0,.236f*t+.72f*exalt-.733f*strike};
        for(int n=0;n<4;++n)
        {
            const bool top=n<2;
            const float s=n%2?1.f:-1.f;
            const float wave=sinf(t*2.78f+n*2.137f);
            const float bloom=maxf(exalt,vortex?active:0);
            const float fold=vortex?0:active;
            const float unfold=exalt>0?1-ease((m.change-.528f-.168f*(top?0:1))/.553f):0;
            const int h=HighLeft+3*n;
            P start={s*.129f,top?.172f:-.063f,.066f};
            P target={s*((top?.646f:.788f)+.114f*bloom-.097f*fold+.028f*wave),
                 (top?.496f:-.313f)+.044f*wave+(top?-.033f:.136f)*bloom-.14f*strike,
                 .125f+.059f*wave+.231f*fold-.183f*bloom};
            target=blend(target,{.224f*s,top?.272f:-.323f,.59f},unfold);
            float azimuth=(n%2?0.f:Pi)+s*(-.323f-.113f*wave+.421f*bloom);
            float incline=(top?1.337f:-1.043f)+.066f*wave+(top?-1.f:1.f)*(.151f*bloom+.289f*strike);
            if(vortex)incline+=(top?-1.f:1.f)*active*.558f;
            // The live weapon moves independently from the other three.
            if(i&&m.activeArm()==n)
            {
                const float reachForward=sinf(Pi*slash);
                const float aim=active*(.49f+.48f*reachForward);
                target=blend(target,{s*.272f,.071f+(top?.2f:-.2f),-.683f},aim);
                azimuth+=angleDiff(azimuth,1.571f)*active;
                incline=mix(incline,(top?1.f:-.746f)*(.79f-slash*1.55f),active);
            }
            // The blade remains on the severed gauntlet. Give the spear
            // a low forward trajectory under the countering foot.
            const bool broken=i&&m.lastArm==n&&m.severAge<.57f;
            if(broken)
            {
                const float age=m.severAge;
                const bool stomp=m.stepAge<.59f&&n==0;
                const float drop=stomp?ease(age/.179f):0.f;
                start.x+=s*(1.949f*age+.148f*drop);
                start.y+=(stomp?-1.154f*drop:.597f*age)-4.905f*age*age;
                start.z-=stomp?.721f*drop:.921f*age;
                target=start+P{s*(stomp?.124f:.571f),top?.286f:-.293f,-.46f};
                if(stomp){azimuth=1.673f;incline=-.561f+.485f*drop;}
                else {incline+=s*age*6.97f;azimuth+=age*3.57f;}
            }
            Axes tip=Axes::rotate(0,azimuth,incline);
            const P elbow={.55f*s,top?-.622f:.721f,.82f};
            twoBone(j[h],j[h+1],&j[h+2],start,target,elbow,{0,0,1},.394f,.444f,tip);
        }
        if(mask)
        {
            const float fever=m.rage?(m.change>0?ease(m.change/.671f):1.f):0.f;
            const float beat=chant*release;
            const float flight=feet.walk*.237f+takeoff;
            if(raven)
            {
                // Paired wings use the shoulder, carpus and fan as independent
                // pivots. The outer primaries lag the shoulder on each stroke.
                j[Aureole]={0,.372f,.138f,lean*.387f,twist*.467f,0};
                for(int n=0;n<4;++n)
                {
                    const int joint=HighLeft+3*n;
                    float sign=n%2?1.f:-1.f;
                    float ripple=.053f*sinf(t*3.57f+.125f*sign);
                    float stroke=.131f*exalt+.296f*flight-.347f*beat+.158f*fever;
                    j[joint]={sign*.097f,n<2?.094f:-.051f,.026f,
                       -.12f+.139f*flight,-sign*((n<2?.594f:.847f)-.431f*stroke-.117f*wind),
                       sign*((n<2?.821f:-.731f)+stroke+ripple)};
                    j[joint+1]={.483f*sign,0,0,0,sign*(.314f+.093f*breath),
                          sign*((n<2?-.615f:.322f)+.232f*flight-.261f*beat+.059f*sinf(t*3.57f-.45f))};
                    j[joint+2]={.475f*sign,0,0,.081f*wind,-sign*.133f,
                          sign*(-.283f+.391f*flight+.081f*sinf(t*3.57f-1.28f))};
                }
            }
            else if(frost)
            {
                j[Aureole]={0,.526f,.313f,.077f,twist*.097f,0};
                j[Wheel]={0,.113f,.015f,0,0,.177f*t+chant*.61f};
                for(int n=0;n<4;++n)
                {
                    const int joint=HighLeft+n*3;
                    const float arc=n*Pi*.5f+.43f*t+chant*.286f;
                    const float radius=.508f+.087f*fever+.211f*chant+.042f*sinf(3*t+arc);
                    j[joint]={radius*cosf(arc),.128f+radius*sinf(arc),-.067f*sinf(arc),0,t*1.53f,0};
                    j[joint+1]={0,0,0,.148f*breath,0,chant*.83f};
                    j[joint+2]={0,0,0,0,0,0};
                }
            }
            else
            {
                j[Aureole]={0,.489f,.296f,lean*.71f,twist*.317f,0};
                j[Wheel]={0,.029f,.009f,0,0,.031f*sinf(t*2.73f)+.321f*chant+.096f*strike};
                for(int n=0;n<4;++n)
                {
                    const int joint=HighLeft+n*3;
                    const float q=Pi*(.25f+.5f*n);
                    j[joint]={.752f*cosf(q),.043f+.752f*sinf(q),0,0,0,q+beat*.885f};
                    j[joint+1]={0,0,0,0,0,.158f*sinf(t*3+n)};
                    j[joint+2]={0,0,0,0,0,0};
                }
            }
        }
        for(int n=0;n<6;++n)
        {
            float wave=sinf(t*4.2f-n*.97f) +.43f*sinf(t*3.01f+n*.57f)+.45f*repel;
            wave+=.282f*sinf(t*13.38f-n*.594f)*walk+.586f*run*turnAway+.561f*flashCut;
            wave+=feet.turn*.44f+sideSpeed*.29f+lag*reverse*.91f;
            j[Tail+n]={n?-.2f:-.15f,n?0.f:.58f,n?0.f:.168f,
                       .097f*wave,n?.173f*wave:.845f+walk*.26f+.432f*run+.312f*pull,
                       n?.134f*cosf(t*4.2f-n*.96f):.19f+wave*.09f};
            if(frost)
                j[Tail+n]={n?-.164f:-.121f,n?0.f:.091f,n?0.f:.147f,.038f*wave,
                   n?.112f*wave:1.186f+.203f*walk,
                   n?-.061f+.049f*cosf(t*3.14f-n*.6f):.846f-.424f*walk-.278f*chant+.061f*wave};
        }
    }
    // The ghost is the actual articulated enemy, lifted from beneath the
    // locked line. It cannot steer after the real blade has landed.
    void buildEcho(const Match& m)
    {
        Fighter ghost;
        const float age=m.echoAge;
        const float travel=ease((age-ShadowDelay+.166f)/.341f);
        const float flank=1-ease((age-.694f)/.284f);
        ghost.p=m.echoTarget+m.echoAxis*mix(-3.61f,2.819f,travel)-m.echoAxis.right()*(2.061f*flank);
        ghost.facing=m.echoAxis.angle()-.511f*flank;
        if(age<ShadowDelay-.148f)
        {
            ghost.enter(Windup,ShadowDelay-.148f,HelmSplitter);
            ghost.time=age;
        }
        else
        {
            ghost.enter(Cleave,.413f,HelmSplitter);
            ghost.time=age-ShadowDelay+.148f;
        }
        actor(ghost,1,m);
        pose[1][Root].y-=1.916f*(1-ease(age/.377f))+.321f*ease((age-ShadowDelay)/ShadowFade);
    }
    struct Edge { P base,tip; };
    static Edge bladeEdge(const Joint* j,int actorIndex)
    {
        Axes rotation=Axes::rotate();P origin;
        const float scale=actorIndex?1.17f:1.f;
        constexpr int path[]={Root,Body,RArm,RFore,Katana};
        for(int k:path)
        {
            const auto& q=j[k];
            const P offset=k==Root?P{q.x,q.y*scale,q.z}:P{q.x*scale,q.y*scale,q.z*scale};
            origin=origin+rotation*offset;
            rotation=rotation*Axes::rotate(q.rx,q.ry,q.rz);
        }
        return {origin+rotation.x*(.181f*scale),
                origin+(rotation*P{actorIndex?1.456f:1.326f,.028f,0})*scale};
    }
    P collision(const Match& m,const Edge* equipped=nullptr)const
    {
        P point={m.contact.x,1.28f,m.contact.z};
        if(m.cues&Mikiri){point.y=.169f;return point;}
        if(!(m.cues&(Parry|Block|Hit|Hurt|Judgement)))return point;
        const bool foe=(m.cues&Hurt)!=0;
        const Edge a=equipped?equipped[foe?1:0]:bladeEdge(pose[foe?1:0],foe?1:0);
        const P u=a.tip-a.base;
        const float aa=maxf(.000001f,u.dot(u));
        if(m.cues&(Parry|Block))
        {
            const Edge b=equipped?equipped[1]:bladeEdge(pose[1],1);
            const P v=b.tip-b.base,w=a.base-b.base;
            const float ab=u.dot(v),bb=v.dot(v),ac=u.dot(w),bc=v.dot(w);
            const float denominator=aa*bb-ab*ab;
            const float s=denominator>.00001f?sat((ab*bc-bb*ac)/denominator):0;
            const float r=sat((ab*s+bc)/bb);
            const float q=sat((ab*r-ac)/aa);
            return (a.base+u*q+b.base+v*r)*.5f;
        }
        const P edge=a.base+u*sat((point-a.base).dot(u)/aa);
        return blend(point,edge,.733f*(1-ease((point-edge).length()/1.575f)));
    }
    // Keep the camera in front of the stone lanterns and maple trunks.
    // Above the rooftops a shoulder shot has a little extra room.
    static float clearRadius(float height){return 8.51f+.681f*ease((height-2.43f)/.89f);}
    static float canopy(float r)
    {
        // Underside of the actual maple meshes, with space for camera shake.
        return 3.57f+.47f*(1-ease((r-7.11f)/.967f))+.86f*(1-ease((r-3.942f)/1.087f));
    }
    static float easeCap(float value,float limit,float knee)
    {
        if(value<=limit-knee)return value;
        const float t=sat((limit+knee-value)/(2*knee));
        return limit-knee*t*t;
    }
    static void clearScenery(V& cp,float& height,float& yaw,float& pitch,float& fov,float& focus)
    {
        const float r=cp.length(),radius=easeCap(r,clearRadius(height),.427f);
        if(radius==r&&height<=canopy(r)-.193f)return;
        // Shorten the horizontal boom about its subject, lifting the lens as
        // we run out of room. Under low branches widen the lens instead.
        const float weight=ease((r-radius)/1.19f);
        float arm=focus,reach=focus;
        if(radius<r)
        {
            V target=cp+dir(yaw)*focus;
            target=target-target.unit()*maxf(0.f,target.length()-7.53f);
            const V axis=(cp-target).unit();
            const float along=target.dot(axis);
            reach=sqrtf(maxf(0,radius*radius-target.dot(target)+along*along))-along;
            arm=(target-cp).length();
            cp=target+axis*reach;
            yaw+=angleDiff(yaw,(axis*(-1)).angle())*weight;
        }
        const float raise=(arm-reach)*.848f;
        const float lift=easeCap(height+raise,canopy(radius),.193f)-height;
        const float drop=arm*sinf(pitch)/cosf(pitch)+lift;
        height+=lift;
        pitch=atan2f(drop,reach);
        const float lost=ease((raise-lift)/2.241f);
        fov+=7.38f*weight+12.1f*lost;
        focus=mix(focus,sqrtf(reach*reach+drop*drop),weight);
    }
    void build(const Match& m)
    {
        actor(m.you,0,m);actor(m.oni,1,m);
        const Fighter& a=m.you;const Fighter& b=m.oni;
        const V pair=b.p-a.p;
        const float d=pair.length(),closeup=1-sat((d-1.6f)/5.6f);
        const float spell=a.act==Art?sinf(Pi*a.progress()):0;
        const float stop=m.parryFX/.612f;
        const float time=m.clock;
        const float calm=m.result>0?ease((m.endTime-1.154f)/1.912f):0;
        const float eclipse=m.rage?(m.change>0&&!m.mirror?ease((m.change-.32f)/1.419f):1-calm):0;
        V cp=a.p-dir(m.camera)*(4.6f+.896f*closeup-.531f*spell-.716f*stop)
            +dir(m.camera).right()*(1.31f-.41f*closeup);
        float height=2.19f+closeup*.965f-.394f*stop;
        float yaw=m.camera,pitch=.121f+closeup*.219f-.042f*stop;
        float fov=52.f+spell*3.26f-4.71f*stop;
        float bars=.17f*spell+.287f*stop;
        float focusPlane=5.19f;
        auto aim=[&](V origin,float h,V subject,float y,float lens,float weight)
        {
            const V diff=subject-origin;
            float distance=diff.length();
            cp=cp+(origin-cp)*weight;
            height=mix(height,h,weight);
            yaw+=angleDiff(yaw,diff.angle())*weight;
            pitch=mix(pitch,atan2f(h-y,distance),weight);
            fov=mix(fov,lens,weight);
            focusPlane=mix(focusPlane,distance,weight);
        };
        if(m.spiritAge<1.053f&&!m.change&&!m.result)
        {
            const float q=m.spiritAge;
            const float power=ease(q/.228f)*(1-ease((q-.533f)/.467f));
            V sight=m.spiritDir;
            V centre=a.p+sight*minf(1.16f,.372f*d);
            // Choose once from the summoning position. Never cut through
            // the perimeter or flip shoulders as the fighters change places.
            const bool reverse=m.spiritOrigin.dot(sight.right())>2.17f;
            V side=centre+sight.right()*((reverse?-1.f:1.f)*(5.72f+.197f*d))-sight*(1.566f-.566f*q);
            aim(side,(reverse?2.713f:1.453f)+.198f*q,centre,1.264f,46.918f,power);
            bars=maxf(bars,.467f*power);
        }
        if(m.cinematic)
        {
            bars=1-ease((time-3.41f)/.81f);
            if(time<1.65f)
            {
                // Dolly past the hilt, then lift to the painted mask as the blade clears.
                float q=ease((time-.231f)/1.229f);
                V ahead=dir(a.facing),right=ahead.right();
                V position=a.p+ahead*(1.247f+.412f*q)-right*(.901f-.444f*q);
                aim(position,.786f+.461f*q,a.p+ahead*.16f-right*(.162f-.237f*q),
                    .913f+.461f*q,33.f+5.6f*q,1);
            }
            else if(time<2.81f)
            {
                float q=ease((time-1.65f)/1.31f);
                V ahead=dir(b.facing),right=ahead.right();
                aim(b.p+ahead*(2.756f-q*.428f)+right*(.87f-.472f*q),
                    1.233f+.396f*q,b.p+ahead*.199f,1.758f+.139f*q,39.74f-7.51f*q,1);
            }
            else
            {
                float q=1-ease((time-2.81f)/1.49f);
                aim(a.p+V{.664f,2.333f},1.26f,a.p+V{.607f,-.567f},1.31f,43.85f,q);
            }
        }
        if(m.change>0&&!m.mirror)
        {
            float u=m.change/ChangeLength;
            float beat=ease(u*6.141f)*(1-ease((u-.65f)/.35f));
            // Keep the eclipse and the raised odachi in the same shot from any arena position.
            float azimuth=.141f-u*.24f;
            V pos=b.p-dir(azimuth)*(6.216f-.469f*u);
            if(u>.093f&&u<.834f)
                aim(pos,1.418f+.281f*u,b.p,1.822f+.111f*sinf(u*Pi),43.289f-3.876f*u,1);
            bars=beat;
        }
        if(m.casting())
        {
            const float release=m.oni.time-m.oni.duration;
            const float cut=ease(m.oni.time/.33f)*(1-ease((release-.077f)/(m.trial.boss==Raijin?.621f:.27f)));
            const V away=m.markLine*(-1);
            // Shift the framing, never the committed attack. The dodging
            // player can clear the original mark by more than four metres.
            const float gap=(a.p-m.centreMark).length();
            const float clearance=ease((gap-.67f)/3.32f);
            const float radius=m.trial.boss==Raijin?6.92f:5.718f+clearance*1.371f;
            const V base=m.trial.boss==Raijin?b.p+(a.p-b.p)*.66f:
                m.centreMark+(a.p-m.centreMark)*.456f+(b.p-m.centreMark)*.157f;
            aim(base-away*radius+away.right()*.684f,(m.trial.boss==Yuki?4.295f:3.373f)+.637f*clearance,
                base+away*.236f,m.trial.boss==Tengu?1.219f:.597f,58.43f,cut*.943f);
        }
        if(m.change>0&&m.mirror)
        {
            const float u=m.change/MirrorLength;
            const float tilt=ease((u-.106f)/.481f);
            const float cut=ease(u/.112f)*(1-ease((u-.762f)/.238f));
            // Stage the two gates on opposite sides of the moon. If the
            // fighters line up with the lens, dolly sideways to preserve both silhouettes.
            V position=b.p-dir(-.294f+.616f*u)*3.633f;
            const float side=mix(-.362f,-1.571f,ease((.31f-pair.unit().x)/.174f));
            V overlook={1.24f+side+1.728f*(u-.611f),7.349f};
            position=position+(overlook-position)*tilt;
            V target=b.p+(V{1.527f,-2.36f}-b.p)*tilt;
            aim(position,1.676f-1.039f*tilt,target,1.51f+2.913f*tilt,38.2f+17.6f*tilt,cut);
            bars=cut;
        }
        if(m.shadowLive()&&!m.lastStand)
        {
            const float framing=ease(m.echoAge/.271f)*(1-ease((m.echoAge-ShadowDelay)/ShadowFade));
            // Keep the two lane edges and the player's feet visible together.
            const V axis=m.echoAxis*(-1);
            aim(m.echoTarget-axis*5.37f+axis.right()*2.017f,3.828f,
                m.echoTarget+axis*1.176f,.79f,56.2f,framing*.743f);
        }
        if(a.act==Impale)
        {
            const float u=a.progress();
            const float cut=ease(u/.224f)*(1-ease((u-.56f)/.43f));
            aim(a.p+pair*.5f+pair.unit().right()*3.776f,1.018f+.39f*u,
                a.p+pair*.473f,1.078f,38.5f,cut);
            bars=maxf(bars,.67f*cut);
        }
        if(m.lastStand&&!m.result)
        {
            const V axis=m.endingDir,side=axis.right();
            const float progress=m.finalTime;
            float reveal=ease((progress-.239f)/.37f);
            V start=a.p+axis*2.131f-side*.867f;
            V end=m.centre-side*6.37f-axis*.556f;
            V target=a.p+axis*.219f-side*.163f;
            const float dolly=ease(m.judgementAge/.474f);
            aim(start+(end-start)*reveal,.787f+.515f*reveal,target+(m.centre-target)*reveal,
                1.173f-.197f*reveal,37.14f+13.7f*reveal,dolly);
            bars=dolly;
        }
        if(m.result)
        {
            const float u=sat(m.endTime/2.36f);
            V side=pair.unit().right();
            V centre=a.p+pair*.541f;
            float radius=2.832f+minf(2.48f,d*.544f)+u*.902f;
            V pos=centre-side*radius+pair.unit()*(1.021f-u*2.17f);
            aim(pos,1.017f+.581f*u,centre,1.109f-.326f*u,37.61f+u*5.147f,1);
            if(m.result>0&&m.endTime>=1.883f)
            {
                // Cut back to the draw angle as the moon emerges again.
                float q=ease((m.endTime-1.883f)/1.872f);
                V ahead=dir(a.facing),right=ahead.right();
                V position=a.p+ahead*(2.161f+1.763f*q)-right*(.436f+1.564f*q);
                aim(position,.947f+.376f*q,a.p+ahead*.11f+right*(.025f+.419f*q),
                    1.129f-.057f*q,42.316f+q*.113f,1);
            }
            bars=1;
        }
        clearScenery(cp,height,yaw,pitch,fov,focusPlane);
        const float ash=m.result>0?ease((m.endTime-.742f)/1.11f):0;
        const float shine=m.cinematic?ease((time-.411f)/.675f):
            m.result>0?1-ease((m.endTime-1.892f)/1.042f):
            a.act==Prepare?1-ease(a.time/.229f):a.act==Iaido?ease(a.time/.153f):
            a.act==LastCut?ease((a.time-.352f)/.171f):1;
        const float halo=m.trial.boss!=Akaki?1.f:ease(eclipse/.63f)*(1-ease(((m.result>0?m.endTime:0)-.126f)/.824f))
            *(.79f+.21f*sat(m.change*4+(b.variant==BloodMoon&&b.act==Windup?b.progress():0)));
        const float danger=m.casting()?m.timeToBurst():b.act==Windup?b.duration-b.time+cleaveAt(b.variant):
            b.act==Cleave&&!b.landed?maxf(0,cleaveAt(b.variant)-b.time):-1.f;
        const P impact=collision(m);
#define OBORO_STAT(Name, Value) stats[Stat::Name]=(Value);
#include "FrameStats.inl"
#undef OBORO_STAT
    }
};
}
