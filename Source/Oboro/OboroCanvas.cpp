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
        Paint(UI::Stage,{X,Y-(bPause?239:196)*Q},.453f);
        Paint(bPause?UI::Game:S[Stat::Result]>0?UI::Win:UI::Lose,{X,Y-(bPause?171:123)*Q},.839f);
        if(bPause)
        {
            Paint(UI::Paused,{X,Y-105*Q},.536f);
            if(L.bTouch)Paint(UI::Touch_help,{X,Y-12*Q},.751f);
            else
            {
                Paint(UI::Help,{X,Y-19*Q},.494f);
                Paint(UI::Advice,{X,Y+65*Q},.543f);
            }
            Button(122,UI::Continue,true);
            Button(186,UI::Retry,false);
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
                Paint(int32(S[Stat::BossAttack])==Oboro::BloodMoon?UI::TryEvade:UI::TryParry,{X,Y+54*Q},.54f,.9f);
            Button(109,UI::Retry,true);
        }
        return;
    }
    if(S[Stat::IntroTime]>.0f&&S[Stat::IntroTime]<4.078f)
    {
        Paint(UI::Brand,{W*.174f,H*.432f},.677f,Ramp(S[Stat::IntroTime],.728f,1.063f)*(1-Ramp(S[Stat::IntroTime],3.341f,3.74f)));
        if(S[Stat::IntroTime]<3.88f)Paint(UI::Skip,{W-78*Q,H-28*Q},.585f);
        return;
    }
    if(S[Stat::ChangeTime]>0&&S[Stat::ChangeTime]<2.259f)
    {
        Paint(UI::BloodMoon,{W*.183f,H*.447f},.696f,Ramp(S[Stat::ChangeTime],.313f,.781f)*(1-Ramp(S[Stat::ChangeTime],1.896f,2.193f)));
        return;
    }
    if(S[Stat::Result])
    {
        if(S[Stat::Result]>0)Paint(UI::FinalBlow,{W*.5f,H*.48f},.812f,Ramp(S[Stat::EndTime],.132f,.331f)*(1-Ramp(S[Stat::EndTime],1.f,1.571f)));
        return;
    }
    if(int32(S[Stat::PlayerAction])==Oboro::Art&&S[Stat::Bars]>.17f&&!(S[Stat::TimeToImpact]>0&&S[Stat::TimeToImpact]<.51f))
    {
        Paint(UI::Art,{W*.813f,H*.277f},.691f);
        return;
    }
    const int32 Flags=int32(S[Stat::Cues]);
    if(!S[Stat::Started]){DamageLife=DamageTaken=LastNotice=0;}
    if(Flags&Oboro::Hurt)DamageTaken=.46f;
    if(Flags&Oboro::Hit){DamageLife=.607f;Damage=int32(S[Stat::LastDamage]);}
    if(Flags&(Oboro::Parry|Oboro::Perfect|Oboro::Riposte|Oboro::BreakGuard|Oboro::Cast))
    {
        LastNotice=.867f;
        Notice=(Flags&Oboro::Parry)?0:(Flags&Oboro::Perfect)?1:(Flags&Oboro::Riposte)?2:(Flags&Oboro::BreakGuard)?3:4;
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
    float Life=L.bTall?183:222;
    const float Left=Edge+64*Q;
    Meter(Left,Edge+39*Q,Life,10,S[Stat::PlayerHP]/100,Red,Blush);
    Meter(Left,Edge+56*Q,Life*.82f,5,S[Stat::Energy]/100,OboroSpace::Hex(0x54c5c8),OboroSpace::Hex(0xbbfafd));
    Paint(UI::Mask,{Edge+38*Q,Edge+37*Q},.579f);
    Paint(UI::Hero,{Left+41*Q,Edge+23*Q},.56f);
    Number(FString::Printf(TEXT("%d/100"),int32(S[Stat::PlayerHP])),Left+(Life-37)*Q,Edge+25*Q,.249f);
    const float Icon=L.bTouch?.748f:.501f;
    Duel->bToolbarVisible=true;
    Paint(UI::Option_pause,L.Option(0),Icon);
    Paint(UI::Option_full,L.Option(1),Icon);
    Paint(Duel->bMuted?UI::Option_off:UI::Option_audio,L.Option(2),Icon);
    Paint(UI::Option_camera,L.Option(3),Icon);
    FVector2D Target;
    APlayerController* PC=GetOwningPlayerController();
    if(PC&&PC->ProjectWorldLocationToScreen(Duel->LabelPosition(),Target)&&Target.Y>46*Q)
    {
        float X=float(Target.X),Y=float(Target.Y);
        Paint(S[Stat::Rage]?UI::Phase:UI::Boss,{X,Y-37*Q},.499f,1.f,int32(S[Stat::BossAction])==Oboro::Windup?Gold:Paper);
        Meter(X-65*Q,Y-21*Q,130,5,S[Stat::BossHP]/S[Stat::BossMaxHP],Red,Blush);
        Panel(X,Y-9*Q,Q*5,Q*5,Gold);
        if(DamageLife>0)Number(FString::FromInt(Damage),X+51*Q,Y+DamageLife*88*Q,.41f,DamageLife*5.f);
    }
    if(!L.bTall&&!Duel->bControlsOnScreen)
    {
        Paint(UI::Chapter,{Edge+113*Q,H-Edge-44*Q},.587f);
        if(!S[Stat::Started])Paint(UI::Hint,{W*.5f,H-Edge-14*Q},.511f);
    }
    if(!L.bTall&&L.bTouch&&!S[Stat::Started])
        Paint(UI::Touch_start,{W*.5f,H-Edge-19*Q},.766f);
    constexpr FOboroGlyph TouchDeck[]={UI::Touch_attack,UI::Touch_guard,UI::Touch_dash,UI::Touch_art};
    constexpr FOboroGlyph Skills[]={UI::Skill_attack,UI::Skill_guard,UI::Skill_dash,UI::Skill_art};
    for(int32 K=0;K<4;++K)
    {
        float Filled=K==3?S[Stat::Focus]/100:K==2?Oboro::sat(FMath::Min(S[Stat::Energy]/24,1-S[Stat::DashCooldown]/.536f)):K==1?Oboro::sat(1-S[Stat::GuardLock]/.437f):1;
        FVector2D Where=L.Skill(K);
        if(L.bTouch)
        {
            const bool bPress=(Duel->TouchButtons&(1<<K))!=0;
            float Size=(K==0?1.04f:.802f)*(bPress?.91f:1.f);
            Paint(TouchDeck[K],Where+FVector2D(0,16.5*Size*Q),Size,.566f+.434f*Filled,bPress?Gold:Paper);
        }
        else Paint(Skills[K],Where,K==3?.637f:.539f,.534f+.466f*Filled);
        if(Filled<1)
        {
            DrawRect(FLinearColor(.017f,.027f,.044f,.953f),float(Where.X)-31*Q,float(Where.Y)+(L.bTouch?(K==0?54:43):33)*Q,62*Q,4*Q);
            DrawRect(K==3?OboroSpace::Hex(0x97e4ff):Gold,float(Where.X)-31*Q,float(Where.Y)+(L.bTouch?(K==0?54:43):33)*Q,62*Q*Filled,4*Q);
        }
    }
    if(Duel->bControlsOnScreen)
    {
        FVector2D P=L.Stick(),Handle=P+Duel->StickOffset*66.*Q;
        Paint(UI::Touch_ring,P,1.039f,.887f);
        Paint(UI::Touch_grip,Handle,.763f,.9f);
    }
    const bool bPeril=int32(S[Stat::BossAttack])==Oboro::BloodMoon;
    const float Window=bPeril?1.25f:.638f;
    if(S[Stat::TimeToImpact]>0&&S[Stat::TimeToImpact]<Window)
    {
        const float Y=H-(L.bTall?283:133)*Q;
        Panel(W*.5f,Y,164*Q,44*Q,bPeril?FLinearColor(.42f,.013f,.002f,.75f):FLinearColor(.07f,.045f,.021f,.719f));
        const FOboroGlyph& Label=Duel->bControlsOnScreen?(bPeril?UI::Evade:UI::Block):(bPeril?UI::Peril:UI::Guard);
        Paint(Label,{W*.5f,Y},S[Stat::ParryWindow]?.698f:.59f,1,S[Stat::ParryWindow]?Paper:Gold);
        Panel(W*.5f,Y+20*Q,148*Q*(1-S[Stat::TimeToImpact]/Window),2*Q,Gold);
    }
    if(LastNotice>0&&Notice>=0)
    {
        constexpr FOboroGlyph Texts[]={UI::Parry,UI::Dodge,UI::Counter,UI::Broken,UI::Art};
        Paint(Texts[Notice],{W-159*Q,H*.353f},.62f,LastNotice*4);
    }
    if(S[Stat::Combo]>1)
    {
        Number(FString::FromInt(int32(S[Stat::Combo])),W-171*Q,H*.446f,.512f);
        Paint(UI::Combo,{W-109*Q,H*.446f},.622f);
    }
}
