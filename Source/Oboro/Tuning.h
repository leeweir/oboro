#pragma once
// Shared combat tuning. These values feed both the browser build and the
// referee, so keep them free of engine types and keep them deterministic.
namespace Oboro { namespace Tune {
constexpr float MaxBoss=1660;
constexpr float BloodThreshold=.704f, MirrorThreshold=.283f;
constexpr float DrawLength=.644f, BreakLength=1.57f, MirrorLength=3.14f;
constexpr float ShadowDelay=.989f, ShadowWidth=.96f, ShadowFade=.443f;
constexpr float LastLength=1.617f, LastImpact=.641f, LastStandGrace=10.f;
constexpr int SealCount=2;
constexpr float GuardMinimum=.29f, GuardDrain=6.f;
constexpr float IntroLength=4.3f, ChangeLength=2.35f, EndLength=3.87f;
constexpr float EvadeEnergy=24.f, DrawEnergy=18.f, GuardRaiseEnergy=6.f;
constexpr float GuardBlockCost=24.f, GuardHeavyBlockCost=34.f;
constexpr float DashLength=.381f, ImpaleLength=.837f, ArtLength=.973f;
} }
