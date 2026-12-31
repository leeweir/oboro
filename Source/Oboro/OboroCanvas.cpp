#include "OboroMode.h"
#include "OboroLayout.h"
#include "OboroGlyphs.h"
#include "OboroSpace.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

using Oboro::Stat;

void AOboroCanvas::BeginPlay()
{
    Super::BeginPlay();
    Atlas=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Oboro/Textures/T_Hud.T_Hud"));
}
void AOboroCanvas::DrawHUD()
{
    Super::DrawHUD();
    AOboroDuel* Duel=Cast<AOboroDuel>(GetOwningPawn());
    if(Duel)Duel->bToolbarVisible=false;
    if(!Canvas||!Duel||!Atlas)return;
#if WITH_EDITOR
    if(Duel->FrostLens>0)return;
#endif
    namespace UI=OboroUI;
    using OboroSpace::Ramp;
    const float* S=Duel->Sample.stats;
    FOboroLayout L(float(Canvas->SizeX),float(Canvas->SizeY),Duel->bControlsOnScreen);
    const float W=L.W,H=L.H,Q=L.Scale,Edge=L.Inset;
    const float Dt=FMath::Min(GetWorld()->GetDeltaSeconds(),.1f);
    // The simulation stops on the result screen. Run the ink reveal on
    // the HUD clock so the seal still lands after the last combat tick.
    SettlementAge=Duel->bFinishWindow()?FMath::Min(1.f,SettlementAge+Dt):0.f;
    const auto Paper=FLinearColor::White,Gold=OboroSpace::Hex(0xf1c282);
    auto Paint=[&](const FOboroGlyph& G,FVector2D P,float Scale,float Opacity=1.f,FLinearColor Color=FLinearColor::White)
    {
        if(Opacity<=.001f)return;
        const float Size=Scale*Q;
        Color.A*=FMath::Clamp(Opacity,0.f,1.f);
        DrawTexture(Atlas,float(P.X)-G.W*Size*.5f,float(P.Y)-G.H*Size*.5f,G.W*Size,G.H*Size,
                    G.X/2048.f,G.Y/2048.f,G.W/2048.f,G.H/2048.f,Color,BLEND_Translucent);
    };
    auto Number=[&](FString Value,float X,float Y,float Size,float Opacity=1.f)
    {
        constexpr FOboroGlyph Digits[]={UI::Digit0,UI::Digit1,UI::Digit2,UI::Digit3,UI::Digit4,
            UI::Digit5,UI::Digit6,UI::Digit7,UI::Digit8,UI::Digit9,UI::Digit10,UI::Digit11,UI::Digit12};
        float Step=37*Size*Q;
        X-=Step*(Value.Len()-1)*.5f;
        for(TCHAR C:Value)
        {
            int32 Digit=C=='.'?10:C=='/'?11:C=='-'?12:int32(C-'0');
            if(Digit>=0&&Digit<13)Paint(Digits[Digit],{X,Y},Size,Opacity);
            X+=Step;
        }
    };
    auto Panel=[&](float X,float Y,float Length,float Depth,FLinearColor Color)
    {DrawRect(Color,X-Length*.5f,Y-Depth*.5f,Length,Depth);};
    auto Meter=[&](float X,float Y,float Length,float Depth,float F,FLinearColor A,FLinearColor B)
    {
        Length*=Q;Depth*=Q;
        DrawRect(FLinearColor(.016f,.011f,.016f,.88f),X-2*Q,Y-2*Q,Length+4*Q,Depth+4*Q);
        DrawRect(Gold.CopyWithNewOpacity(.91f),X-Q,Y-Q,Length+2*Q,Depth+2*Q);
        DrawRect(FLinearColor(.026f,.013f,.016f),X,Y,Length,Depth);
        DrawRect(A,X,Y,Length*F,Depth);
        DrawRect(B,X,Y,Length*F,Depth*.34f);
    };
    constexpr FOboroGlyph Names[]={UI::Boss,UI::Tengu,UI::Yuki,UI::Raijin};
    constexpr FOboroGlyph Ranks[]={UI::Pilgrim,UI::Asura,UI::Abyss};
    constexpr FOboroGlyph Arts[]={UI::Phase,UI::GaleName,UI::IceName,UI::StormName};
    constexpr FOboroGlyph Hints[]={UI::TryEcho,UI::GaleTip,UI::IceTip,UI::StormTip};
    const int32 Lord=Duel->Fight.trial.boss;
    const auto& Rank=Duel->Fight.trial.day?UI::Daily:Ranks[Duel->Fight.trial.level];
    const bool bMask=Lord!=Oboro::Akaki;
    const bool bWatching=Duel->bPlayback;
    if(Duel->bPhoto)
    {
        if(Duel->HidePhotoHUD())return;
        if(!L.bTall&&!Duel->bControlsOnScreen)
        {
            Panel(W*.5f,H-Edge-27*Q,676*Q,51*Q,FLinearColor(.012f,.017f,.024f,.81f));
            Paint(UI::PhotoHelp,{W*.5f,H-Edge-27*Q},.51f);
        }
        constexpr FOboroGlyph PhotoLabels[]={UI::PhotoBack,UI::PhotoFocus,UI::PhotoSave,UI::PhotoHide};
        int32 PhotoButtons=2;
#if defined(PLATFORM_WASM) && PLATFORM_WASM
        if(L.bTouch)PhotoButtons=4;
#endif
        for(int32 I=0;I<PhotoButtons;++I)
        {
            const float X=W-Edge-(62+(L.bTall?I%2:I)*145)*Q,Y=Edge+(25+(L.bTall?I/2:0)*67)*Q;
            Panel(X,Y,129*Q,49*Q,FLinearColor(.012f,.017f,.024f,.87f));
            Paint(PhotoLabels[I],{X,Y},.572f);
        }
        return;
    }
    const float Bars=S[Stat::Bars]*FMath::Min(H*.099f,W*.073f);
    if(Bars>.5f)
    {
        DrawRect(FLinearColor(.001f,.002f,.006f),0,0,W,Bars);
        DrawRect(FLinearColor(.001f,.002f,.006f),0,H-Bars,W,Bars);
    }
    if(Duel->bMenu||Duel->bFinishWindow())
    {
        bool bPause=Duel->bMenu;
        DrawRect(FLinearColor(.004f,.013f,.028f,.823f),0,0,W,H);
        const float X=W*.5f,Y=H*.5f;
        auto Button=[&](float Offset,const FOboroGlyph& Label,bool bPrimary)
        {
            if(bPrimary)
            {
                Panel(X,Y+Offset*Q,298*Q,52*Q,FLinearColor(.127f,.073f,.032f,.88f));
                for(int32 C:{-1,1})Panel(X,Y+(Offset+26*C)*Q,298*Q,Q,Gold);
            }
            Paint(Label,{X,Y+Offset*Q},bPrimary?.637f:.511f);
        };
        const float LineY=Y-(bPause?239:196)*Q;
        Paint(Names[Lord],{X-36*Q,LineY},.487f,.94f,Gold);
        Paint(Rank,{X+56*Q,LineY},.463f,.94f,Gold);
        Paint(bPause?UI::Game:S[Stat::Result]>0?UI::Win:UI::Lose,{X,Y-(bPause?171:123)*Q},.839f);
        if(bPause)
        {
            Paint(UI::Paused,{X,Y-105*Q},.536f);
            if(L.bTouch||Duel->bPad)Paint(Duel->bPad?UI::PadHelp:UI::Touch_help,{X,Y-12*Q},.667f);
            else
            {
                Paint(UI::Help,{X,Y-19*Q},.494f);
                Paint(UI::Advice,{X,Y+65*Q},.543f);
            }
            Button(122,UI::Continue,true);
            Button(186,UI::Retry,false);
            Button(250,Duel->bPractice?UI::PracticeOn:UI::PracticeOff,false);
            if(Duel->bPractice)
            {
                constexpr FOboroGlyph Drills[]={UI::DrillFree,UI::DrillPassive,UI::DrillSlow,UI::DrillParry};
                Button(314,Drills[FMath::Clamp(Duel->PracticeDrill,0,3)],false);
            }
        }
        else
        {
            Paint(UI::Time,{X-109*Q,Y-29*Q},.562f);
            Number(FString::Printf(TEXT("%.1f"),S[Stat::Elapsed]),X-43*Q,Y-29*Q,.346f);
            Paint(UI::Seconds,{X+4*Q,Y-29*Q},.562f);
            Paint(UI::Record,{X+79*Q,Y-29*Q},.562f);
            Number(FString::FromInt(int32(S[Stat::BestCombo])),X+147*Q,Y-29*Q,.346f);
            auto Tally=[&](const FOboroGlyph& Label,float Offset,float Value)
            {
                Paint(Label,{X+(Offset-17)*Q,Y+16*Q},.517f);
                Number(FString::FromInt(int32(Value)),X+(Offset+24)*Q,Y+16*Q,.311f);
            };
            Tally(UI::Parries,-108,S[Stat::Parries]);
            Tally(UI::Evades,0,S[Stat::Evades]);
            Tally(UI::HitsTaken,108,S[Stat::HitsTaken]);
            if(S[Stat::Result]>0&&S[Stat::PlayerHP]>=99.99f)
            {
                const float Seal=Ramp(SettlementAge,.091f,.363f);
                Paint(UI::Unscathed,{X+126*Q,Y-129*Q},.397f+.097f*(1-Seal),Seal);
            }
            if(S[Stat::Result]<0)
                Paint(bMask&&S[Stat::BurstAge]<.6f?Hints[Lord]:S[Stat::Mirror]?UI::TryEcho:int32(S[Stat::BossAttack])==Oboro::BloodMoon?UI::TryEvade:UI::TryParry,{X,Y+54*Q},.54f,.9f);
            if(!bWatching)Button(109,UI::Retry,true);
#if !defined(PLATFORM_WASM) || !PLATFORM_WASM
            Paint(UI::NightSelect,{X,Y+177*Q},.486f,.87f,Gold);
#endif
        }
        return;
    }
    if(Duel->bPractice&&!bWatching&&!Duel->bFinishWindow())
    {
        const float Pilot=Edge+24*Q;
        Panel(W*.5f,Pilot,286*Q,38*Q,FLinearColor(.006f,.025f,.04f,.72f));
        constexpr FOboroGlyph Badges[]={UI::PracticeBadge,UI::PracticePassive,UI::PracticeSlow,UI::PracticeParry};
        Paint(Badges[FMath::Clamp(Duel->PracticeDrill,0,3)],{W*.5f,Pilot},.54f,.94f,OboroSpace::Hex(0x9ee9ff));
    }
    if(S[Stat::LastStand]&&S[Stat::Monochrome]>.001f)
    {
        // Pigmented maple leaves cross the near plane after the monochrome
        // grade. At the cut, a single vermilion stroke follows the blade.
        const auto& Leaf=UI::Maple;
        const float At=S[Stat::FinalTime]-S[Stat::FinalImpact];
        const float Release=Ramp(At,-.034f,.89f);
        const float Fade=S[Stat::Monochrome]*(1-.86f*Release);
        for(int32 I=0;I<29;++I)
        {
            const float Seed=FMath::Frac(.618034f*I+.319f),Bias=FMath::Frac(.3813f+I*.41421f);
            const float U=Seed+(Seed-.5f)*Release*.92f;
            const float V=.117f+.71f*Bias+.027f*FMath::Sin(I*13.84f+S[Stat::JudgementAge]*.66f)+Release*(Bias-.5f);
            if(U>.297f&&U<.677f&&V>.21f&&V<.77f)continue;
            const float D=Q*(12+48*FMath::Square(FMath::Frac(I*.3831f)))*(1+Release*.92f);
            const float R=I*137.5f+S[Stat::JudgementAge]*7.21f+Release*I*9.24f;
            DrawTexture(Atlas,U*W-D*.5f,V*H-D*.5f,D,D,Leaf.X/2048.f,Leaf.Y/2048.f,
                Leaf.W/2048.f,Leaf.H/2048.f,Paper.CopyWithNewOpacity(Fade),BLEND_Translucent,1,false,R,FVector2D(.5,.5));
        }
        const FVector Body=Duel->LabelPosition()-FVector(0,0,152);
        FVector2D Strike;
        const bool bProjected=GetOwningPlayerController()->ProjectWorldLocationToScreen(Body,Strike,true);
        if(bProjected&&At>-.051f&&At<.586f)
        {
            const float Intensity=Ramp(At,-.051f,.009f)*(1-Ramp(At,.074f,.586f));
            const float End=Ramp(At,-.051f,.046f);
            const float Width=(12-9*End)*Q;
            const float StartY=float(Strike.Y+Strike.X*211./1488.);
            const float EndY=StartY-W*End*211.f/1488.f;
            DrawLine(0,StartY,W*End,EndY,OboroSpace::Hex(0xe32d14).CopyWithNewOpacity(Intensity),Width);
            DrawLine(0,StartY+Q,W*End,EndY+Q,Paper.CopyWithNewOpacity(Intensity),.752f*Q);
        }
        if(bProjected&&At>-.02f&&At<.7f)
        {
            const float Cross=Ramp(At,-.02f,.085f)*(1-Ramp(At,.19f,.7f));
            const float End=Ramp(At,-.02f,.07f);
            const float Y0=float(Strike.Y-Strike.X*.09);
            DrawLine(W,Y0+W*.09,W*(1-End),Y0-W*(1-End)*.07,
                Paper.CopyWithNewOpacity(Cross*.62f),(.9f+2.2f*End)*Q);
            // Ink flecks thrown off the cut, held in the monochrome grade.
            for(int32 I=0;I<18;++I)
            {
                const float A=I*2.399f+At*1.7f;
                const float R=(26.f+At*210.f)*(.43f+.57f*FMath::Frac(I*.618f));
                const float Size=(2.2f+5.8f*FMath::Frac(I*.371f))*Q*(1-Ramp(At,.18f,.68f));
                const float X=float(Strike.X)+FMath::Cos(A)*R*Q,Y=float(Strike.Y)+FMath::Sin(A)*R*Q*.72f;
                DrawRect(FLinearColor(.06f,.006f,.003f,Cross*.74f),X,Y,Size,Size*1.6f);
            }
        }
    }
    if(S[Stat::LastStand]&&!S[Stat::Result])
    {
        if(!S[Stat::FinalTime])
        {
            const float A=Ramp(S[Stat::JudgementAge],.313f,.547f);
            const float X=W*.5f,Y=H*.731f;
            const float Radius=(126+6*FMath::Sin(S[Stat::JudgementAge]*3.761f))*Q;
            Paint(UI::Sentence,{X,Y-72*Q},.762f,A);
            Panel(X,Y,Radius*2,44*Q,FLinearColor(.377f,.009f,.003f,.83f*A));
            for(int32 Sign:{-1,1})Panel(X,Y+21*Q*Sign,Radius*2,Q,Gold.CopyWithNewOpacity(A));
            Paint(L.bTouch?UI::FinalTouch:Duel->bPad?UI::FinalPad:UI::FinalKey,{X,Y},.58f,A);
        }
        return;
    }
    if(S[Stat::IntroTime]>.0f&&S[Stat::IntroTime]<4.078f)
    {
        const float T=S[Stat::IntroTime];
        const bool bFrost=Lord==Oboro::Yuki;
        const float Mask=bFrost?1-Ramp(T,1.444f,1.638f):1-Ramp(T,3.341f,3.74f);
        Paint(UI::Brand,{W*.174f,H*.432f},.677f,Ramp(T,.728f,1.063f)*Mask);
        if(bFrost&&T>1.65f&&T<2.81f&&W>H)
        {
            const float Alpha=Ramp(T,1.721f,1.975f)*(1-Ramp(T,2.543f,2.79f));
            Paint(Names[Lord],{W*.823f,H*.423f-27*Q},.571f,Alpha,Gold);
            Paint(Arts[Lord],{W*.823f,H*.423f+24*Q},1.19f,Alpha);
        }
        if(S[Stat::IntroTime]<3.88f)Paint(UI::Skip,{W-78*Q,H-28*Q},.585f);
        return;
    }
    if(S[Stat::ChangeTime]>0&&S[Stat::ChangeTime]<(S[Stat::Mirror]?3.04f:2.259f))
    {
        const float Fade=S[Stat::Mirror]?.771f:0;
        if(bMask)
        {
            const float Alpha=Ramp(S[Stat::ChangeTime],.276f,.641f)*(1-Ramp(S[Stat::ChangeTime],1.841f,2.116f));
            Paint(Names[Lord],{W*.192f,H*.447f-43*Q},.657f,Alpha,Gold);
            Paint(Arts[Lord],{W*.192f,H*.447f+8*Q},1.48f,Alpha);
            Paint(Hints[Lord],{W*.192f,H*.447f+63*Q},.531f,Alpha);
        }
        else Paint(S[Stat::Mirror]?UI::MirrorTitle:UI::BloodMoon,{W*.183f,H*.447f},.696f,
              Ramp(S[Stat::ChangeTime],.313f,.781f)*(1-Ramp(S[Stat::ChangeTime],1.896f+Fade,2.193f+Fade)));
        return;
    }
    if(S[Stat::Result])
    {
        if(S[Stat::Result]>0)Paint(UI::FinalBlow,{W*.5f,H*.48f},.812f,Ramp(S[Stat::EndTime],.132f,.331f)*(1-Ramp(S[Stat::EndTime],1.f,1.571f)));
        return;
    }
    if(S[Stat::EchoT]<0&&int32(S[Stat::PlayerAction])==Oboro::Art&&S[Stat::Bars]>.17f&&!(S[Stat::TimeToImpact]>0&&S[Stat::TimeToImpact]<.51f))
    {
        Paint(UI::Art,{W*.813f,H*.277f},.691f);
        return;
    }
    const int32 Flags=int32(S[Stat::Cues]);
    if(!S[Stat::Started]){DamageLife=DamageTaken=LastNotice=0;}
    if(Flags&Oboro::Hurt)DamageTaken=.46f;
    if((Flags&Oboro::Hit)&&S[Stat::LastDamage]>0){DamageLife=.607f;Damage=int32(S[Stat::LastDamage]);}
    if(Flags&(Oboro::Parry|Oboro::Perfect|Oboro::Riposte|Oboro::BreakGuard|Oboro::Cast))
    {
        LastNotice=.867f;
        Notice=(Flags&Oboro::Mikiri)?6:(Flags&Oboro::Sever)?5:
            (Flags&Oboro::EchoStrike)&&S[Stat::EchoMiss]?7:
            (Flags&Oboro::Riposte)&&S[Stat::FlankAge]<.3f?8:(Flags&Oboro::BreakGuard)?3:(Flags&Oboro::Parry)?0:(Flags&Oboro::Perfect)?1:(Flags&Oboro::Riposte)?2:4;
    }
    LastNotice-=Dt;DamageLife-=Dt;DamageTaken-=Dt;
    if(DamageTaken>0)
    {
        for(int32 K=0;K<12;++K)
        {
            auto Rim=FLinearColor(.86f,.025f,.006f,DamageTaken*(.83f-K*.068f));
            float Depth=K*5*Q;
            DrawRect(Rim,0,Depth,W,5*Q);DrawRect(Rim,0,H-Depth-5*Q,W,5*Q);
            DrawRect(Rim,Depth,0,5*Q,H);DrawRect(Rim,W-Depth-5*Q,0,5*Q,H);
        }
    }
    auto Red=OboroSpace::Hex(0xbd2121),Blush=OboroSpace::Hex(0xff5c44);
    float Life=L.bTall&&L.bTouch?158:L.bTall?183:222;
    const float Left=Edge+64*Q;
    Meter(Left,Edge+39*Q,Life,10,S[Stat::PlayerHP]/100,Red,Blush);
    Meter(Left,Edge+56*Q,Life*.82f,5,S[Stat::Energy]/100,OboroSpace::Hex(0x54c5c8),OboroSpace::Hex(0xbbfafd));
    Paint(UI::Mask,{Edge+38*Q,Edge+37*Q},.579f);
    Paint(UI::Hero,{Left+41*Q,Edge+23*Q},.56f);
    Number(FString::Printf(TEXT("%d/100"),int32(S[Stat::PlayerHP])),Left+(Life-37)*Q,Edge+25*Q,.249f);
    const float Icon=L.bTouch?.748f:.501f;
    if(!bWatching)
    {
    Duel->bToolbarVisible=true;
    Paint(UI::Option_pause,L.Option(0),Icon);
    Paint(UI::Option_full,L.Option(1),Icon);
    Paint(Duel->bMuted?UI::Option_off:UI::Option_audio,L.Option(2),Icon);
    Paint(UI::Option_camera,L.Option(3),Icon);
    }
    FVector2D Target;
    APlayerController* PC=GetOwningPlayerController();
    if(PC&&PC->ProjectWorldLocationToScreen(Duel->LabelPosition(),Target)&&Target.Y>46*Q)
    {
        float X=float(Target.X),Y=float(Target.Y);
        Paint(bMask?Names[Lord]:S[Stat::Mirror]?UI::Shadow:S[Stat::Rage]?UI::Phase:UI::Boss,{X,Y-37*Q},.499f,1.f,int32(S[Stat::BossAction])==Oboro::Windup?Gold:Paper);
        Meter(X-65*Q,Y-21*Q,130,5,S[Stat::BossHP]/S[Stat::BossMaxHP],Red,Blush);
        Panel(X,Y-11*Q,129*Q,3*Q,FLinearColor(.009f,.019f,.032f,.814f));
        Panel(X,Y-11*Q,1.29f*Q*S[Stat::Posture],3*Q,Gold);
        if(S[Stat::Rage]&&!bMask)
        {
            const int32 Marks=S[Stat::Mirror]?2:4;
            for(int32 K=0;K<Marks;++K)
            {
                const float PX=X+(K-(Marks-1)*.5f)*14*Q,PY=Y-2*Q;
                const bool bLive=S[Stat::Mirror]?K>=int32(S[Stat::Seals]):(int32(S[Stat::ArmMask])&(1<<K))!=0;
                const float R=(!S[Stat::Mirror]&&int32(S[Stat::ActiveArm])==K?5.24f:3.67f)*Q;
                const auto Color=bLive?OboroSpace::Hex(S[Stat::Mirror]?0x74ffff:0xffac59):FLinearColor(.04f,.041f,.054f,.91f);
                for(int32 Sign:{-1,1})
                {
                    DrawLine(PX-R,PY,PX,PY+R*Sign,Gold,Q);
                    DrawLine(PX,PY+R*Sign,PX+R,PY,Gold,Q);
                }
                Panel(PX,PY,R*1.187f,R*1.187f,Color);
            }
        }
        else Panel(X,Y-4*Q,Q*4,Q*4,Gold);
        if(DamageLife>0)Number(FString::FromInt(Damage),X+51*Q,Y+DamageLife*88*Q,.41f,DamageLife*5.f);
    }
    if(!L.bTall&&!Duel->bControlsOnScreen)
    {
        const auto& Caption=S[Stat::Mirror]?(S[Stat::Seals]>=2?UI::Unsealed:UI::MirrorChapter):
            S[Stat::Rage]?UI::CrimsonChapter:UI::Chapter;
        if(bMask)
        {
            Paint(S[Stat::Rage]?Arts[Lord]:UI::Yokai,{Edge+74*Q,H-Edge-56*Q},.623f,.96f,Gold);
            Paint(Hints[Lord],{Edge+93*Q,H-Edge-26*Q},.521f);
        }
        else Paint(Caption,{Edge+113*Q,H-Edge-44*Q},.587f);
        if(!S[Stat::Started]&&!Duel->bPad)Paint(UI::Hint,{W*.5f,H-Edge-14*Q},.511f);
    }
    if(!L.bTall)
    {
        Paint(Rank,{Edge+102*Q,Edge+79*Q},.446f,.902f,Gold);
#if !defined(PLATFORM_WASM) || !PLATFORM_WASM
        if(!S[Stat::Started])Paint(UI::NightSelect,{Edge+153*Q,Edge+108*Q},.471f);
#endif
    }
    if(bWatching)return;
    if(!L.bTall&&L.bTouch&&!S[Stat::Started])
        Paint(UI::Touch_start,{W*.5f,H-Edge-19*Q},.766f);
    constexpr FOboroGlyph TouchDeck[]={UI::Touch_attack,UI::Touch_guard,UI::Touch_dash,UI::Touch_art,UI::Touch_draw};
    constexpr FOboroGlyph Skills[]={UI::Skill_attack,UI::Skill_guard,UI::Skill_dash,UI::Skill_art,UI::Skill_draw};
    constexpr FOboroGlyph Pads[]={UI::Pad_attack,UI::Pad_guard,UI::Pad_dash,UI::Pad_art,UI::Pad_draw};
    for(int32 K=0;K<5;++K)
    {
        const bool bCharge=K==4&&int32(S[Stat::PlayerAction])==Oboro::Prepare;
        float Filled=bCharge?S[Stat::Charge]:K==4?Oboro::sat(S[Stat::Energy]/18):K==3?S[Stat::Focus]/100:K==2?Oboro::sat(FMath::Min(S[Stat::Energy]/24,1-S[Stat::DashCooldown]/.536f)):K==1?Oboro::sat(1-S[Stat::GuardLock]/.437f):1;
        FVector2D Where=L.Skill(K);
        if(L.bTouch)
        {
            const bool bPress=(Duel->TouchButtons&(1<<K))!=0;
            float Size=(K==0?1.04f:.802f)*(bPress?.91f:1.f);
            Paint(TouchDeck[K],Where+FVector2D(0,16.5*Size*Q),Size,.566f+.434f*Filled,bPress?Gold:Paper);
        }
        else Paint(Duel->bPad?Pads[K]:Skills[K],Where,K==3?.637f:.539f,.534f+.466f*Filled,bCharge?Gold:Paper);
        if(Filled<1)
        {
            const auto Tint=K==3?OboroSpace::Hex(0x97e4ff):Gold;
            if(L.bTouch)
            {
                // Follow the disc instead of drawing through its caption.
                const float R=49.f*Q;
                FVector2D A=Where-FVector2D(0,R);
                for(int32 J=1;J<=36&&J-1<Filled*36;++J)
                {
                    const float Theta=2.f*UE_PI*FMath::Min(float(J)/36,Filled);
                    const FVector2D B=Where+FVector2D(FMath::Sin(Theta)*R,-FMath::Cos(Theta)*R);
                    DrawLine(float(A.X),float(A.Y),float(B.X),float(B.Y),Tint,3.15f*Q);
                    A=B;
                }
            }
            else
            {
                DrawRect(FLinearColor(.017f,.027f,.044f,.953f),float(Where.X)-31*Q,float(Where.Y)+63*Q,62*Q,4*Q);
                DrawRect(Tint,float(Where.X)-31*Q,float(Where.Y)+63*Q,62*Q*Filled,4*Q);
            }
        }
    }
    if(Duel->bControlsOnScreen)
    {
        FVector2D P=L.Stick(),Handle=P+Duel->StickOffset*66.*Q;
        Paint(UI::Touch_ring,P,1.039f,.887f);
        Paint(UI::Touch_grip,Handle,.763f,.9f);
    }
    const bool bPeril=int32(S[Stat::BossAttack])==Oboro::BloodMoon;
    const bool bSpear=int32(S[Stat::BossAttack])==Oboro::Spear;
    const float Window=bPeril?1.25f:.638f;
    const bool bEcho=S[Stat::EchoT]>=0&&S[Stat::EchoT]<1;
    const bool bBroken=S[Stat::Exposed]>0;
    const bool bDrawing=int32(S[Stat::PlayerAction])==Oboro::Prepare;
    const bool bBound=S[Stat::BindAge]<1.34f;
    const float CueY=H-(L.bTall?476:L.bTouch?236:133)*Q;
    if(bMask&&S[Stat::SpellT]>=0)
    {
        const bool bThunder=Lord==Oboro::Raijin;
        const auto Accent=OboroSpace::Hex(bThunder?0x9bffbf:0x53edff);
        const float Remaining=1-S[Stat::SpellT];
        Panel(W*.5f,CueY,262*Q,48*Q,FLinearColor(.005f,.047f,.071f,.912f));
        Paint(Hints[Lord],{W*.5f-16*Q,CueY},.59f,1);
        Number(FString::Printf(TEXT("%d/%d"),1+int32(S[Stat::Pulse]),int32(S[Stat::Pulses])),
               W*.5f+87*Q,CueY,.303f);
        Panel(W*.5f,CueY+21*Q,234*Q*Remaining,3*Q,Accent);
        if(bThunder)
        {
            for(int32 Side:{-1,1})Panel(W*.5f+Side*19*Q,CueY+21*Q,2*Q,9*Q,Gold);
        }
    }
    else if(S[Stat::TimeToImpact]>0&&S[Stat::TimeToImpact]<Window)
    {
        const float Y=CueY;
        Panel(W*.5f,Y,(bSpear?236:174)*Q,44*Q,bPeril?FLinearColor(.42f,.013f,.002f,.75f):FLinearColor(.07f,.045f,.021f,.719f));
        const FOboroGlyph& Label=bSpear?(L.bTouch?UI::TouchThrust:Duel->bPad?UI::PadThrust:UI::StrikeThrust):
            Duel->bPad?(bPeril?UI::PadDodge:UI::PadGuard):
            L.bTouch?(bPeril?UI::Evade:UI::Block):(bPeril?UI::Peril:UI::Guard);
        Paint(Label,{W*.5f,Y},S[Stat::ParryWindow]?(bSpear?.604f:.66f):.57f,1,S[Stat::ParryWindow]?Paper:Gold);
        Panel(W*.5f,Y+20*Q,148*Q*(1-S[Stat::TimeToImpact]/Window),2*Q,Gold);
    }
    else if(bEcho||bBroken||bDrawing||bBound)
    {
        const FOboroGlyph& Label=bEcho?(L.bTouch?UI::TouchEscape:Duel->bPad?UI::PadEscape:UI::Escape):
            bBroken?(L.bTouch?UI::TouchExecute:Duel->bPad?UI::PadExecute:UI::Execute):
            bDrawing?(S[Stat::Charge]>.99f?UI::Release:UI::Hold):UI::Assist;
        const auto Accent=bEcho?OboroSpace::Hex(0x53edff):Gold;
        Panel(W*.5f,CueY,254*Q,48*Q,bEcho?FLinearColor(.009f,.055f,.109f,.88f):FLinearColor(.027f,.018f,.019f,.817f));
        Paint(Label,{W*.5f,CueY},.56f);
        const float Fill=bEcho?1-S[Stat::EchoT]:bBroken?S[Stat::Exposed]/Oboro::BreakLength:
            bDrawing?S[Stat::Charge]:1-S[Stat::BindAge]/1.52f;
        Panel(W*.5f,CueY+21*Q,234*Q*Fill,3*Q,Accent);
        if(bEcho)
        {
            for(int32 Sign:{-1,1})
            {
                const float Offset=Sign*Q*(141+9*FMath::Sin(S[Stat::EchoT]*15.f));
                for(int32 Up:{-1,1})DrawLine(W*.5f+Offset,CueY+Up*8*Q,
                    W*.5f+Offset+Sign*8*Q,CueY,Accent,2.1f*Q);
            }
        }
    }
    if(LastNotice>0&&Notice>=0)
    {
        constexpr FOboroGlyph Texts[]={UI::Parry,UI::Dodge,UI::Counter,UI::Broken,UI::Art,UI::Sever,UI::Step,UI::Fade,UI::Flank};
        Paint(Texts[Notice],{W-159*Q,H*(L.bTall?.191f:.353f)},.62f,LastNotice*4);
    }
    if(S[Stat::Combo]>1)
    {
        Number(FString::FromInt(int32(S[Stat::Combo])),W-171*Q,H*(L.bTall?.257f:.446f),.512f);
        Paint(UI::Combo,{W-109*Q,H*(L.bTall?.257f:.446f)},.622f);
    }
}
