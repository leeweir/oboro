#pragma once
#include "CoreMinimal.h"

struct FOboroLayout
{
    float W,H,Scale,Inset;
    bool bTall,bTouch;
    explicit FOboroLayout(float X,float Y,bool bUseTouch=false):W(X),H(Y),bTouch(bUseTouch)
    {
        bTall=X<Y;
        Scale=FMath::Clamp(FMath::Min(W/(bTall?628.f:1370.f),H/(bTall?908.f:790.f)),.54f,2.7f);
        Inset=FMath::Max(13.f,35.f*Scale);
    }
    FVector2D Skill(int32 Index) const
    {
        if(bTouch)
        {
            // Continuous attack sits under the thumb with parry and dodge
            // on its inside edge. Reserve the top corner for the special.
            if(bTall&&Index==4)return FVector2D(W-Inset-144*Scale,H-Inset-343*Scale);
            constexpr float OffX[]={92,190,228,63,319},OffY[]={98,211,69,238,193};
            return FVector2D(W-Inset-OffX[Index]*Scale,H-Inset-OffY[Index]*Scale);
        }
        if(bTall)
        {
            if(Index==4)return FVector2D(W-Inset-102*Scale,H-Inset-287*Scale);
            const float X=(Index==0||Index==3)?51:149;
            const float Y=Index<2?68:184;
            return FVector2D(W-Inset-X*Scale,H-Inset-Y*Scale);
        }
        constexpr int32 Slot[]={4,3,2,0,1};
        return FVector2D(W-Inset-(53+Slot[Index]*103)*Scale,H-Inset-(Index==3?85:76)*Scale);
    }
    float SkillRadius(int32 Index) const
    {return bTouch?(Index==0?76.f:64.f):(Index==3?57.f:49.f);}
    FVector2D Option(int32 Index) const
    {
        if(bTouch)return FVector2D(W-Inset-(32+Index*74)*Scale,Inset+32*Scale);
        return FVector2D(W-Inset-(22+Index*54)*Scale,Inset+22*Scale);
    }
    FVector2D Stick() const{return FVector2D(Inset+113*Scale,H-Inset-127*Scale);}
    bool On(FVector2D P,FVector2D Center,float Radius) const
    {return (P-Center).Size()<=Radius*Scale;}
};
