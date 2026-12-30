#pragma once

// Freestanding simulation. Units: metres, seconds, radians. Y is up, forward is -Z.
#if defined(OBORO_FREESTANDING)
extern "C" float sinf(float), cosf(float), atan2f(float,float);
inline float sqrtf(float f) { return __builtin_sqrtf(f); }
#else
#include <cmath>
#endif

namespace Oboro
{
constexpr float Pi = 3.14159265f;
inline float minf(float a,float b){return a<b?a:b;}
inline float maxf(float a,float b){return a>b?a:b;}
inline float sat(float x){return minf(1,maxf(0,x));}
inline float mix(float a,float b,float t){return a+(b-a)*sat(t);}
inline float ease(float x){x=sat(x);return x*x*(3-2*x);}
inline float angleDiff(float a, float b){return atan2f(sinf(b-a),cosf(b-a));}
struct V
{
    float x=0,z=0;
    V operator+(V b)const{return {x+b.x,z+b.z};}
    V operator-(V b)const{return {x-b.x,z-b.z};}
    V operator*(float b)const{return {x*b,z*b};}
    float length()const{return sqrtf(x*x+z*z);}
    V unit()const{return *this*(1/maxf(.0001f,length()));}
    V right()const{return {-z,x};}
    float dot(V other)const{return x*other.x+z*other.z;}
    float angle()const{return atan2f(x,-z);}
};
inline V dir(float angle){return {sinf(angle),-cosf(angle)};}
}
