#pragma once
#include "CoreMinimal.h"

class UProceduralMeshComponent;

// One reusable CPU buffer per effect. Indices and UVs only change when the
// section grows. Leaves use their own fixed fan topology.
struct FOboroBatch
{
    TArray<FVector> P;
    TArray<FColor> C;
    TArray<FVector2D> UV;
    TArray<int32> Faces;
    int32 Capacity=0;
    bool bVisible=false;
#if !UE_BUILD_SHIPPING
    int32 Creates=0,Updates=0;
#endif
    void Reset(int32 Reserve)
    {
        P.Reset(FMath::Max(Reserve,Capacity));
        C.Reset(FMath::Max(Reserve,Capacity));
    }
    void Quad(FVector A,FVector B,FVector D,FVector E,FColor Near,FColor Far)
    {
        P.Append({A,B,D,E});
        C.Append({Near,Near,Far,Far});
    }
    void Card(FVector Point,FVector Right,FVector Up,FColor Color)
    {
        Quad(Point-Right-Up,Point+Right-Up,Point+Right+Up,Point-Right+Up,Color,Color);
    }
    void ApplyQuads(UProceduralMeshComponent* Mesh);
    void Upload(UProceduralMeshComponent* Mesh);
};
