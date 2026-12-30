#include "OboroMode.h"
#include "OboroFrostPlayer.h"
#include "OboroSpace.h"
#include "ProceduralMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/Material.h"

namespace
{
FString OboroBaseName(int32 Joint,int32 Mat)
{
    const bool bOni=Joint>=Oboro::BoneCount&&Joint<Oboro::SpiritStart;
    return bOni?FString::Printf(TEXT("M_Asura%02d"),Mat):FString::Printf(TEXT("M_Surface%02d"),Mat);
}
}
UProceduralMeshComponent* AOboroDuel::NewMesh(USceneComponent* Attach,bool bShadow)
{
    UProceduralMeshComponent* Component=NewObject<UProceduralMeshComponent>(this);
    Component->SetMobility(EComponentMobility::Movable);
    Component->SetupAttachment(Attach);
    Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Component->SetGenerateOverlapEvents(false);
    Component->SetCanEverAffectNavigation(false);
    Component->SetCastShadow(bShadow);
    Component->SetReceivesDecals(false);
    Component->RegisterComponent();
    return Component;
}
UMaterialInstanceDynamic* AOboroDuel::Surface(const FString& Name)
{
    FString Path=FString::Printf(TEXT("/Game/Oboro/Materials/%s.%s"),*Name,*Name);
    UMaterialInterface* ParentMaterial=LoadObject<UMaterialInterface>(nullptr,*Path);
    if(!ParentMaterial)
    {
        UE_LOG(LogTemp,Error,TEXT("Oboro missing material %s. Run tools/unreal/import.sh"),*Name);
        ParentMaterial=UMaterial::GetDefaultMaterial(MD_Surface);
    }
    return UMaterialInstanceDynamic::Create(ParentMaterial,this);
}

UMaterialInstanceDynamic* AOboroDuel::Pigment(int32 Joint,int32 Mat)
{
    const int32 ActorIndex=Joint<0?0:Joint>=Oboro::SpiritStart?3:1+Joint/Oboro::BoneCount;
    const int32 PaletteKey=ActorIndex*20+Mat;
    if(!Surfaces[PaletteKey])
    {
        Surfaces[PaletteKey]=Surface(OboroBaseName(Joint,Mat));
        Surfaces[PaletteKey]->SetScalarParameterValue(TEXT("Actor"),float(ActorIndex));
    }
    return Surfaces[PaletteKey];
}

bool AOboroDuel::EquipLord(int32 LordID)
{
    if(Dressed==LordID)return true;
    static const TCHAR* Names[]={TEXT("Warriors"),TEXT("Tengu"),TEXT("Yuki"),TEXT("Raijin")};
    if(LordID<0||LordID>=4)return false;
    if(LordID==Oboro::Yuki&&!Frost)
    {
        auto* Rig=NewObject<UOboroFrostPlayer>(this);
        if(Rig->AttachToDuel(GetRootComponent()))Frost=Rig;
        else Rig->DestroyComponent();
    }
    const bool bFrost=LordID==Oboro::Yuki&&Frost;
    if(!bFrost&&Costumes[LordID].IsEmpty()&&!LoadSculpt(Names[LordID]))return false;
    if(Frost)
    {
        Frost->SetHiddenInGame(!bFrost);
        Frost->ResetPose();
    }
    // Ancestor visibility changes with ash and limb animation. Keep costumes
    // on a separate flag so reviving a bone cannot reveal the previous lord.
    for(int32 K=0;K<4;++K)
        for(auto& Piece:Costumes[K])
            if(Piece.IsValid())Piece->SetHiddenInGame(bFrost||K!=LordID);
    Dressed=LordID;
    return true;
}

