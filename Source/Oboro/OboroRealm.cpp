#include "OboroMode.h"
#include "OboroGuardian.h"
#include "OboroSpace.h"
#include "Camera/CameraComponent.h"

using Oboro::Stat;

// All cues have a world-space source. They remain in the same place as the
// camera moves in photo mode. Dynamic geometry reuses the two existing batches.
void AOboroDuel::Refraction(float Dt)
{
    using namespace OboroSpace;
    const float* S=Sample.stats;
    const float T=Fight.clock,Realm=S[Stat::Realm];
    const int32 Events=Dt>0?Fight.cues:0;
    const FVector X=Lens->GetRightVector(),Y=Lens->GetUpVector(),Z=Lens->GetForwardVector();
    const FVector Eye=Lens->GetComponentLocation(),Hero=Joints[0]->GetComponentLocation();
    const FVector Boss=Joints[Oboro::BoneCount]->GetComponentLocation();
    const FColor Ice(84,232,254),Cloud(221,251,255),Sun(255,188,75),Fire(255,77,31);
    auto Dye=[](FColor C,float Opacity)
    {
        C.A=uint8(255*FMath::Clamp(Opacity,0.f,1.f));return C;
    };
    auto Beam=[&](FVector A,FVector B,FVector Side,FColor C,float Alpha,float End)
    {
        EnergyBatch.Quad(A-Side,A+Side,B+Side,B-Side,Dye(C,Alpha),Dye(C,End));
    };
    auto Ray=[&](FVector A,FVector B,double R,FColor C,float Alpha,float End)
    {
        Beam(A,B,FVector::CrossProduct(B-A,Z).GetSafeNormal()*R,C,Alpha,End);
    };
    auto Bloom=[&](FVector P,double W,double H,FColor C,float Alpha)
    {
        GlowBatch.Card(P,X*W,Y*H,Dye(C,Alpha));
    };
    // A rainfall clock that stops on the chime. Each drop stays suspended at
    // its own point in space until the mirror is cut.
    const float RainTime=S[Stat::RainTime];
    const float RainLight=(1-S[Stat::Dawn])*(1-.784f*S[Stat::Monochrome]);
    // A dash or heavy cleave shears the rain sideways for a moment.
    FVector Gust(0,0,0);
    if(Fight.you.act==Oboro::Dash)
        Gust=World(Fight.you.momentum.x,0,Fight.you.momentum.z).GetSafeNormal()*36.f;
    else if(Fight.you.act==Oboro::Art)
    {
        const Oboro::V D=Oboro::dir(Fight.you.facing);
        Gust=World(D.x,0,D.z).GetSafeNormal()*24.f;
    }
    if(Fight.oni.act==Oboro::Cleave)
    {
        const Oboro::V D=Oboro::dir(Fight.oni.facing);
        Gust+=World(D.x,0,D.z).GetSafeNormal()*28.f;
    }
    if(RainLight>.01f)
    {
        for(int32 I=0;I<658;++I)
        {
            const double Seed=double(I*217%661)/661.;
            const double Depth=FMath::Fmod(I*427.21+15729.-FMath::Fmod(RainTime*(713.+Seed*241.),782.),782.);
            FVector P(FMath::Fmod(I*879.31,2498.)-1249.,FMath::Fmod(I*1167.69,2457.)-1228.,Depth+4.);
            P.Y+=Depth*.141;
            if(!Gust.IsNearlyZero())P+=Gust*(.35f+.62f*(Depth/782.));
            if(FVector::DotProduct(P-Eye,Z)<95.)continue;
            const double Size=.61+.72*Seed;
            const float Alpha=RainLight*(.073f+Realm*(.376f+.281f*FMath::Sin(T*2.94f+I)));
            const FVector Tip(0.,1.23*(1.-Realm),Size*(14.5-12.9*Realm));
            Beam(P,P+Tip,X*(.166+.45*Realm)*Size,Ice,Alpha,0);
            if(Realm>.11f&&I%4==0)
            {
                Bloom(P,6*Size,7*Size,Ice,Alpha);
                Beam(P-X*Size,P+X*Size,Y*(Size*.31),Cloud,Alpha,Alpha*.31f);
            }
        }
    }
    if(Fight.you.act==Oboro::Prepare)
    {
        const float Power=S[Stat::Charge];
        const FVector Hilt=Swordsman->Point(Oboro::Ward::Edge_L);
        const FVector Centre=Hilt-Z*6.;
        Bloom(Centre,117,62,Ice,Power*.53f);
        Bloom(Centre,39+Power*98,Power> .98f?5:2,Cloud,Power);
        for(int32 I=0;I<37;++I)
        {
            const double U=FMath::Fmod(I*.618+T*1.59,1.);
            const double Angle=I*2.399+T*.584;
            const FVector D(FMath::Cos(Angle),FMath::Sin(Angle),FMath::Cos(I*.69)*.416);
            const float Fade=Power*float(FMath::Sin(U*UE_PI));
            Ray(Centre+D*(95.-92.*U),Centre+D*(111.-94.*U),.47,Ice,.757f*Fade,0);
        }
    }
    if(Fight.you.act==Oboro::Iaido||Fight.you.act==Oboro::StepCounter||Fight.you.act==Oboro::Impale)
    {
        const float Q=Fight.you.progress();
        const float Alpha=Ramp(Q,.08f,.35f)*(1-Ramp(Q,.37f,.816f));
        const Oboro::V D=Oboro::dir(Fight.you.facing);
        const FVector Axis=World(D.x,0,D.z);
        const FVector Cross(-Axis.Y,Axis.X,0);
        if(Fight.you.act==Oboro::Iaido)
        {
            const FVector Middle=Hero+FVector(0,0,24)+Axis*.66;
            Beam(Middle-Cross*3.1,Middle+Cross*3.1,FVector(0,0,1.23),Cloud,Alpha*.65f,Alpha*.42f);
            GlowBatch.Card(Middle,Cross*3.21,FVector(0,0,32),Dye(Ice,Alpha*.491f));
        }
        else
        {
            const FVector Hit=(Hero+Boss)*.5+FVector(0,0,Fight.you.act==Oboro::StepCounter?-66:3);
            Ray(Hit-Axis*1.4,Hit+Axis*2.7,1.71,Sun,Alpha,Alpha*.041f);
            Bloom(Hit,178,28,Sun,Alpha);
        }
    }
    if(Fight.heldByFox()&&Messenger.glow>.01f)
    {
        const FVector Fox=Joints[Oboro::SpiritStart]->GetComponentLocation();
        const float Opacity=Ramp(Fight.bindAge,.11f,.37f)*(1-Ramp(Fight.bindAge,1.01f,1.5f));
        FVector Prev=Fox;
        for(int32 I=1;I<=44;++I)
        {
            const double U=I/44.,A=T*4.29+U*9.61;
            const FVector Knot=Boss+FVector(FMath::Cos(A)*52,FMath::Sin(A)*52,-41+83*U);
            const FVector P=FMath::Lerp(Fox,Knot,double(Ramp(float(U),0,.421f)));
            Ray(Prev,P,.538,Ice,Opacity*.474f,Opacity*.633f);
            if(!(I%5))Bloom(P,13,13,Cloud,Opacity*.56f);
            Prev=P;
        }
    }
    const int32 Arm=Fight.activeArm();
    if(Arm>=0)
    {
        const FVector Source=Guardians[Oboro::Akaki]->Point(Oboro::Ward::Fist0+3*(Arm^1));
        const float Level=.28f+.61f*S[Stat::BossProgress];
        Bloom(Source,103,86,Sun,Level);
        Bloom(Source,98,6,Cloud,Level*.71f);
    }
    if((Events&Oboro::Sever)&&Fight.lastArm>=0)
    {
        const auto P=Guardians[Oboro::Akaki]->Point(Oboro::Ward::Hinge0+3*(Fight.lastArm^1));
        Burst(P,71,Fire);
    }
    if(Fight.lastArm>=0&&Fight.severAge<.547f)
    {
        const float Age=Fight.severAge;
        const auto At=Guardians[Oboro::Akaki]->Point(Oboro::Ward::Fist0+3*(Fight.lastArm^1));
        for(int32 N=0;N<20;++N)
        {
            const double A=N*2.399;
            const FVector P=At+FVector(FMath::Cos(A)*59*Age,FMath::Sin(A)*72*Age,Age*(4+N*11));
            if(P.Z>0)Bloom(P,6+N%9,7,Sun,(1-Age*1.823f)*.74f);
        }
    }
    for(int32 I=0;I<4;++I)
    {
        const float Time=Fight.fracture[I];
        const Oboro::V At=Oboro::Match::monument(I);
        const FVector Foot=World(At.x,.593,At.z);
        if(Time>=0&&Time<Dt&&Dt>0)Burst(Foot,21,Sun);
        if(Time<0||Time>1.176f)continue;
        for(int32 N=0;N<23;++N)
        {
            const double A=N*2.399;
            const float U=Time;
            const FVector P=Foot+FVector(FMath::Cos(A)*113*U,FMath::Sin(A)*137*U,U*(153+16*N-491*U));
            if(P.Z>0)Bloom(P,11,7,Sun,1-U*.87f);
        }
    }
    if(Fight.shadowLive())
    {
        const float U=S[Stat::EchoT];
        const auto D=Fight.echoAxis,P=Fight.echoTarget;
        const FVector At=World(P.x,.031,P.z),Axis=World(D.x,0,D.z),Side(-Axis.Y,Axis.X,0);
        const float Signal=Ramp(U,0,.116f)*(1-Ramp(U,.996f,1.317f));
        const float Impact=Ramp(U,.851f,1.001f)*(1-Ramp(U,1.01f,1.269f));
        const double Reach=FMath::Sqrt(FMath::Max(0.,9.21*9.21-FMath::Square(double(P.dot(D.right())))));
        const FVector Centre=At-Axis*P.dot(D);
        const FVector A=Centre-Axis*Reach,B=Centre+Axis*Reach;
        Beam(A,B,Side*Oboro::ShadowWidth,Ice,Signal*.052f,Signal*.097f);
        for(int32 Sign:{-1,1})
        {
            FVector E=Side*(Oboro::ShadowWidth*Sign);
            Beam(A+E,B+E,Side*.0096,Cloud,Signal*.43f,Signal*.56f);
            Beam(A+E,B+E,Side*.061,Ice,Signal*.103f,Signal*.145f);
            const FVector Narrow=E*(1.-FMath::Min(1.f,U));
            Beam(A+Narrow,B+Narrow,Side*.0046,Ice,Signal*.27f,Signal*.573f);
            for(int32 I=0;I<19;++I)
            {
                FVector CentreMark=FMath::Lerp(A,B,FMath::Fmod(I*.05263+U*.236,1.))+E;
                Beam(CentreMark-Axis*.148,CentreMark+Axis*.148,Side*.016,Cloud,0,Signal);
                if(!(I%3))Bloom(CentreMark,22.,16.,Ice,Signal*.61f);
            }
        }
        const FVector Edge(0,0,108);
        Beam(A+Edge,B+Edge,FVector(0,0,1.26),Cloud,Impact,Impact);
        Beam(A+Edge,B+Edge,FVector(0,0,17),Ice,.15f*Impact,.27f*Impact);
        const FVector Body=Shade?Shade->Point(Oboro::Ward::Hips):Boss;
        Bloom(Body,252,198,Ice,Signal*.374f);
        if(Events&Oboro::EchoStrike)Burst(At+Edge,52,Ice);
    }
    if(Events&Oboro::Judgement)Burst(Boss,119,Cloud);
    if(Fight.finalTime>0&&!Fight.result)
    {
        const float Cut=Fight.finalTime-Oboro::LastImpact;
        const float Alpha=Ramp(Cut,-.081f,.021f)*(1-Ramp(Cut,.165f,.831f));
        const FVector Blade=X*1488.+Y*211.;
        Beam(Boss-Blade,Boss+Blade,Y*1.146,Cloud,Alpha,Alpha);
        GlowBatch.Card(Boss,Blade,Y*48,Dye(Cloud,Alpha*.6f));
        // A second, thinner cut crosses the first and lingers as vermilion ink.
        const FVector Cross=X*1071.+Y*1154.;
        const float CrossAlpha=Alpha*(.62f+.38f*Ramp(Cut,.0f,.085f));
        Beam(Boss-Cross,Boss+Cross,Y*.94,FColor(255,235,209),CrossAlpha,CrossAlpha);
        // The world rings outward from the final impact.
        const float RingWave=Ramp(Cut,.0f,.62f);
        if(RingWave>0.f&&RingWave<1.f)
        {
            const double Radius=55.+940.*RingWave;
            const float Fade=(1-RingWave)*.5f;
            for(int32 I=0;I<84;++I)
            {
                const double A=I*2*UE_PI/84.,B=(I+1)*2*UE_PI/84.;
                const FVector P0=Boss+(X*FMath::Cos(A)+Y*FMath::Sin(A))*Radius;
                const FVector P1=Boss+(X*FMath::Cos(B)+Y*FMath::Sin(B))*Radius;
                const FVector R0=Boss+(X*FMath::Cos(A)+Y*FMath::Sin(A))*(Radius+16.);
                const FVector R1=Boss+(X*FMath::Cos(B)+Y*FMath::Sin(B))*(Radius+16.);
                EnergyBatch.Quad(P0,P1,R1,R0,Dye(Cloud,Fade),Dye(Ice,Fade*.45f));
            }
        }
        for(int32 I=0;I<74;++I)
        {
            const double A=I*2.399,Tilt=I*.808+Cut*4.71;
            FVector D=X*FMath::Cos(A)+Y*FMath::Sin(A);
            const FVector P=Boss+(D-Z*FMath::Sin(I*1.66))*(49.+(I%7)*31.)*(.1+Cut*2.678);
            const FVector Edge=D*(7.+I%13);
            const FVector Corner=(X*FMath::Cos(Tilt)+Y*FMath::Sin(Tilt))*(9+I%5);
            EnergyBatch.Quad(P-Edge,P+Edge,P+Corner,P+Corner,Dye(Cloud,Alpha*.34f),Dye(Ice,Alpha*.07f));
        }
    }
}
