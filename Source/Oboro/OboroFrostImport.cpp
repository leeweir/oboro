#include "OboroFrost.h"

#if WITH_EDITOR
#include "Animation/AnimData/IAnimationDataController.h"
#include "Animation/AnimSequence.h"
#include "Animation/Skeleton.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescription.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "ReferenceSkeleton.h"
#include "Rendering/SkeletalMeshModel.h"
#include "Rendering/SkeletalMeshLODModel.h"
#include "SkeletalMeshAttributes.h"
#include "UObject/Package.h"

namespace FrostImport
{
template <typename T> T* Asset(const FString& Name,const FString& Folder=TEXT("Frost"))
{
    const FString Path=FString(TEXT("/Game/Oboro"))/Folder/Name;
    UPackage* Package=CreatePackage(*Path);
    Package->FullyLoad();
    T* Item=FindObject<T>(Package,*Name);
    if(!Item)
    {
        Item=NewObject<T>(Package,*Name,RF_Standalone|RF_Public|RF_Transactional);
        FAssetRegistryModule::AssetCreated(Item);
    }
    Item->Modify();
    Item->MarkPackageDirty();
    return Item;
}

// Generated locally by tools/forge/hoarfrost or tools/forge/armory. All vectors are already in UE centimetres.
struct FInput
{
    TArray<uint8> Bytes;
    int32 At=0;
    bool bOK=true;
    bool Load(const TCHAR* Name,const FString& Folder=TEXT("Frost"))
    {
        return FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectDir()/TEXT("Intermediate")/Folder/Name));
    }
    template<typename T> T Read()
    {
        T V{};
        if(!bOK || At+int64(sizeof(T))>Bytes.Num()){bOK=false;return V;}
        FMemory::Memcpy(&V,Bytes.GetData()+At,sizeof(T));
        At+=sizeof(T);
        return V;
    }
    FVector3f V3(){const float X=Read<float>(),Y=Read<float>(),Z=Read<float>();return FVector3f(X,Y,Z);}
    FName Name()
    {
        const uint8 Size=Read<uint8>();
        if(!bOK||!Size||Size>64||At+Size>Bytes.Num()){bOK=false;return NAME_None;}
        const FString S(Size,reinterpret_cast<const ANSICHAR*>(Bytes.GetData()+At));
        At+=Size;
        return FName(*S);
    }
    bool End() const {return bOK&&At==Bytes.Num();}
};

struct FVertex
{
    FVector3f N,T;
    FVector2f UV;
    FVector4f C;
    float Sign;
};