bool AOboroDuel::LoadSculpt(const FString& File)
{
    const FString Path=FString::Printf(TEXT("/Game/Oboro/Sculpts/DA_%s.DA_%s"),*File,*File);
    const UOboroAssembly* Set=LoadObject<UOboroAssembly>(nullptr,*Path);
    if(!Set||Set->Pieces.IsEmpty())return false;
    const bool bRelic=File==TEXT("Ruins");
    const int32 LordID=File==TEXT("Tengu")?1:File==TEXT("Yuki")?2:File==TEXT("Raijin")?3:0;
    auto& Parents=bRelic?Relics:Joints;
    for(const FOboroPiece& Piece:Set->Pieces)
    {
        const int32 Joint=Piece.Joint;
        if(!Piece.Mesh||(Joint!=-1&&!Parents.IsValidIndex(Joint)))return false;
        UStaticMeshComponent* Mesh=NewObject<UStaticMeshComponent>(this);
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetupAttachment(Joint<0?GetRootComponent():Parents[Joint].Get());
        Mesh->SetStaticMesh(Piece.Mesh);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetCastShadow(Piece.bShadow);
        Mesh->SetReceivesDecals(false);
        for(int32 Slot=0;Slot<Piece.Paint.Num();++Slot)
        {
            if(Piece.Paint[Slot]<0||Piece.Paint[Slot]>=20)return false;
            Mesh->SetMaterial(Slot,Pigment(bRelic?-1:Joint,Piece.Paint[Slot]));
        }
        Mesh->RegisterComponent();
        // Linked sculpt data. The echo owns only transforms and a single
        // optical material, so it doesn't duplicate vertex buffers or lights.
        const int32 Bone=Joint-Oboro::BoneCount;
        if(!bRelic&&Bone>=0&&Bone<Oboro::BoneCount)Costumes[LordID].Add(Mesh);
        if(!bRelic&&File==TEXT("Warriors")&&Ghost.IsValidIndex(Bone))
        {
            UStaticMeshComponent* Shade=NewObject<UStaticMeshComponent>(this);
            Shade->SetMobility(EComponentMobility::Movable);
            Shade->SetupAttachment(Ghost[Bone].Get());
            Shade->SetStaticMesh(Piece.Mesh);
            Shade->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Shade->SetGenerateOverlapEvents(false);
            Shade->SetCanEverAffectNavigation(false);
            Shade->SetCastShadow(false);Shade->SetReceivesDecals(false);
            for(int32 Slot=0;Slot<Piece.Paint.Num();++Slot)Shade->SetMaterial(Slot,Glass);
            Shade->RegisterComponent();
        }
    }
    Lanterns.Append(Set->Lanterns);
    UE_LOG(LogTemp,Display,TEXT("Oboro loaded %s: %d triangles, %d static meshes, %d lanterns"),*File,Set->Triangles,Set->Pieces.Num(),Set->Lanterns.Num());
    return true;
}

// Import is editor-only. Shipping loads ready-to-render, platform-cooked UStaticMesh buffers.
#if WITH_EDITOR
#include "AssetRegistry/AssetRegistryModule.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UObject/Package.h"

namespace
{
struct FMeshCursor
{
    TArray<uint8> Bytes;
    int64 At=0;
    template<typename T> T Take()
    {
        T Out{};
        if(At+int64(sizeof(T))<=Bytes.Num())
        {
            FMemory::Memcpy(&Out,Bytes.GetData()+At,sizeof(T));
            At+=sizeof(T);
        }
        return Out;
    }
    float Half()
    {
        const uint16 Bits=Take<uint16>();
        const int32 Exponent=(Bits>>10)&31, Fraction=Bits&1023;
        const float Value=Exponent ? float(Fraction+1024)*float(1u<<Exponent)/33554432.f : float(Fraction)/16777216.f;
        return (Bits&32768)?-Value:Value;
    }
    FVector Point()
    {
        const float X=Take<float>(),Y=Take<float>(),Z=Take<float>();
        return OboroSpace::World(X,Y,Z);
    }
};
void MakeTangents(const TArray<FVector>& P,const TArray<FVector>& N,const TArray<int32>& Index,
                  const TArray<FVector2D>& UV,TArray<FProcMeshTangent>& Out)
{
    TArray<FVector> Tx,Ty;
    Tx.SetNumZeroed(P.Num());Ty.SetNumZeroed(P.Num());
    for(int32 K=0;K<Index.Num();K+=3)
    {
        const int32 A=Index[K],B=Index[K+1],C=Index[K+2];
        const FVector E=P[B]-P[A],F=P[C]-P[A];
        const FVector2D R=UV[B]-UV[A],S=UV[C]-UV[A];
        const double D=R.X*S.Y-R.Y*S.X;
        if(FMath::Abs(D)<1.e-10)continue;
        const FVector T=(E*S.Y-F*R.Y)/D, U=(F*R.X-E*S.X)/D;
        Tx[A]+=T;Tx[B]+=T;Tx[C]+=T;
        Ty[A]+=U;Ty[B]+=U;Ty[C]+=U;
    }
    Out.SetNumUninitialized(P.Num());
    for(int32 K=0;K<P.Num();++K)
    {
        FVector T=(Tx[K]-N[K]*FVector::DotProduct(Tx[K],N[K])).GetSafeNormal();
        if(T.IsNearlyZero())
        {
            const FVector Axis=FMath::Abs(N[K].Z)>.88?FVector::RightVector:FVector::UpVector;
            T=FVector::CrossProduct(Axis,N[K]).GetSafeNormal();
        }
        bool bFlip=FVector::DotProduct(FVector::CrossProduct(N[K],T),Ty[K])<0;
        Out[K]=FProcMeshTangent(T,bFlip);
    }
}
}


