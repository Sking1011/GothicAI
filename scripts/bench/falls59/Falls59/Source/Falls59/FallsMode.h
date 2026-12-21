#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "RHIResources.h"
#include "FallsMode.generated.h"

UCLASS()
class AFallsMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AFallsMode();
    virtual void StartPlay() override;
    virtual void Tick(float Seconds) override;

private:
    struct FPose { FString Name; FVector Eye, Target; };
    TArray<FPose> Poses;
    TArray<double> Starts;
    FGPUFenceRHIRef Previous;
    FString Output, Csv;
    UPROPERTY()
    TObjectPtr<class ACameraActor> Camera;
    UPROPERTY()
    TArray<TObjectPtr<class UNiagaraComponent>> Jets;
    int32 View = 0, Frame = 0;
    bool Capture = false;
};