bool Skin(UOboroFrost* Set,const FString& Role=TEXT("Frostbride"),USkeletalMesh** Out=nullptr)
{
    const FString Folder=Set?TEXT("Frost"):TEXT("Guardians");
    const FString Filename=Set?FString(TEXT("frost.skin")):Role+TEXT(".skin");
    FInput Src;
    if(!Src.Load(*Filename,Folder)||Src.Read<uint32>()!=0x314B5346)return false;
    const int32 Bones=Src.Read<int32>(),Slots=Src.Read<int32>(),Count=Src.Read<int32>(),Faces=Src.Read<int32>();
    if(Bones<2||Bones>255||Slots<1||Slots>32||Count<3||Count>2000000||Faces<1||Faces>3000000)return false;
    USkeleton* Skeleton=Asset<USkeleton>(Set?FString(TEXT("SKEL_Frost")):TEXT("SKEL_")+Role,Folder);
    USkeletalMesh* Mesh=Asset<USkeletalMesh>(TEXT("SK_")+Role,Folder);
    FMeshDescription D;
    FSkeletalMeshAttributes Attr(D);
    Attr.Register();
    Attr.ReserveNewBones(Bones);
    FReferenceSkeleton Bind;
    {
        FReferenceSkeletonModifier Edit(Bind,Skeleton);
        auto Names=Attr.GetBoneNames();
        auto Parents=Attr.GetBoneParentIndices();
        auto Poses=Attr.GetBonePoses();
        for(int32 I=0;I<Bones;++I)
        {
            const FName Name=Src.Name();
            const int32 Parent=Src.Read<int32>();
            const FTransform Local(FVector(Src.V3()));
            if(Name.IsNone()||Parent>=I||Parent<(I?0:-1)||Local.ContainsNaN()||!Src.bOK)return false;
            Edit.Add(FMeshBoneInfo(Name,Name.ToString(),Parent),Local);
            const FBoneID Bone=Attr.CreateBone();
            Names[Bone]=Name;Parents[Bone]=Parent;Poses[Bone]=Local;
        }
    }
    TArray<FSkeletalMaterial> Materials;
    auto Labels=Attr.GetPolygonGroupMaterialSlotNames();
    for(int32 I=0;I<Slots;++I)
    {
        const FName Name=Src.Name();
        const FString Path=FString::Printf(TEXT("/Game/Oboro/%s/%s.%s"),*Folder,*Name.ToString(),*Name.ToString());
        auto* Mat=LoadObject<UMaterialInterface>(nullptr,*Path);
        if(!Mat)return false;
        Materials.Emplace(Mat,true,false,Name,Name);
        Labels[D.CreatePolygonGroup()]=Name;
    }
    D.ReserveNewVertices(Count);
    D.ReserveNewVertexInstances(Faces*3);
    D.ReserveNewTriangles(Faces);
    D.ReserveNewPolygons(Faces);
    auto Points=Attr.GetVertexPositions();
    auto Skinning=Attr.GetVertexSkinWeights();
    auto UV=Attr.GetVertexInstanceUVs();
    UV.SetNumChannels(1);
    auto Normals=Attr.GetVertexInstanceNormals();
    auto Tangents=Attr.GetVertexInstanceTangents();
    auto Signs=Attr.GetVertexInstanceBinormalSigns();
    auto Colors=Attr.GetVertexInstanceColors();
    if(Set)
    {
        Set->Contour.Reset();
        Set->LeftSole.Reset();Set->RightSole.Reset();
    }
    const int32 Left=Bind.FindBoneIndex(TEXT("foot_L")),Right=Bind.FindBoneIndex(TEXT("foot_R"));
    TMap<FIntVector,int32> Samples;
    TArray<uint8> Fabric;
    for(const auto& Info:Bind.GetRawRefBoneInfo())
    {
        const FString Bone=Info.Name.ToString();
        Fabric.Add(Bone.StartsWith(TEXT("sleeve"))?2:Bone.StartsWith(TEXT("hem"))?1:0);
    }
    TArray<FVertex> Data;
    Data.SetNumUninitialized(Count);
    for(FVertex& V:Data)
    {
        const auto Vertex=D.CreateVertex();
        Points[Vertex]=Src.V3();
        V.N=Src.V3();V.T=Src.V3();V.Sign=Src.Read<float>();
        V.UV.X=Src.Read<float>();V.UV.Y=Src.Read<float>();
        const uint8 R=Src.Read<uint8>(),G=Src.Read<uint8>(),B=Src.Read<uint8>(),A=Src.Read<uint8>();
        // The skeletal importer packs MeshDescription colours with ToFColor(false).
        // Preserve the encoded paint bytes until the material decodes them once.
        V.C=FVector4f(FColor(R,G,B,A).ReinterpretAsLinear());
        uint8 Ids[4];for(auto& Id:Ids)Id=Src.Read<uint8>();
        TArray<UE::AnimationCore::FBoneWeight,TInlineAllocator<4>> Weights;
        FOboroSilkPin Pin;
        Pin.Position=FVector(Points[Vertex]);
        uint8 Type=0;int32 Influence=0;
        for(uint8 Id:Ids)
        {
            const uint8 W=Src.Read<uint8>();
            if(Id>=Bones)return false;
            if(W){Weights.Emplace(Id,W);Type=FMath::Max(Type,Fabric[Id]);}
            Pin.Index[Influence]=Id;
            Pin.Weight[Influence++]=W/255.f;
        }
        if(Weights.IsEmpty()||!Src.bOK||Points[Vertex].ContainsNaN()||V.N.ContainsNaN()||V.T.ContainsNaN()||V.UV.ContainsNaN())return false;
        Skinning.Set(Vertex,MakeArrayView(Weights));
        if(Set&&Pin.Position.Z<.64)
        {
            for(int32 J=0;J<4;++J)
            {
                if(Pin.Weight[J]<.98f)continue;
                if(Pin.Index[J]==Left)Set->LeftSole.Add(Pin.Position);
                if(Pin.Index[J]==Right)Set->RightSole.Add(Pin.Position);
            }
        }
        if(Set&&Type&&Pin.Position.Z<(Type==2?91.:47.))
        {
            const FVector P=Pin.Position;
            const FIntVector Cell(FMath::RoundToInt(P.X*.41),FMath::RoundToInt(P.Y*.41),
                Type*100+FMath::FloorToInt(P.Z*.094));
            if(int32* I=Samples.Find(Cell))
            {
                if(P.Z<Set->Contour[*I].Position.Z)Set->Contour[*I]=Pin;
            }
            else Samples.Add(Cell,Set->Contour.Add(Pin));
        }
    }
    for(int32 I=0;I<Faces;++I)
    {
        const int32 Slot=Src.Read<int32>();
        FVertexInstanceID Corners[3];
        if(Slot<0||Slot>=Slots)return false;
        for(auto& Corner:Corners)
        {
            const int32 K=Src.Read<int32>();
            if(!Data.IsValidIndex(K)||!Src.bOK)return false;
            const auto& V=Data[K];
            Corner=D.CreateVertexInstance(FVertexID(K));
            Normals[Corner]=V.N;Tangents[Corner]=V.T;Signs[Corner]=V.Sign;
            UV.Set(Corner,0,V.UV);Colors[Corner]=V.C;
        }
        D.CreateTriangle(FPolygonGroupID(Slot),Corners);
    }
    if(!Src.End())return false;
    Mesh->PreEditChange(nullptr);
    Mesh->SetNumSourceModels(0);
    Mesh->GetImportedModel()->LODModels.Empty();
    Mesh->GetImportedModel()->LODModels.Add(new FSkeletalMeshLODModel());
    Mesh->SetNumSourceModels(1);
    Mesh->SetRefSkeleton(Bind);
    Mesh->SetMaterials(Materials);
    Mesh->SetSkeleton(Skeleton);
    FSkeletalMeshLODInfo& LOD=*Mesh->GetLODInfo(0);
    LOD.BuildSettings.bRecomputeNormals=false;
    LOD.BuildSettings.bRecomputeTangents=false;
    LOD.BuildSettings.bUseMikkTSpace=false;
    LOD.BuildSettings.bUseFullPrecisionUVs=true;
    LOD.BuildSettings.bRemoveDegenerates=true;
    LOD.BuildSettings.ThresholdPosition=0.00001f;
    LOD.ReductionSettings.NumOfTrianglesPercentage=1;
    LOD.ReductionSettings.NumOfVertPercentage=1;
    LOD.LODHysteresis=.02f;
    Mesh->CreateMeshDescription(0,MoveTemp(D));
    if(!Mesh->CommitMeshDescription(0))return false;
    Mesh->CalculateInvRefMatrices();
    if(!Skeleton->MergeAllBonesToBoneTree(Mesh))return false;
    Skeleton->UpdateReferencePoseFromMesh(Mesh);
    Skeleton->SetPreviewMesh(Mesh);
    Mesh->PostEditChange();
    if(Set)
    {
        Set->Body=Mesh;
        Set->Triangles=Faces;
    }
    if(Out)*Out=Mesh;
    UE_LOG(LogTemp,Display,TEXT("OBORO SKIN %s %d verts, %d tris, %d bones, %d slots"),*Role,Count,Faces,Bones,Slots);
    return true;
}