namespace
{
struct FOboroSourcePart
{
    int32 Bone=-1,Channel=0;
    bool bShade=false;
    TArray<FVector> Points,Normals;
    TArray<FVector2D> UV;
    TArray<FColor> Colors;
    TArray<int32> Faces;
    TArray<FProcMeshTangent> Tangents;
};
template <class T>
T* SculptAsset(const FString& Name)
{
    const FString Path=TEXT("/Game/Oboro/Sculpts/")+Name;
    UPackage* Package=CreatePackage(*Path);
    Package->FullyLoad();
    T* Asset=FindObject<T>(Package,*Name);
    if(!Asset)
    {
        Asset=NewObject<T>(Package,*Name,RF_Public|RF_Standalone|RF_Transactional);
        FAssetRegistryModule::AssetCreated(Asset);
    }
    Asset->Modify();
    Asset->MarkPackageDirty();
    return Asset;
}
void SculptMesh(FOboroPiece& Piece,const FString& Name,const TArray<FOboroSourcePart>& Parts)
{
    UStaticMesh* Mesh=SculptAsset<UStaticMesh>(Name);
    Piece.Mesh=Mesh;
    Piece.Joint=Parts[0].Bone;
    Piece.bShadow=Parts[0].bShade;
    Mesh->SetNumSourceModels(1);
    Mesh->GetStaticMaterials().Reset();
    Mesh->SetLightMapCoordinateIndex(0);
    FMeshBuildSettings& Build=Mesh->GetSourceModel(0).BuildSettings;
    Build.bRecomputeNormals=false;
    Build.bRecomputeTangents=false;
    Build.bUseMikkTSpace=false;
    Build.bUseHighPrecisionTangentBasis=true;
    Build.bRemoveDegenerates=true;
    Build.bGenerateLightmapUVs=false;
    Build.bBuildReversedIndexBuffer=false;

    FMeshDescription D;
    FStaticMeshAttributes A(D);
    A.Register();
    int32 Total=0,Corners=0;
    for(const auto& Src:Parts){Total+=Src.Points.Num();Corners+=Src.Faces.Num();}
    D.ReserveNewVertices(Total);
    D.ReserveNewVertexInstances(Corners);
    D.ReserveNewTriangles(Corners/3);
    D.ReserveNewPolygons(Corners/3);
    auto Coords=A.GetVertexPositions();
    auto Tex=A.GetVertexInstanceUVs();
    Tex.SetNumChannels(1);
    auto Norm=A.GetVertexInstanceNormals();
    auto Tan=A.GetVertexInstanceTangents();
    auto Sign=A.GetVertexInstanceBinormalSigns();
    auto Paint=A.GetVertexInstanceColors();
    auto SlotName=A.GetPolygonGroupMaterialSlotNames();
    TMap<int32,FPolygonGroupID> Groups;
    for(const FOboroSourcePart& Src:Parts)
    {
        if(!Groups.Contains(Src.Channel))
        {
            const FString Label=OboroBaseName(Src.Bone,Src.Channel);
            const FName Tag(*Label);
            const FString MaterialPath=FString::Printf(TEXT("/Game/Oboro/Materials/%s.%s"),*Label,*Label);
            UMaterialInterface* Base=LoadObject<UMaterialInterface>(nullptr,*MaterialPath);
            Mesh->GetStaticMaterials().Emplace(Base,Tag,Tag);
            const auto Slot=D.CreatePolygonGroup();
            SlotName[Slot]=Tag;
            Groups.Add(Src.Channel,Slot);
            Piece.Paint.Add(Src.Channel);
        }
        auto Group=Groups.FindChecked(Src.Channel);
        TArray<FVertexID> Vertices;
        Vertices.Reserve(Src.Points.Num());
        for(const auto& P:Src.Points)
        {
            const FVertexID V=D.CreateVertex();
            Coords[V]=FVector3f(P);
            Vertices.Add(V);
        }
        for(int32 Corner=0;Corner<Src.Faces.Num();Corner+=3)
        {
            FVertexInstanceID IDs[3];
            if(Src.Faces[Corner]==Src.Faces[Corner+1]||Src.Faces[Corner]==Src.Faces[Corner+2]||
               Src.Faces[Corner+1]==Src.Faces[Corner+2])continue;
            for(int32 J=0;J<3;++J)
            {
                const int32 K=Src.Faces[Corner+J];
                const auto V=D.CreateVertexInstance(Vertices[K]);
                IDs[J]=V;
                Norm[V]=FVector3f(Src.Normals[K]);
                Tan[V]=FVector3f(Src.Tangents[K].TangentX);
                Sign[V]=Src.Tangents[K].bFlipTangentY?-1.f:1.f;
                Tex.Set(V,0,FVector2f(Src.UV[K]));
                const FColor C=Src.Colors[K];
                // MeshDescription stores *linear* paint. FStaticMeshBuilder converts
                // to sRGB when packing the vertex buffer. Preserve Blender's exact
                // encoded bytes, especially the midnight blue and the black cords.
                Paint[V]=FVector4f(FLinearColor(C));
            }
            D.CreateTriangle(Group,IDs);
        }
    }
    Mesh->CreateMeshDescription(0,MoveTemp(D));
    Mesh->CommitMeshDescription(0);
    Mesh->Build(true);
    Mesh->MarkPackageDirty();
}
}
#endif

