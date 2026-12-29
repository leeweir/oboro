#include "OboroPhoto.h"
#include "OboroMode.h"
#include "OboroLayout.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#if defined(PLATFORM_WASM) && PLATFORM_WASM
#include <emscripten/emscripten.h>
#endif

void AOboroDuel::RequestPhoto()
{
    if(PendingShot)return;
    PendingShot=++ShotSerial;
    bShotSent=bCleanFrameDrawn=false;
    // Only a watchdog for a missing browser response. Normal completion is by ID.
    ShotDeadline=FPlatformTime::Seconds()+12.;
}
void AOboroDuel::CancelPhotoRequest()
{
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    if(PendingShot&&bShotSent)
        MAIN_THREAD_EM_ASM({
            if(Number(document.body.dataset.postcard)===$0)delete document.body.dataset.postcard;
        },PendingShot);
#endif
    PendingShot=0;
}
bool AOboroDuel::HidePhotoHUD()
{
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    if(PendingShot)
    {
        // Submit at least one HUD-free draw before requesting a fresh canvas frame.
        if(bCleanFrameDrawn&&!bShotSent)
        {
            MAIN_THREAD_EM_ASM({
                document.body.dataset.postcard=String($0);
                window.dispatchEvent(new CustomEvent('oboro-save',{detail:$0}));
            },PendingShot);
            bShotSent=true;
        }
        bCleanFrameDrawn=true;
        return true;
    }
#endif
    return bClean;
}
void AOboroDuel::TogglePhoto()
{
    if(bMenu||bFinishWindow())return;
    bPhoto=!bPhoto;
    bPhotoDrag=false;
    bWaitForPhotoRelease=false;
    PinchSpan=0;
    CancelPhotoRequest();
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    MAIN_THREAD_EM_ASM({document.body.dataset.photo = $0 ? '1':'0';},int32(bPhoto));
#endif
    Subject=Queued=PrevHeld=0;
    bClean=false;
    ApplyAudioPause();
    Sample.build(Fight);
    if(bPhoto)
    {
        if(APlayerController* PC=Cast<APlayerController>(GetController()))
            PC->GetViewportSize(PhotoViewport.X,PhotoViewport.Y);
        Orbit.open(Fight,Sample,0);
        Orbit.apply(Sample);
    }
    View(0);Atmosphere(0);
}
void AOboroDuel::Photograph(APlayerController* PC,float Dt)
{
    const auto Down=[PC](const FKey& K){return PC->IsInputKeyDown(K);};
    const auto Press=[PC](const FKey& K){return PC->WasInputKeyJustPressed(K);};
    if(Press(EKeys::Escape)||Press(EKeys::C)||Press(EKeys::P)||Press(EKeys::Gamepad_Special_Left))
    {
        TogglePhoto();return;
    }
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    if(PendingShot)
    {
        if(FPlatformTime::Seconds()>=ShotDeadline)CancelPhotoRequest();
        else if(bShotSent&&MAIN_THREAD_EM_ASM_INT({
            return Number(document.body.dataset.postcard)===$0?0:1;
        },PendingShot))PendingShot=0;
        if(PendingShot)return;
    }
    if(Press(EKeys::V))RequestPhoto();
#endif
    if(Press(EKeys::H))bClean=!bClean;
    int32 Target=-1;
    if(Press(EKeys::R)||Press(EKeys::Zero))Target=0;
    if(Press(EKeys::One))Target=1;
    if(Press(EKeys::Two))Target=2;
    if(Press(EKeys::Three))Target=3;
    if(Press(EKeys::Tab)||Press(EKeys::Gamepad_FaceButton_Top))Target=(Subject+1)%4;
    int32 Width=0,Height=0;
    PC->GetViewportSize(Width,Height);
    const FOboroLayout L(float(FMath::Max(Width,1)),float(FMath::Max(Height,1)));
    float X=0,Y=0;
    bool bTouch=false;
    PC->GetInputTouchState(ETouchIndex::Touch1,X,Y,bTouch);
    const bool bNewTouch=TouchPress&1;
    if(bNewTouch){X=TouchStart[0].X;Y=TouchStart[0].Y;}
    const bool bDrag=bTouch||bNewTouch||(Down(EKeys::LeftMouseButton)&&PC->GetMousePosition(X,Y));
    // The camera icon and the focus selector partly overlap. The press
    // which opened the camera must end before it can manipulate the shot.
    if(bWaitForPhotoRelease&&bDrag&&!bNewTouch&&!Press(EKeys::LeftMouseButton))return;
    bWaitForPhotoRelease=false;
    const FVector2D V(X,Y);
    float DX=0,DY=0;
    const float T=FMath::Min(.06f,Dt);
    float X2=0,Y2=0;
    bool bSecond=false;
    PC->GetInputTouchState(ETouchIndex::Touch2,X2,Y2,bSecond);
    const float Gap=bTouch&&bSecond?FMath::Max(3.f,float((V-FVector2D(X2,Y2)).Size())):0;
    const float Pinch=PinchSpan>0&&Gap>0?FMath::Clamp(PinchSpan/Gap-1.f,-.221f,.221f):0.f;
    if(bDrag&&bPhotoDrag&&!bNewTouch&&Gap==0&&PinchSpan==0)
    {
        DX=float(V.X-LastPointer.X)*.00623f;
        DY=float(LastPointer.Y-V.Y)*.00542f;
    }
    PinchSpan=Gap;
    if(bDrag&&!bSecond&&(!bPhotoDrag||bNewTouch))
    {
        const float DXEdge=(Width-X-L.Inset)/L.Scale;
        const float DYEdge=(Y-L.Inset)/L.Scale;
        if(bClean&&bNewTouch)bClean=false;
        else if(!bClean)
        {
            int32 Row=L.bTall&&DYEdge>56?1:0;
            int32 Index=DXEdge>134.5?1:0;
            if(FMath::Abs(DYEdge-25-67*Row)<31&&FMath::Abs(DXEdge-62-145*Index)<70)
            {
                if(Index+2*Row==0){if(bTouch)TouchState|=1;TogglePhoto();return;}
                if(Index+2*Row==1)Target=(Subject+1)%4;
            }
#if defined(PLATFORM_WASM) && PLATFORM_WASM
            if(bControlsOnScreen)
            {
                float Column=L.bTall?0.f:290.f;
                float Line=L.bTall?92.f:25.f;
                if(FMath::Abs(DYEdge-Line)<31)
                {
                    if(FMath::Abs(DXEdge-Column-62)<70)RequestPhoto();
                    if(FMath::Abs(DXEdge-Column-207)<70)bClean=true;
                }
            }
#endif
        }
    }
    LastPointer=V;bPhotoDrag=bDrag&&(!bNewTouch||bTouch);
    DX+=(float(Down(EKeys::Right))-float(Down(EKeys::Left))+PC->GetInputAnalogKeyState(EKeys::Gamepad_RightX))*1.91f*T;
    DY+=PC->GetInputAnalogKeyState(EKeys::Gamepad_RightY)*1.23f*T;
    float Zoom=Pinch+.123f*(float(Press(EKeys::MouseScrollDown))-float(Press(EKeys::MouseScrollUp)));
    Zoom+=T*(float(Down(EKeys::Hyphen)||Down(EKeys::Subtract)||Down(EKeys::Gamepad_LeftShoulder))-float(Down(EKeys::Equals)||Down(EKeys::Gamepad_RightShoulder)));
    const float Rise=(float(Down(EKeys::Up))-float(Down(EKeys::Down))+PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY))*1.154f*T;
    const FIntPoint Size(Width,Height);
    if(Target<0&&Size==PhotoViewport&&DX==0&&DY==0&&Zoom==0&&Rise==0)return;
    PhotoViewport=Size;
    if(Target>=0)
    {
        Subject=Target;Sample.build(Fight);Orbit.open(Fight,Sample,Subject);
    }
    Orbit.change(DX,DY,Zoom,Rise);
    Orbit.apply(Sample);
    View(0);Atmosphere(0);
}
