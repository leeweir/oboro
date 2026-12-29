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
    void actor(const Fighter& f,int i,const Match& m)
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
        const float opening=!i&&m.cinematic?1-ease((t-.82f)/.44f):seal;
        const float exalt=f.act==Ascend?ease(f.time*2.24f)*(1-ease((f.time-1.53f)/.81f)):0;
        const float repel=f.act==Recoil?ease(f.time*5.4f)*(1-ease((f.time-1.21f)/1.08f)):0;
        const float draw=ease((unsheathe-.411f)/.656f);
        const float cutout=(!i&&m.cinematic)?ease((t-.851f)/.42f)*(1-ease((t-1.244f)/.67f)):0;
        auto& j=pose[i];
        float u=f.progress();
        float walk=f.speed;
        float stride=sinf(f.step)*walk;
        float breath=sinf(t*2.9f+i*1.56f);
        float run=f.act==Dash?sinf(Pi*u):0;
        float hurt=f.act==Stagger?sinf(Pi*sqrtf(u)):0;
        float dead=f.act==Fallen?ease(u):0;
        float guard=f.act==Guard?ease(f.time*15)*(1-seal):repel;
        bool art=f.act==Art;
        bool cutting=f.act==Cut||f.act==Cleave||art;
        float wind=f.act==Windup?ease(u*1.711f):0;
        const float falseStart=f.act==Windup&&m.feint?ease((u-.293f)/.152f)*(1-ease((u-.471f)/.208f)):0;
        wind*=1-.471f*falseStart;
        bool vertical=f.variant==HelmSplitter&&!art;
        bool pierce=f.variant==Spear&&(wind>0||cutting);
        bool vortex=f.variant==BloodMoon&&(wind>0||cutting);
        float ready=cutting?1-ease((u-.20f)/.20f):wind;
        if(f.act==Cut||art)ready*=ease(u/.17f);
        float slash=cutting?ease((u-(art?.258f:.19f))/(art?.414f:.39f)):0;
        float recover=cutting?ease((u-.62f)/.38f):0;
        const float flashCut=drawing&&f.act!=Prepare?ease((u-(f.act==LastCut?.29f:.135f))/(f.act==LastCut?.205f:.348f))*
            (1-ease((u-.72f)/.28f)):0;
        float strike=slash*(1-recover)+flashCut+thrust*.61f;
        float active=wind>0?wind:cutting?(f.act==Cleave?1.f:ease(u/.171f))*(1-recover):0;
        float reverse=f.variant==1?-1.f:1.f;
        float twist=(ready*.86f-strike*.99f)*reverse-(i?.16f:.148f)*(1-active)+.72f*guard;
        float spin=art?-2*Pi*ease((u-.012f)/.437f):vortex&&cutting?-2*Pi*ease((u-.047f)/.652f):0;
        twist+=opening*.553f-cutout*.394f+.372f*exalt+.729f*pull+.433f*run*turnAway-.427f*thrust;
        float lean=-(i?.183f:.102f)-walk*.167f-run*.61f-strike*.311f+hurt*.42f+exalt*.227f-.36f*repel-.087f*opening;
        float base=.852f-.199f*run-.06f*walk+.041f*stride*stride-.115f*strike-.493f*dead+.006f*breath-.163f*repel-.058f*opening-.087f*wind;
        base-=.281f*low+.223f*pull+.127f*stamp+.064f*thrust;
        lean-=.267f*pull+.476f*low+.16f*press;
        float still=.014f*breath;
        const float face=f.facing+angleDiff(f.facing,Pi+.042f)*exalt;
        j[Root]={f.p.x,base,f.p.z,0,-face+spin,0};
        j[Body]={0,still,0,lean-dead*1.13f,twist,.029f+stride*.05f+dead*.22f-.12f*strike*reverse-.37f*run*turnAway+.132f*stamp};
        j[Head]={0,.666f,-.02f,-.121f-lean*.41f+still+.173f*exalt+(m.cinematic?.09f:0)-.141f*seal-.169f*ease((m.endTime-2.84f)/.648f),-twist*.76f,.027f+breath*.025f};
        j[Belt]={0,.02f,0,lean*.48f,twist*.65f,0};
        Axes root=Axes::rotate(0,-f.facing,0);
        P velocity=root.inv()*P{f.strideDir.x,0,f.strideDir.z};
        for(int side=0;side<2;++side)
        {
            const float s=side?1.f:-1.f;
            float lift=walk*maxf(0,s*cosf(f.step));
            P foot={s*(.369f+strike*.034f-walk*.183f),-base+.092f+.185f*lift,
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
            Axes sole=Axes::rotate(-.37f*lift-.639f*dead,angle,0);
            twoBone(j[side?RThigh:LThigh],j[side?RShin:LShin],&j[side?RFoot:LFoot],
                    {s*.117f,0,0},foot,{s*.41f,.12f,-1},sole.x,.425f,.431f,sole);
        }
        P hand={.426f,.078f+still+.117f*walk,.081f+.22f*stride};
        P other={-.337f,.146f+.113f*walk,-.314f-.19f*stride};
        float yaw=-.38f,slope=-.318f+still*.8f;
        Axes torso=Axes::rotate(j[Body].rx,twist,j[Body].rz);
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
            if(vertical||art)other=blend(other,hand-P{.083f,.06f,-.07f},weight);
            if(pierce){swing=1.543f;other=blend(other,{-.327f,.41f,-.403f},weight);}
            yaw=mix(yaw,vertical?Pi*.49f:swing,weight);
            slope=mix(slope,pierce?.029f:vortex?.072f:over>0?1.45f-slash*2.11f:(.47f-slash*.96f)*reverse,weight);
        }
        hand=blend(hand,{-.06f,.218f,-.47f},guard);
        other=blend(other,{-.232f,.137f,-.424f},guard);
        yaw=mix(yaw,.18f,guard);slope=mix(slope,1.21f,guard);
        hand=blend(hand,{.39f,.001f,.54f},run);
        other=blend(other,{-.45f,.47f,.29f},run);
        yaw=mix(yaw,-1.11f,run);
        slope=mix(slope,-.055f,run);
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
        if((!i&&m.cinematic&&t<1.58f)||seal>0)
        {
            float release=seal>0?1-seal:ease((t-1.067f)/.437f);
            float sweep=seal>0?1-seal:ease((t-1.067f)/.268f);
            float curve=.051f*draw*draw;
            const float axis=-2.053f-.945f*draw-.137f*sinf(draw*Pi);
            const float pitch=-.143f+.034f*draw;
            Axes sliding=Axes::rotate(0,axis,pitch);
            P grip=blend({-.118f,.129f,-.396f},{.665f,.332f,-.391f},draw);
            grip=grip+P{.024f,.039f,-.156f}*sinf(draw*Pi);
            mouth=blend(grip+sliding*P{.153f+1.216f*draw,curve,0},mouth,release);
            sayaYaw=mix(axis,sayaYaw,release);
            sayaSlope=mix(pitch+.081f*draw,sayaSlope,release);
            Axes scabbard=Axes::rotate(0,sayaYaw,sayaSlope);
            hand=blend(grip,hand,sweep);
            other=blend(mouth+scabbard.x*.083f,other,release);
            yaw=mix(axis,yaw-2*Pi,sweep);
            slope=mix(pitch,slope,sweep)+.295f*sinf(sweep*Pi);
            left=Axes::rotate(0,mix(sayaYaw,-.838f,release),mix(sayaSlope,.215f,release));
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
            yaw=mix(yaw,tangent-(2*Pi+tangent+.172f)*openingArc,aligned);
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
        if(vertical||art)
        {
            float clasp=active*(1-recover);
            other=blend(other,hand-blade.x*.118f+blade.y*.016f,clasp);
            left=Axes::rotate(0,mix(-.838f,yaw,clasp),mix(.215f,slope,clasp));
        }
        // Wrist targets live in root space, so subtract the animated chest offset.
        const P chest{0,still,0};
        P pole=torso.inv()*P{1,-.57f,.82f};
        twoBone(j[RArm],j[RFore],&j[Katana],{.213f,.499f,0},torso.inv()*(hand-chest),pole,
                {1,0,.1f},.318f,.335f,torso.inv()*blade);
        twoBone(j[LArm],j[LFore],&j[Palm],{-.213f,.499f,0},torso.inv()*(other-chest),{-1,-.34f,.85f},
                {1,0,.14f},.318f,.335f,torso.inv()*left);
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
        for(int n=0;n<6;++n)
        {
            float wave=sinf(t*4.2f-n*.97f)+.43f*sinf(t*3.01f+n*.57f)+.45f*repel;
            wave+=.282f*sinf(t*13.38f-n*.594f)*walk+.586f*run*turnAway+.561f*flashCut;
            j[Tail+n]={n?-.2f:-.15f,n?0.f:.58f,n?0.f:.168f,
                       .097f*wave,n?.173f*wave:.845f+walk*.26f+.432f*run+.312f*pull,
                       n?.134f*cosf(t*4.2f-n*.96f):.19f+wave*.09f};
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
    P collision(const Match& m)const
    {
        P point={m.contact.x,1.28f,m.contact.z};
        if(m.cues&Mikiri){point.y=.169f;return point;}
        if(!(m.cues&(Parry|Block|Hit|Hurt|Judgement)))return point;
        const bool foe=(m.cues&Hurt)!=0;
        const Edge a=bladeEdge(pose[foe?1:0],foe?1:0);
        const P u=a.tip-a.base;
        const float aa=u.dot(u);
        if(m.cues&(Parry|Block))
        {
            const Edge b=bladeEdge(pose[1],1);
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
            V side=centre+sight.right()*(5.72f+.197f*d)-sight*(1.566f-.566f*q);
            aim(side,1.453f+.198f*q,centre,1.264f,46.918f,power);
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
        const float ash=m.result>0?ease((m.endTime-.742f)/1.11f):0;
        const float shine=m.cinematic?ease((time-.411f)/.675f):
            m.result>0?1-ease((m.endTime-1.892f)/1.042f):
            a.act==Prepare?1-ease(a.time/.229f):a.act==Iaido?ease(a.time/.153f):
            a.act==LastCut?ease((a.time-.352f)/.171f):1;
        const float halo=ease(eclipse/.63f)*(1-ease(((m.result>0?m.endTime:0)-.126f)/.824f))
            *(.79f+.21f*sat(m.change*4+(b.variant==BloodMoon&&b.act==Windup?b.progress():0)));
        const float danger=b.act==Windup?b.duration-b.time+cleaveAt(b.variant):
            b.act==Cleave&&!b.landed?maxf(0,cleaveAt(b.variant)-b.time):-1.f;
        const P impact=collision(m);
#define OBORO_STAT(Name, Value) stats[Stat::Name]=(Value);
#include "FrameStats.inl"
#undef OBORO_STAT
    }
};
}