UOboroAssembly* UOboroAssembly::BakeSculpt(const FString& SourceName)
{
#if WITH_EDITOR
    if(SourceName!=TEXT("Ruins")&&SourceName!=TEXT("Spirit")&&SourceName!=TEXT("Warriors")&&SourceName!=TEXT("Sanctuary")
        &&SourceName!=TEXT("Tengu")&&SourceName!=TEXT("Yuki")&&SourceName!=TEXT("Raijin"))return nullptr;
    const FString& File=SourceName;
    FMeshCursor Reader;
    FString Path=FPaths::ProjectContentDir()/TEXT("Stage")/(File+TEXT(".meshbin"));
    if(!FFileHelper::LoadFileToArray(Reader.Bytes,*Path)||Reader.Bytes.Num()<12)return nullptr;
    const uint32 Magic=Reader.Take<uint32>(),Parts=Reader.Take<uint32>(),Count=Reader.Take<uint32>();
    if(Magic!=0x4f425232||Parts>1024||Count>256)return nullptr;
    int32 Tris=0;
    TMap<int32,TArray<FOboroSourcePart>> Batches;
    for(uint32 Part=0;Part<Parts;++Part)
    {
        int32 Joint=Reader.Take<int32>(),Mat=Reader.Take<int32>(),Vertices=Reader.Take<int32>(),Indices=Reader.Take<int32>();
        const bool bShort=Vertices<65536;
        if(Joint< -1||Joint>=Oboro::SpiritStart+Oboro::SpiritBones||Mat<0||Mat>19||Vertices<1||Vertices>2000000
            ||Indices<3||Indices%3||Reader.At+24LL*Vertices+int64(Indices)*(bShort?2:4)>Reader.Bytes.Num())return nullptr;
        TArray<FVector> Positions,Normals;
        TArray<FVector2D> UV;
        TArray<FColor> Colors;
        TArray<int32> Triangles;
        TArray<FProcMeshTangent> Tangents;
        Positions.Reserve(Vertices);Normals.Reserve(Vertices);Colors.Reserve(Vertices);UV.Reserve(Vertices);
        for(int32 K=0;K<Vertices;++K)
        {
            Positions.Add(Reader.Point());
            const int8 X=Reader.Take<int8>(),Y=Reader.Take<int8>(),Z=Reader.Take<int8>();
            Reader.Take<uint8>();
            FVector N(-double(Z),double(X),double(Y));
            if(!N.Normalize())N=FVector::UpVector;
            Normals.Add(N);
            const float U=Reader.Half(),V=Reader.Half();
            UV.Emplace(U,1.f-V);
            const uint8 R=Reader.Take<uint8>(),G=Reader.Take<uint8>(),B=Reader.Take<uint8>();
            Reader.Take<uint8>();
            // Runtime vertex factories pass 8-bit colors as UNORM. Decode sRGB in the material.
            Colors.Add(FColor(R,G,B,255));
        }
        Triangles.Reserve(Indices);
        for(int32 K=0;K<Indices;++K)
        {
            const uint32 Index=bShort?uint32(Reader.Take<uint16>()):Reader.Take<uint32>();
            if(Index>=uint32(Vertices))return nullptr;
            Triangles.Add(int32(Index));
        }
        MakeTangents(Positions,Normals,Triangles,UV,Tangents);
        bool bShadow=(File!=TEXT("Ruins")||Joint<12)&&(Mat!=2&&Mat<17)&&(Joint>=0||Mat==3||Mat==5||Mat==6||Mat==10);
        const int32 Group=Joint<0?1000+Mat:(Joint+1)*2+int32(bShadow);
        FOboroSourcePart& Batch=Batches.FindOrAdd(Group).AddDefaulted_GetRef();
        Batch.Bone=Joint;Batch.Channel=Mat;Batch.bShade=bShadow;
        Batch.Points=MoveTemp(Positions);Batch.Faces=MoveTemp(Triangles);
        Batch.Normals=MoveTemp(Normals);Batch.UV=MoveTemp(UV);
        Batch.Colors=MoveTemp(Colors);Batch.Tangents=MoveTemp(Tangents);
        Tris+=Indices/3;
    }
    UOboroAssembly* Assembly=SculptAsset<UOboroAssembly>(TEXT("DA_")+File);
    Assembly->Pieces.Reset();Assembly->Lanterns.Reset();
    Assembly->Triangles=Tris;
    if(Reader.At+int64(Count)*16!=Reader.Bytes.Num())return nullptr;
    for(uint32 K=0;K<Count;++K)
    {
        FOboroLantern& Item=Assembly->Lanterns.AddDefaulted_GetRef();
        Item.Position=Reader.Point();
        Item.Size=Reader.Take<float>();
    }
    for(auto& Pair:Batches)
    {
        const FOboroSourcePart& Part=Pair.Value[0];
        const int32 Index=Part.Bone;
        FString Prefix=File;
        if(File==TEXT("Warriors"))Prefix=Index>=Oboro::BoneCount?TEXT("Akaki"):TEXT("Sakuya");
        const int32 N=Index<0?Part.Channel:Index>=Oboro::SpiritStart?Index-Oboro::SpiritStart:Index%Oboro::BoneCount;
        const FString Name=FString::Printf(TEXT("SM_%s_%02d%s"),*Prefix,N,Part.bShade?TEXT(""):TEXT("_Light"));
        SculptMesh(Assembly->Pieces.AddDefaulted_GetRef(),Name,Pair.Value);
    }
    Assembly->MarkPackageDirty();
    UE_LOG(LogTemp,Display,TEXT("OBORO BAKED %s triangles=%d pieces=%d"),*File,Tris,Assembly->Pieces.Num());
    return Assembly;
#else
    return nullptr;
#endif
}