bool Dances(UOboroFrost* Set)
{
    FInput Src;
    if(!Src.Load(TEXT("frost.dances"))||Src.Read<uint32>()!=0x31445346)return false;
    const int32 ClipCount=Src.Read<int32>(),Rate=Src.Read<int32>();
    if(ClipCount<1||ClipCount>64||Rate<15||Rate>120)return false;
    auto* Skeleton=Set->Body->GetSkeleton();
    const auto& Bind=Set->Body->GetRefSkeleton();
    Set->Dances.Reset();
    for(int32 I=0;I<ClipCount;++I)
    {
        const FName Id=Src.Name();
        const int32 Frames=Src.Read<int32>(),Tracks=Src.Read<int32>();
        if(Id.IsNone()||Frames<2||Frames>1800||Tracks<1||Tracks>Bind.GetRawBoneNum())return false;
        UAnimSequence* Anim=Asset<UAnimSequence>(TEXT("A_Frost_")+Id.ToString());
        Anim->SetSkeleton(Skeleton);
        Anim->SetPreviewMesh(Set->Body);
        auto& C=Anim->GetController();
        C.OpenBracket(FText::FromString(TEXT("Oboro • Frost")),false);
        C.InitializeModel();
        C.RemoveAllBoneTracks(false);
        C.SetFrameRate(FFrameRate(Rate,1),false);
        C.SetNumberOfFrames(FFrameNumber(Frames-1),false);
        TArray<FVector3f> P,S;
        TArray<FQuat4f> R;
        P.SetNumUninitialized(Frames);
        R.SetNumUninitialized(Frames);
        S.Init(FVector3f::OneVector,Frames);
        bool bOK=true;
        for(int32 K=0;K<Tracks&&bOK;++K)
        {
            const FName Bone=Src.Name();
            for(int32 F=0;F<Frames;++F)
            {
                P[F]=Src.V3();
                R[F].X=Src.Read<float>();R[F].Y=Src.Read<float>();
                R[F].Z=Src.Read<float>();R[F].W=Src.Read<float>();
                if(P[F].ContainsNaN()||R[F].ContainsNaN()||!R[F].IsNormalized()){bOK=false;break;}
            }
            bOK=bOK&&Src.bOK&&Bind.FindBoneIndex(Bone)!=INDEX_NONE&&C.AddBoneCurve(Bone,false)&&C.SetBoneTrackKeys(Bone,P,R,S,false);
        }
        C.NotifyPopulated();
        C.CloseBracket(false);
        if(!bOK)
        {
            UE_LOG(LogTemp,Error,TEXT("OBORO DANCE invalid keys: %s byte %d"),*Id.ToString(),Src.At);
            return false;
        }
        Anim->MarkPackageDirty();
        Set->Dances.Add(Id,Anim);
        UE_LOG(LogTemp,Display,TEXT("OBORO DANCE %s %d frames x %d tracks"),*Id.ToString(),Frames,Tracks);
    }
    return Src.End();
}
}
#endif

USkeletalMesh* UOboroFrost::BakeGuardian(const FString& Role)
{
#if WITH_EDITOR
    if(Role==TEXT("Sakuya")||Role==TEXT("Akaki")||Role==TEXT("Tengu")||Role==TEXT("Raijin"))
    {
        USkeletalMesh* Mesh=nullptr;
        if(FrostImport::Skin(nullptr,Role,&Mesh))return Mesh;
        UE_LOG(LogTemp,Error,TEXT("OBORO SKIN failed for %s. Check Intermediate/Guardians."),*Role);
    }
#endif
    return nullptr;
}

UOboroFrost* UOboroFrost::BakeFrost(bool bMotionOnly)
{
#if WITH_EDITOR
    auto* Set=FrostImport::Asset<UOboroFrost>(TEXT("DA_Frost"));
    if((!bMotionOnly&&!FrostImport::Skin(Set))||!Set->Body||!FrostImport::Dances(Set))
    {
        UE_LOG(LogTemp,Error,TEXT("OBORO FROST failed to import. Check Intermediate/Frost."));
        return nullptr;
    }
    Set->MarkPackageDirty();
    return Set;
#else
    return nullptr;
#endif
}
