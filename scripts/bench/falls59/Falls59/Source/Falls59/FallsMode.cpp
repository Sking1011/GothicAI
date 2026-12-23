#include "FallsMode.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"
#include "Misc/App.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraSystem.h"
#include "ProceduralMeshComponent.h"
#include "RenderCommandFence.h"
#include "RenderingThread.h"
#include "RHICommandList.h"
#include "UnrealClient.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, Falls59, "Falls59");

namespace
{
template<class T> T* MakePart(UWorld* World)
{
    auto* Owner=World->SpawnActor<AActor>();
    auto* Part=NewObject<T>(Owner);
    Owner->SetRootComponent(Part);
    Owner->AddInstanceComponent(Part);
    Part->SetMobility(EComponentMobility::Movable);
    return Part;
}

void BuildMesh(UWorld* World, const FString& Dir, const FString& Name)
{
    TArray<uint8> Data;
    if (!FFileHelper::LoadFileToArray(Data, *(Dir/(Name+TEXT(".bin")))) || Data.Num()<8)
        UE_LOG(LogTemp,Fatal,TEXT("Missing mesh %s"),*Name);
    int32 Counts[2];
    FMemory::Memcpy(Counts,Data.GetData(),8);
    if (Counts[0]<=0 || Counts[0]>65535 || Counts[1]<=0 || Data.Num()!=8+Counts[0]*32+Counts[1]*12)
        UE_LOG(LogTemp,Fatal,TEXT("Invalid mesh %s"),*Name);
    TArray<FVector> P,N;
    TArray<FVector2D> UV;
    TArray<int32> Indices;
    const uint8* Cursor=Data.GetData()+8;
    for(int32 I=0;I<Counts[0];++I,Cursor+=32)
    {
        float V[8];
        FMemory::Memcpy(V,Cursor,32);
        P.Emplace(V[0],V[1],V[2]);
        N.Emplace(V[3],V[4],V[5]);
        UV.Emplace(V[6],V[7]);
    }
    Indices.SetNumUninitialized(Counts[1]*3);
    FMemory::Memcpy(Indices.GetData(),Cursor,Indices.Num()*4);
    for(int32 Id:Indices)
        if(Id<0 || Id>=P.Num()) UE_LOG(LogTemp,Fatal,TEXT("Bad index"));
    auto* Mesh=MakePart<UProceduralMeshComponent>(World);
    auto* Mat=LoadObject<UMaterialInterface>(nullptr,*(TEXT("/Game/Falls/")+Name+TEXT(".")+Name));
    if(!Mat) UE_LOG(LogTemp,Fatal,TEXT("Missing material %s"),*Name);
    Mesh->CreateMeshSection_LinearColor(0,P,Indices,N,UV,{}, {},false);
    Mesh->SetMaterial(0,Mat);
    Mesh->SetCastShadow(Name==TEXT("Rock"));
    Mesh->RegisterComponent();
}
}

AFallsMode::AFallsMode()
{
    DefaultPawnClass=nullptr;
    HUDClass=nullptr;
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=true;
    PrimaryActorTick.TickGroup=TG_PrePhysics;
}

