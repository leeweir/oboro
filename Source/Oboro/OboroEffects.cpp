#include "OboroMode.h"
#include "OboroGuardian.h"
#include "OboroFrostPlayer.h"
#include "OboroSpace.h"
#include "ProceduralMeshComponent.h"
#include "Camera/CameraComponent.h"

using Oboro::Stat;

namespace
{
FColor Tint(FColor C,float Value)
{
    C.A=uint8(FMath::Clamp(Value,0.f,1.f)*255);
    return C;
}
}

void FOboroBatch::ApplyQuads(UProceduralMeshComponent* Mesh)
{
    if(P.IsEmpty())
    {
        if(bVisible)Mesh->SetMeshSectionVisible(0,false);
        bVisible=false;
        return;
    }
    // A larger burst can grow the section. Unused quads collapse to zero area
    // so that smaller bursts reuse the same index buffer and scene proxy.
    if(P.Num()>Capacity)
    {
        const int32 Size=Align(P.Num(),512);
        UV.Reserve(Size);
        Faces.Reserve(Size/4*6);
        for(int32 N=Capacity;N<Size;N+=4)
        {
            UV.Append({FVector2D(0,0),FVector2D(1,0),FVector2D(1,1),FVector2D(0,1)});
            Faces.Append({N,N+1,N+2,N,N+2,N+3});
        }
    }
    P.SetNumZeroed(UV.Num(),EAllowShrinking::No);
    C.SetNumZeroed(UV.Num(),EAllowShrinking::No);
    Upload(Mesh);
}
void FOboroBatch::Upload(UProceduralMeshComponent* Mesh)
{
    if(Capacity!=P.Num())
    {
        Capacity=P.Num();
        Mesh->CreateMeshSection(0,P,Faces,{},UV,C,{},false);
#if !UE_BUILD_SHIPPING
        ++Creates;
#endif
    }
    else
    {
        Mesh->UpdateMeshSection(0,P,{},{},C,{});
        if(!bVisible)Mesh->SetMeshSectionVisible(0,true);
#if !UE_BUILD_SHIPPING
        ++Updates;
#endif
    }
    bVisible=true;
}
void AOboroDuel::Burst(const FVector& Point,int32 Count,FColor Color)
{
    for(int32 I=0;I<Count;++I)
    {
        FOboroSpark& Particle=Embers.AddDefaulted_GetRef();
        Particle.Start=Point;
        Particle.Velocity=(Random.VRand()+FVector(0,0,.334))*Random.FRandRange(154,898);
        Particle.Life=Random.FRandRange(.229f,.737f);
        Particle.Length=Random.FRandRange(9.3f,37.14f);
        Particle.Color=I%4==0?FColor(255,244,197):Color;
    }
    if(Embers.Num()>243)Embers.RemoveAt(0,Embers.Num()-243,EAllowShrinking::No);
}
void AOboroDuel::Atmosphere(float Dt)
{
    using namespace OboroSpace;
    auto& Energy=EnergyBatch;
    auto& Glow=GlowBatch;
    auto& Foliage=LeafBatch;
    Energy.Reset(2048);
    Glow.Reset(1024);
    float T=Fight.clock;
    float Delta=Dt*Fight.slow;
    const int32 Flags=Dt>0?Fight.cues:0;
    const float* S=Sample.stats;
    FVector Right=Lens->GetRightVector(),Up=Lens->GetUpVector(),Normal=Lens->GetForwardVector();
    FVector Hero=Joints[0]->GetComponentLocation();
    FVector Boss=Joints[Oboro::BoneCount]->GetComponentLocation();
    auto Light=[&](const FVector& Position,double X,double Y,FColor Color,float Opacity)
    {
        if(Opacity>.001f)Glow.Card(Position,Right*X,Up*Y,Tint(Color,Opacity));
    };
    const FColor Cold(68,206,255),Hot(255,56,19),Gold(255,152,41),White(249,249,236);
    const bool bWinter=Fight.trial.boss==Oboro::Yuki,bStorm=Fight.trial.boss==Oboro::Raijin,bRaven=Fight.trial.boss==Oboro::Tengu;
    const float StormSway=bStorm?3.4f+7.2f*FMath::Min(1.f,S[Stat::BurstAge]/.32f):0.f;
    for(int32 I=0;I<Lanterns.Num();++I)
    {
        const FOboroLantern& L=Lanterns[I];
        const float S2=L.Size;
        // The softly glowing halo belongs in front of the entire stone casing.
        // Offset towards the eye, not along the camera normal, to keep side
        // lanterns centred when a close-up is shot with a narrow aperture.
        FVector Base=L.Position;
        if(StormSway>0)
            Base+=FVector(FMath::Sin(2.71*T+I*1.37)*StormSway*.072,
                FMath::Sin(1.93*T+I*1.71)*StormSway*.061,
                FMath::Sin(2.19*T+I*.83)*StormSway*.052);
        const FVector Ray=Lens->GetComponentLocation()-Base;
        const double Depth=FMath::Max(1.,Ray.Size());
        const double Size=FMath::Max(.21,1.-(84.*S2)/Depth);
        FVector P=Base+Ray*(1.-Size);
        float Flicker=.65f+.078f*FMath::Sin(5*T+I)+.04f*FMath::Cos(11*T+I*7);
        Light(P,192*S2*Size,192*S2*Size,FColor(255,114,37),Flicker*.833f);
        Light(P,318*S2*Size,285*S2*Size,FColor(249,65,17),.113f);
    }
    for(int32 K=0;K<2;++K)
    {
        if(K&&Frost&&Fight.trial.boss==Oboro::Yuki)
        {
            // Follow the actual fan pivots. Never leave a katana trail in empty air.
            const auto& A=Fight.oni;
            const bool bSpell=Fight.casting(),bUnblockable=A.variant==Oboro::BloodMoon;
            const float Reveal=1-S[Stat::Ash];
            const float Warning=(bSpell||A.act==Oboro::Windup)?A.progress():0;
            const FVector Cue=Frost->LightPoint(Fight);
            const FColor Ice(140,228,255);
            if(Warning>0)
            {
                Light(Cue,124,124,bSpell?Ice:bUnblockable?Hot:Gold,.51f*Warning*Reveal);
                Light(Cue,208,6,White,.83f*S[Stat::ParryWindow]);
                Light(Cue,43,76,White,.87f*S[Stat::ParryWindow]);
            }
            for(int32 Side=0;Side<2;++Side)
            {
                const FVector Tip=Frost->FanTip(Side!=0);
                Light(Tip,37,37,Cold,(.19f+.37f*Warning)*Reveal);
                const auto& Trail=Frost->Sweep[Side];
                for(int32 J=1;J<Trail.Num();++J)
                {
                    const auto& Old=Trail[J];
                    const auto& New=Trail[J-1];
                    if(Old.Stroke!=New.Stroke||FVector::DistSquared(Old.Tip,New.Tip)>112.*112.)continue;
                    // Smooth only long gaps between actual recorded tips. Break
                    // the strip across a cut, a new gesture, or a teleport.
                    const auto Neighbour=[&](int32 N,const FFrostTrace& V)->const FFrostTrace&
                    {
                        return Trail.IsValidIndex(N)&&Trail[N].Stroke==V.Stroke&&
                            FVector::DistSquared(Trail[N].Tip,V.Tip)<112.*112.?Trail[N]:V;
                    };
                    const auto& Prev=Neighbour(J+1,Old);
                    const auto& Next=Neighbour(J-2,New);
                    const int32 Steps=FMath::Clamp(FMath::CeilToInt(FVector::Dist(Old.Tip,New.Tip)/12.),1,5);
                    FVector Base=Old.Base,Edge=Old.Tip;
                    for(int32 I=1;I<=Steps;++I)
                    {
                        const double U=double(I)/Steps;
                        auto Point=[&](FVector FFrostTrace::* Part)
                        {
                            if(I==Steps)return New.*Part;
                            return FMath::CubicInterp(Old.*Part,(New.*Part-Prev.*Part)*.5,
                                New.*Part,(Next.*Part-Old.*Part)*.5,U);
                        };
                        const FVector Pivot=Point(&FFrostTrace::Base),End=Point(&FFrostTrace::Tip);
                        const float Age=T-FMath::Lerp(Old.Time,New.Time,float(U)-.5f/Steps);
                        const float Alpha=Reveal*(1-Oboro::ease(Age/.19f));
                        auto Stroke=[&](double From,double To,FColor Dye,float Inner,float Outer)
                        {
                            Energy.Quad(FMath::Lerp(Base,Edge,From),FMath::Lerp(Pivot,End,From),
                                FMath::Lerp(Pivot,End,To),FMath::Lerp(Base,Edge,To),
                                Tint(Dye,Alpha*Inner),Tint(Dye,Alpha*Outer));
                        };
                        Stroke(.08,.71,Cold,0,.159f);
                        Stroke(.71,.952,Ice,.159f,.51f);
                        Stroke(.952,.98,White,.81f,.96f);
                        Stroke(.98,1.06,Cold,.64f,0);
                        Stroke(.49,.504,White,.5f,.04f);
                        Stroke(.786,.803,Ice,.32f,.05f);
                        Base=Pivot;Edge=End;
                    }
                }
            }
            // Bright tips of individual pins in the floating moon, in its rotating frame.
            const FTransform Moon=Frost->GetBoneTransform(Frost->GetBoneIndex(TEXT("moon")));
            for(int32 I=0;I<6;++I)
            {
                const double Theta=I*UE_DOUBLE_PI/3.;
                const FVector Gem=Moon.TransformPosition(FVector(-4.73*FMath::Sin(Theta),-24.*FMath::Sin(Theta),24.*FMath::Cos(Theta)));
                const float Gleam=.5f+.5f*FMath::Cos(T*3.6f-I*1.047f);
                Light(Gem,24,24,Ice,(.114f+.217f*Gleam+.152f*Warning)*Reveal);
            }
            continue;
        }
        const float Reveal=K?1-S[Stat::Ash]:S[Stat::BladeReveal];
        const FVector End=(K?Guardians[Fight.trial.boss]:Swordsman)->Point(Oboro::Ward::Tip_R);
        FColor Hue=K?Hot:Cold;
        float Density=1.f,Core=1.f;
        if(!K)
        {
            switch(Fight.you.act)
            {
            case Oboro::Art:Hue=FColor(99,242,255);Density=1.18f;Core=1.15f;break;
            case Oboro::Iaido:case Oboro::StepCounter:Hue=FColor(255,75,29);Density=1.22f;Core=1.3f;break;
            case Oboro::Impale:Hue=FColor(255,179,58);Density=1.1f;Core=1.2f;break;
            case Oboro::LastCut:Hue=FColor(255,241,196);Density=1.28f;Core=1.45f;break;
            case Oboro::Prepare:Hue=FColor(255,210,122);Density=.72f;Core=.8f;break;
            case Oboro::Cut:case Oboro::Guard:
                if(Fight.you.variant==1){Hue=FColor(255,90,37);Density=1.08f;}
                else if(Fight.you.variant==2){Hue=FColor(255,161,38);Density=1.18f;Core=1.18f;}
                else {Hue=FColor(255,215,156);Density=1.02f;}
                break;
            default:break;
            }
        }
        else if(Fight.oni.act==Oboro::Invoke||Fight.oni.act==Oboro::Ascend)
        {
            Hue=bWinter?FColor(102,221,255):bStorm?FColor(61,255,198):bRaven?FColor(255,98,32):FColor(255,42,12);
            Density=1.16f;Core=1.2f;
        }
        else switch(Fight.oni.variant)
        {
        case Oboro::Backcut:Hue=FColor(255,74,28);Density=1.12f;Core=1.12f;break;
        case Oboro::HelmSplitter:Hue=FColor(255,150,37);Density=1.24f;Core=1.3f;break;
        case Oboro::BloodMoon:Hue=FColor(255,28,6);Density=1.34f;Core=1.5f;break;
        case Oboro::Spear:Hue=FColor(255,178,72);Density=1.14f;Core=1.25f;break;
        default:Hue=FColor(255,138,45);Density=1.02f;break;
        }
        const float Warning=K&&Fight.oni.act==Oboro::Windup?S[Stat::BossProgress]:0;
        Light(End,68,68,Hue,(.372f+.44f*Warning)*Reveal);
        if(Warning>0)
        {
            FColor Telegraph=Fight.oni.variant==Oboro::BloodMoon?Hot:Gold;
            Light(End,128,128,Telegraph,.51f*Warning);
            Light(End,216,7,White,.91f*S[Stat::ParryWindow]);
            Light(End,39,67,White,S[Stat::ParryWindow]);
        }

        const auto* Track=History.track[K];
        auto Convert=[](const Oboro::P& P){return OboroSpace::World(P.x,P.y,P.z);};
        for(int32 J=1;J<Oboro::BladeHistory::Capacity;++J)
        {
            if(Track[J].brightness<=0)break;
            const FOboroBlade A{Convert(Track[J].base),Convert(Track[J].tip),0};
            const FOboroBlade B{Convert(Track[J-1].base),Convert(Track[J-1].tip),0};
            const float Alpha=Track[J].brightness;
            auto Slice=[&](double From,double To,FColor Base,float LightA,float LightB)
            {
                Energy.Quad(FMath::Lerp(A.Root,A.Tip,From),FMath::Lerp(B.Root,B.Tip,From),
                    FMath::Lerp(B.Root,B.Tip,To),FMath::Lerp(A.Root,A.Tip,To),
                    Tint(Base,Alpha*LightA),Tint(Base,Alpha*LightB));
            };
            Slice(.085,.975,Hue,0,.085f*Density);
            Slice(.153,.854,Hue,0,.244f*Density);
            Slice(.854,.958,Hue,.244f*Density,.62f*Density);
            Slice(.958,.985,White,.81f*Core,1.f*Core);
            Slice(.985,1.046,Hue,.69f*Density,0);
            for(double F:{.63,.72,.774})Slice(F,F+.006,White,.417f*Core,.043f*Core);
        }
    }
    auto Ring=[&](FVector Centre,double Radius,double Angle,double Spread,double Thickness,FColor C,float Intensity)
    {
        // Water catches the advancing edge most strongly. A fine, broken inner
        // register follows it like the engraved brass rings around the arena.
        double W=FMath::Max(.11,Radius-Thickness);
        const int32 N=(Spread>6.)?144:80;
        const bool bWide=Thickness>20.&&Radius>70.;
        auto Rim=[&](int32 Index)
        {
            double A=Angle+Spread*(double(Index)/N-.5);
            return FVector(FMath::Cos(A),FMath::Sin(A),0);
        };
        for(int32 I=0;I<N;++I)
        {
            FVector R=Rim(I),D=Rim(I+1);
            float V=FMath::Square(FMath::Sin(I*.493f+Radius*.017f));
            float A=Intensity*(.51f+.36f*V);
            Energy.Quad(Centre+R*W,Centre+D*W,Centre+D*Radius,Centre+R*Radius,Tint(C,0),Tint(C,A));
            if(bWide)
            {
                const double L=Radius-Thickness*.29;
                if(I%8<6)Energy.Quad(Centre+R*L,Centre+D*L,Centre+D*(L+.396),Centre+R*(L+.396),
                    Tint(C,Intensity*.95f),Tint(C,Intensity*.68f));
                if(I%2==0)
                {
                    FVector Axis=FMath::Lerp(R,D,.5).GetSafeNormal();
                    FVector Side(-Axis.Y,Axis.X,0);
                    bool bTall=(I%8==0);
                    FVector Q=Centre+Axis*(L-2.);
                    FVector P=Q-Axis*(bTall?FMath::Min(22.,Thickness*.46):4.);
                    const FVector Offset=Side*(bTall?.75:.36);
                    Energy.Quad(P-Offset*.21,P+Offset*.21,Q+Offset,Q-Offset,
                        Tint(C,Intensity*.13f),Tint(C,Intensity*1.73f));
                }
            }
            Energy.Quad(Centre+R*Radius,Centre+D*Radius,Centre+D*(Radius+.876),Centre+R*(Radius+.876),
                        Tint(C,Intensity*1.34f),Tint(C,Intensity*.58f));
        }
    };
    if(Fight.oni.act==Oboro::Windup)
    {
        FVector Centre(Boss.X,Boss.Y,2.35);
        const bool bPeril=Fight.oni.variant==Oboro::BloodMoon;
        float Width=bPeril?2*UE_PI:Fight.oni.variant==Oboro::Spear?1.16f:Fight.oni.variant==Oboro::HelmSplitter?1.88f:2.76f;
        Ring(Centre,S[Stat::AttackReach]*100,Fight.oni.facing,Width,27.+48.*S[Stat::BossProgress],bPeril?Hot:Gold,.117f+.269f*S[Stat::BossProgress]);
        if(bPeril)Ring(Centre,S[Stat::AttackReach]*100*(1.83-.83*S[Stat::BossProgress]),Fight.oni.facing,Width,11.,Hot,.28f);
        Light(Boss+FVector(0,0,40),155,155,Hot,S[Stat::BossProgress]*.474f);
        // Each guardian gathers a different element while the blade is drawn.
        const float Power=S[Stat::BossProgress];
        const FColor Dye=bRaven?FColor(255,120,38):bWinter?FColor(143,233,255):bStorm?FColor(80,255,208):FColor(255,74,22);
        for(int32 I=0;I<46;++I)
        {
            const double A=I*2.399+T*(.55+.16*Fight.trial.boss);
            const float U=FMath::Fmod(I*.618f+T*(.42f+.13f*Fight.trial.boss),1.f);
            const float R=(1-U)*(112.f+92.f*Power);
            const float Z=8.f+U*(188.f+122.f*Power)+FMath::Sin(T*2.4f+I)*9.f;
            const FVector Pt=Centre+FVector(FMath::Cos(A)*R,FMath::Sin(A)*R,Z);
            const float Luster=Power*(.18f+.4f*U);
            if(bWinter)Light(Pt,7.f+10.f*Power,26.f+20.f*Power,Dye,Luster);
            else if(bRaven)Light(Pt,30.f+18.f*Power,6.f+4.f*Power,Dye,Luster);
            else if(bStorm)Light(Pt,24.f+16.f*Power,4.5f,Dye,Luster*.86f);
            else Light(Pt,12.f+8.f*Power,12.f+8.f*Power,Dye,Luster);
        }
    }
    else if(Fight.oni.act==Oboro::Cleave&&bRaven)
    {
        // A raven's dive sheds feathers along the swing.
        const float U=S[Stat::BossProgress];
        for(int32 I=0;I<20;++I)
        {
            const double A=I*2.399+U*2.1;
            const FVector Pt=Boss+FVector(FMath::Cos(A)*120*(.4+U),FMath::Sin(A)*120*(.4+U),22+U*170+I%5*13);
            Light(Pt,27.f,5.f,FColor(255,108,34),.34f*FMath::Sin(U*UE_PI));
        }
    }
    if(Fight.parryFX>0)
    {
        const float U=FMath::Clamp(Fight.parryFX/.612f,0.f,1.f);
        const FVector Centre(Hero.X,Hero.Y,2.35);
        Ring(Centre,18.f+480.f*(1-U),0,2*UE_PI,16.f+26.f*U,Cold,.5f*U);
        Ring(Centre,8.f+300.f*(1-U),0,2*UE_PI,6.f,White,.34f*U);
        Light(Centre+FVector(0,0,92),300.f*U,240.f*U,Cold,.32f*U);
    }
    if(Messenger.glow>.02f)
    {
        const int32 Index=Oboro::SpiritStart;
        FVector Soul=Joints[Index]->GetComponentLocation();
        const bool bReturned=Fight.result>0&&Fight.endTime>1.956f;
        Light(Soul,247,211,FColor(93,207,255),Messenger.glow*(bReturned?.118f:.227f));
        if(Delta>.0005f&&!bReturned)
            for(int32 I=0;I<3;++I)
            {
                bool bRelease=Messenger.phase>.713f;
                Burst(Joints[Index+(bRelease?I*5+1:20+6*I)]->GetComponentLocation(),bRelease?4:1,FColor(119,232,255));
            }
        if(bReturned)
        {
            const bool bUntouched=Fight.you.hp>99.9f;
            const float A=Ramp(Fight.endTime,2.05f,2.69f);
            for(int32 I=0;I<(bUntouched?57:21);++I)
            {
                const float Phase=I*2.401f+.93f*Fight.endTime;
                const float H=FMath::Fmod(43.f*Fight.endTime+93.871f*I,187.f);
                const float Width=49.f+I*1.72f;
                const FVector Mote=Soul+FVector(Width*FMath::Sin(Phase),Width*FMath::Cos(Phase),H-72);
                const float Spark=A*FMath::Square(FMath::Sin(.0168f*H))*(.55f+.42f*FMath::Sin(5.2f*T+I));
                Light(Mote,8,8,bUntouched&&I%3?Gold:Cold,Spark);
                if(bUntouched&&I%7==0)Light(Mote,19,1.8,White,Spark);
            }
        }
        float U=Fight.you.act==Oboro::Art?Fight.you.progress():0;
        float Alpha=Ramp(U,.251f,.454f)*(1-Ramp(U,.53f,.887f));
        if(Alpha>.001f)
        {
            const double Radius=23+461*Ramp(U,.286f,.799f);
            const FVector Source(Hero.X,Hero.Y,3.5);
            Ring(Source,Radius,T*.13,2*UE_PI,FMath::Min(43.,Radius*.24),Cold,.298f*Alpha);
            Ring(Source,Radius*.738,-T*.12,2*UE_PI,8,Cold,.158f*Alpha);
            for(int32 I=0;I<35;++I)
            {
                const double V=FMath::Square(FMath::Sin(I*3.878));
                const double A=I*2.399+U*.27;
                const FVector D(FMath::Cos(A),FMath::Sin(A),0);
                const FVector P=Source+D*Radius*(.74+V*.36)+FVector(0,0,V*19.*Alpha);
                const FVector Tail=P-D*(6.+V*24.)-FVector(0,0,V*4.);
                const FVector Side(-D.Y*.73,D.X*.73,0);
                Energy.Quad(P-Side,P+Side,Tail+Side*.24,Tail-Side*.24,Tint(White,Alpha*.71f),Tint(Cold,0));
            }
        }
    }
    // Ballistic droplets use the same timestamps as the disturbance in the mirror.
    for(int32 K=0;K<5;++K)
    {
        const auto& V=Rain.rings[K];
        const float Age=V.age;
        if(Age>.585f)continue;
        const float Power=K==4?1.66f:1.f;
        for(int32 N=0;N<(K==4?47:14);++N)
        {
            const int32 J=N+K*47;
            const float Angle=J*2.399f;
            const float Speed=(.45f+.58f*FMath::Square(FMath::Cos(J*5.18f)))*Power;
            const float Impulse=(.646f+.856f*FMath::Square(FMath::Sin(J*29.3f)))*Power;
            const float H=.014f+Age*(Impulse-4.905f*Age);
            if(H<.004f)continue;
            const float Span=(.087f+Age*Speed)*Power;
            const float A=FMath::Cos(Angle),B=FMath::Sin(Angle);
            const FVector Center=World(V.x+Span*A,H,V.z+Span*B);
            const FVector Velocity=World(A*Speed*Power,Impulse-9.81f*Age,B*Speed*Power);
            const float Size=(.42f+.36f*FMath::Square(FMath::Cos(float(J))))*FMath::Min(1.f,H*39.f);
            const FVector Side=FVector::CrossProduct(Velocity,Normal).GetSafeNormal()*Size;
            const FVector Drop=Velocity*.006+Velocity.GetSafeNormal()*Size;
            Energy.Quad(Center-Drop,Center+Side,Center+Drop,Center-Side,Tint(FColor(137,208,244),.39f),Tint(White,.263f));
        }
    }
    const FVector Contact=World(S[Stat::ContactX],S[Stat::ContactY],S[Stat::ContactZ]);
    if(Flags&(Oboro::Hit|Oboro::Hurt|Oboro::Block|Oboro::Parry))
    {
        Flash=1;
        Burst(Contact,(Flags&Oboro::Parry)?116:47,(Flags&Oboro::Parry)?Cold:(Flags&Oboro::Hurt)?Hot:Gold);
    }
    if(Flags&Oboro::Dodge)Burst({Hero.X,Hero.Y,19},17,Cold);
    if(Flags&Oboro::Cast)Burst(Hero,74,Cold);
    const FColor ChangeTint=Fight.mirror||bWinter?Cold:bStorm?FColor(66,255,197):Hot;
    if(Flags&Oboro::Enrage)Burst(Boss,118,ChangeTint);
    if(Flags&Oboro::Finish)Burst(Contact,97,Gold);
    if(Flags&Oboro::Judgement)
    {
        Burst(Contact,142,White);
        Flash=1.35f;
    }
    if(Flags&Oboro::Sheathe)Burst(Swordsman->Point(Oboro::Ward::Edge_L),14,Cold);
    if(S[Stat::Ash]>.11f&&S[Stat::Ash]<.97f&&Dt>0)
    {
        for(int32 I=0;I<3;++I)
        {
            FVector Point(Boss.X+Random.FRandRange(-37,37),Boss.Y+Random.FRandRange(-37,37),286.4-S[Stat::Ash]*320.4);
            Burst(Point,1,I%2?Hot:Gold);
        }
    }
    if(Fight.change>0)
    {
        float Wave=Ramp(Fight.change,.46f,1.73f);
        FVector P(Boss.X,Boss.Y,3);
        Ring(P,91+Wave*993,0,2*UE_PI,88,ChangeTint,.423f*(1-Wave));
        Light(Boss,429,352,ChangeTint,.49f*FMath::Sin(Fight.change*UE_PI/Fight.transformation()));
        if(Dt>0&&Fight.change<1.787f)Burst(P+Random.VRand()*120.f,3,Gold);
    }
    Flash=FMath::Max(0.f,Flash-Dt*4.693f);
    Light(Contact,194,193,Fight.parryFX>0?Cold:Gold,Flash);
    Light(Contact,321,7,White,Flash*Flash);
    for(int32 I=Embers.Num()-1;I>=0;--I)
    {
        FOboroSpark& Spark=Embers[I];
        Spark.Age+=Dt*(.19f+.681f*Fight.slow);
        const float U=Spark.Age;
        if(U>Spark.Life){Embers.RemoveAtSwap(I,1,EAllowShrinking::No);continue;}
        float Size=1-U/Spark.Life;
        FVector Tip=Spark.Start+Spark.Velocity*U-FVector(0,0,659*U*U);
        if(Tip.Z<0)continue;
        FVector Tail=Tip-(Spark.Velocity-FVector(0,0,1318*U)).GetSafeNormal()*Spark.Length*Size;
        FVector Side=FVector::CrossProduct(Tip-Tail,Normal).GetSafeNormal()*(1.45*Size+.044);
        Energy.Quad(Tip-Side,Tip+Side,Tail+Side*.1,Tail-Side*.1,Tint(Spark.Color,Size),Tint(Spark.Color,.04f));
        if(I%2==0)Light(Tip,21,21,Spark.Color,.423f*Size);
    }
    static const FVector2D Leaf[]={{-.04,0},{-.53,-.05},{-.36,.16},{-.813,.49},{-.337,.473},{-.141,.374},
        {0,1.04},{.143,.377},{.348,.466},{.78,.481},{.34,.186},{.542,-.07},{.041,.012}};
    constexpr int32 Points=UE_ARRAY_COUNT(Leaf);
    const bool bBuildFan=Foliage.Capacity==0;
    const bool bMoveLeaves=bBuildFan||Dt>0;
    if(bMoveLeaves)Foliage.P.Reset(Fall.Num()*(Points+1));
    if(bBuildFan)
    {
        Foliage.C.Reserve(Fall.Num()*(Points+1));
        Foliage.UV.Reserve(Fall.Num()*(Points+1));
        Foliage.Faces.Reserve(Fall.Num()*Points*3);
    }
    // Dashes and heavy cuts push the falling maples out of their lane.
    FVector Gust(0,0,0);
    if(Fight.you.act==Oboro::Dash)
        Gust=World(Fight.you.momentum.x,0,Fight.you.momentum.z).GetSafeNormal()*54.f;
    else if(Fight.you.act==Oboro::Art)
    {
        const Oboro::V D=Oboro::dir(Fight.you.facing);
        Gust=World(D.x,0,D.z).GetSafeNormal()*32.f;
    }
    if(Fight.oni.act==Oboro::Cleave)
    {
        const Oboro::V D=Oboro::dir(Fight.oni.facing);
        Gust+=World(D.x,0,D.z).GetSafeNormal()*40.f;
    }
    for(int32 I=0;I<Fall.Num();++I)
    {
        const auto& Item=Fall[I];
        const float Rate=Item.Speed;
        const double Z=FMath::Fmod(Item.Origin.Z+900.-FMath::Fmod(T*Rate*57.,900.),900.);
        const double Y=FMath::Fmod(Item.Origin.Y+T*Rate*100.,2200.)-1100.;
        FVector Base(Item.Origin.X+FMath::Sin(T*Rate*.68f+I)*95.,Y,Z);
        if(Fight.rage)Base.Y+=164*FMath::Sin(T*2.+I*.69);
        if(!Gust.IsNearlyZero())Base+=Gust*(.45f+.35f*FMath::Sin(T*6.5f+I*.71f));
        if(I%2==0)Light(Base+FVector(105,147,44),8,8,I%4?Cold:Gold,.557f);
        if(!bMoveLeaves)continue;
        const FRotationMatrix Rotation(FRotator(I*27+T*152*Rate,I*11+T*126.,I*197+T*101*Rate));
        const FVector XAxis=Rotation.GetUnitAxis(EAxis::X)*Item.Scale,YAxis=Rotation.GetUnitAxis(EAxis::Y)*Item.Scale;
        const int32 N=Foliage.P.Add(Base+YAxis*.24+FVector(0,0,1.07));
        for(auto Pt:Leaf)Foliage.P.Add(Base+XAxis*Pt.X+YAxis*Pt.Y);
        if(bBuildFan)
        {
            Foliage.C.Add(Item.Color);
            Foliage.UV.Emplace(0,0);
            for(int32 J=0;J<Points;++J)
            {
                Foliage.C.Add(Item.Color);
                Foliage.UV.Add(Leaf[J]);
                Foliage.Faces.Append({N,N+J+1,N+(J+1)%Points+1});
            }
        }
    }
    // Yuki's breath condenses around the mask while she is still standing.
    if(bWinter&&S[Stat::Ash]<.97f)
    {
        const float Power=S[Stat::BossAction]==Oboro::Windup?S[Stat::BossProgress]:0.f;
        for(int32 I=0;I<8;++I)
        {
            const float U=FMath::Fmod(T*.44f+I*.167f,1.f);
            const float Drift=(.15f+.18f*I)*U;
            const FVector P=Boss+FVector(FMath::Sin(I*2.1f)*19.f+FMath::Cos(I*3.1f)*Drift*100.f,
                FMath::Cos(I*2.3f)*19.f+FMath::Sin(I*3.7f)*Drift*100.f,
                134.f+24.f*FMath::Sin(I*1.3f)+32.f*U);
            const float Size=42.f+115.f*U;
            Light(P,Size,Size*.82f,FColor(184,236,255),
                (.045f+.13f*Power+.05f*(1-Power))*FMath::Sin(U*UE_PI)*(1-S[Stat::Ash]*.7f));
        }
    }
    for(int32 I=0;I<12;++I)
    {
        FVector Mist(FMath::Cos(I*2.4)*893,FMath::Sin(I*2.4)*862+FMath::Sin(T*.18+I)*198,51+FMath::Sin(I+T*.24)*37);
        const FColor FogTint=Fight.mirror?FColor(78,203,204):bWinter?FColor(121,206,249):
            bStorm?FColor(55,180,165):FColor(236,75,28);
        Light(Mist,653,116,Fight.rage?FogTint:FColor(66,142,208),.113f);
    }
    Casting.build(Fight);
    auto Vertex=[](const Oboro::P& P){return OboroSpace::World(P.x,P.y,P.z);};
    for(int32 K=0;K<Casting.count;++K)
    {
        const auto& Mark=Casting.items[K];
        const auto* V=Mark.corners;
        const FColor Dye(uint8(Mark.rgb>>16),uint8(Mark.rgb>>8),uint8(Mark.rgb));
        Energy.Quad(Vertex(V[0]),Vertex(V[1]),Vertex(V[2]),Vertex(V[3]),Tint(Dye,Mark.head),Tint(Dye,Mark.tail));
    }
    if(Fight.casting())
    {
        const FColor Hue=bRaven?FColor(255,98,24):Fight.trial.boss==Oboro::Yuki?Cold:FColor(45,255,189);
        const FVector Origin=World(Fight.centreMark.x,.18,Fight.centreMark.z);
        const float Pulse=1.f-Oboro::ease(Fight.burstAge/.32f);
        const float Power=FMath::Max(.1f,Fight.warning());
        Light(Origin,249,81,Hue,Power*.331f+.529f*Pulse);
        Light(Boss+Up*67,211,193,Hue,Power*.28f);
        if(Flags&Oboro::Slash)Burst(Origin,72,Hue);
    }
    Refraction(Dt);
    Energy.ApplyQuads(Sparks);
    Glow.ApplyQuads(Blur);
    if(bMoveLeaves)Foliage.Upload(Leaves);
}
