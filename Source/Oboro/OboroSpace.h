#pragma once
#include "CoreMinimal.h"
#include "Pose.h"

namespace OboroSpace
{
inline FVector World(double X,double Y,double Z){return FVector(-Z*100.,X*100.,Y*100.);}
inline FVector World(const Oboro::Joint& Joint){return World(Joint.x,Joint.y,Joint.z);}
inline FRotator Turn(double X,double Y,double Z)
{
    constexpr double Degrees=180./3.141592653589793;
    return FRotator(X*Degrees,-Y*Degrees,-Z*Degrees);
}
inline FLinearColor Vec(const FVector& Direction,double Coefficient=1.)
{
    return FLinearColor(float(Direction.X*Coefficient),float(Direction.Y*Coefficient),float(Direction.Z*Coefficient),1.f);
}
inline FLinearColor Hex(uint32 RGB)
{
    return FLinearColor::FromSRGBColor(FColor(uint8(RGB>>16),uint8(RGB>>8),uint8(RGB)));
}
inline float Ramp(float X,float A,float B){return Oboro::ease((X-A)/(B-A));}
}