void AFallsMode::StartPlay()
{
    Super::StartPlay();
    if(!FParse::Value(FCommandLine::Get(),TEXT("FallsOut="),Output))
        UE_LOG(LogTemp,Fatal,TEXT("Supply a fresh FallsOut path"));
    Capture=FParse::Param(FCommandLine::Get(),TEXT("CaptureFalls"));
    const bool Empty=FParse::Param(FCommandLine::Get(),TEXT("EmptyFalls"));
    const FString Dir=FPaths::ProjectContentDir()/TEXT("Bench");
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(Dir/TEXT("views.txt")));
    for(const auto& Row:Rows)
    {
        TArray<FString> V;
        Row.ParseIntoArrayWS(V);
        if(V.Num()!=7) UE_LOG(LogTemp,Fatal,TEXT("Invalid camera row"));
        auto Position=[&](int32 I) {return FVector(FCString::Atod(*V[I]),FCString::Atod(*V[I+1]),FCString::Atod(*V[I+2]));};
        Poses.Add(FPose{V[0],Position(1),Position(4)});
    }
    if(Poses.Num()!=3) UE_LOG(LogTemp,Fatal,TEXT("Expected three views"));
    auto* W=GetWorld();
    BuildMesh(W,Dir,TEXT("Rock"));
    BuildMesh(W,Dir,TEXT("Lake"));
    if(!Empty)
    {
        BuildMesh(W,Dir,TEXT("Curtain"));
        BuildMesh(W,Dir,TEXT("Whitewater"));
        auto* Spray=LoadObject<UNiagaraSystem>(nullptr,TEXT("/Game/Falls/Spray.Spray"));
        if(!Spray) UE_LOG(LogTemp,Fatal,TEXT("Niagara spray unavailable"));
        for(const FVector Hit:{FVector(30818,23064,3988),FVector(31506,23007,3988)})
            for(int32 J=-3;J<=3;++J)
            {
                auto* Jet=UNiagaraFunctionLibrary::SpawnSystemAtLocation(W,Spray,Hit+FVector(J*54,0,0),
                    FRotator(0,J*51,0),FVector(1.6),false,true,ENCPoolMethod::None,false);
                if(!Jet) UE_LOG(LogTemp,Fatal,TEXT("Niagara component failed"));
                Jets.Add(Jet);
            }
    }
    auto* Sun=MakePart<UDirectionalLightComponent>(W);
    Sun->SetWorldRotation(FVector(.56,0,-435./504.).Rotation());
    Sun->SetIntensity(128000.f);
    Sun->SetAtmosphereSunLight(true);
    Sun->RegisterComponent();
    MakePart<USkyAtmosphereComponent>(W)->RegisterComponent();
    auto* Sky=MakePart<USkyLightComponent>(W);
    Sky->SetIntensity(4.7f);
    Sky->RegisterComponent();
    Sky->RecaptureSky();
    Camera=W->SpawnActor<ACameraActor>();
    auto* Lens=Camera->GetCameraComponent();
    Lens->SetAspectRatio(16.f/9.f);
    Lens->SetFieldOfView(2.f*FMath::RadiansToDegrees(FMath::Atan(FMath::Tan(FMath::DegreesToRadians(33.75f))*16.f/9.f)));
    Lens->SetConstraintAspectRatio(false);
    auto& Post=Lens->PostProcessSettings;
    Post.bOverride_AutoExposureMethod=true;
    Post.AutoExposureMethod=AEM_Manual;
    Post.bOverride_AutoExposureApplyPhysicalCameraExposure=true;
    Post.AutoExposureApplyPhysicalCameraExposure=false;
    Post.bOverride_AutoExposureBias=true;
    Post.AutoExposureBias=-15.05f;
    Post.bOverride_VignetteIntensity=true;
    Post.VignetteIntensity=0;
    W->GetFirstPlayerController()->SetViewTarget(Camera);
    FApp::SetFixedDeltaTime(1./60.);
    FApp::SetUseFixedTimeStep(true);
    Csv=TEXT("view,frame,elapsed_ms\n");
    Starts.Reserve(961);
    UE_LOG(LogTemp,Display,TEXT("Falls59 jets=%d FOV=%f"),Jets.Num(),Lens->FieldOfView);
}

void AFallsMode::Tick(float Seconds)
{
    Super::Tick(Seconds);
    if(!Camera || FScreenshotRequest::IsScreenshotRequested()) return;
    if(View==Poses.Num())
    {
        if(!FFileHelper::SaveStringToFile(Csv,*(Output/TEXT("cadence.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            UE_LOG(LogTemp,Fatal,TEXT("Cannot write benchmark output"));
        SetActorTickEnabled(false);
        FPlatformMisc::RequestExit(false);
        return;
    }
    const auto& Pose=Poses[View];
    const int32 Warm=View==0?360:120;
    const int32 I=Frame-Warm;
    if(Frame==0)
    {
        Camera->SetActorLocationAndRotation(Pose.Eye,(Pose.Target-Pose.Eye).Rotation());
        GetWorld()->GetFirstPlayerController()->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
    if(I==0)
    {
        auto* Client=GetWorld()->GetGameViewport();
        if(!Client || !Client->Viewport || Client->Viewport->GetSizeXY()!=FIntPoint(1920,1080))
            UE_LOG(LogTemp,Fatal,TEXT("Expected 1920x1080"));
        for(UNiagaraComponent* Jet:Jets) if(!IsValid(Jet) || !Jet->IsActive())
            UE_LOG(LogTemp,Fatal,TEXT("Inactive Niagara emitter"));
    }
    if(I>=0) Starts.Add(FPlatformTime::Seconds());
    FGPUFenceRHIRef Next=RHICreateGPUFence(TEXT("Falls"));
    ENQUEUE_RENDER_COMMAND(EndFalls)(
        [Next,Older=MoveTemp(Previous)](FRHICommandListImmediate& Cmd) {
            Cmd.WriteGPUFence(Next.GetReference());
            Cmd.ImmediateFlush(EImmediateFlushType::DispatchToRHIThread);
            if(Older.IsValid()) Older->Wait(Cmd,FRHIGPUMask::GPU0());
        });
    Previous=MoveTemp(Next);
    FRenderCommandFence Submitted;
    Submitted.BeginFence();
    Submitted.Wait();
    if(Capture && (I==0 || I==25))
        FScreenshotRequest::RequestScreenshot(Output/(Pose.Name+FString::FromInt(I)+TEXT(".png")),false,false);
    ++Frame;
    if(I==(Capture?30:960))
    {
        if(!Capture)
            for(int32 K=1;K<Starts.Num();++K)
                Csv+=FString::Printf(TEXT("%s,%d,%.6f\n"),*Pose.Name,K,(Starts[K]-Starts[K-1])*1000.);
        Starts.Reset();
        ++View;
        Frame=0;
    }
}
