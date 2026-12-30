#pragma once
#include "Duel.h"
namespace Oboro
{
// Column vectors in fixed artist coordinates. A local bone points down -Y.
struct P
{
    float x=0,y=0,z=0;
    P operator+(P a)const{return {x+a.x,y+a.y,z+a.z};}
    P operator-(P a)const{return {x-a.x,y-a.y,z-a.z};}
    P operator*(float v)const{return {x*v,y*v,z*v};}
    float dot(P a)const{return x*a.x+y*a.y+z*a.z;}
    P cross(P b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    float length()const{return sqrtf(dot(*this));}
    P norm()const{return (*this)*(1/maxf(.000001f,length()));}
};
inline P blend(P a,P b,float t){return a+(b-a)*sat(t);}
struct Axes
{
    P x,y,z;
    P operator*(P p)const{return x*p.x+y*p.y+z*p.z;}
    Axes operator*(Axes b)const{return {(*this)*b.x,(*this)*b.y,(*this)*b.z};}
    Axes inv()const{return {{x.x,y.x,z.x},{x.y,y.y,z.y},{x.z,y.z,z.z}};}
    static Axes rotate(float rx=0,float ry=0,float rz=0)
    {
        float a=sinf(rx),b=cosf(rx),c=sinf(ry),d=cosf(ry),e=sinf(rz),f=cosf(rz);
        return {{d*f+c*a*e,b*e,d*a*e-c*f},{c*a*f-d*e,b*f,c*e+d*a*f},{b*c,-a,b*d}};
    }
    static Axes interpolate(Axes a,Axes b,float t)
    {
        // Shortest-arc quaternion blend. Diagonal branches keep the axis
        // stable across pi when a wrist turns over into a reverse cut.
        struct Q {float x,y,z,w;};
        auto quat=[](Axes r)->Q
        {
            const float tr=r.x.x+r.y.y+r.z.z;
            if(tr>0)
            {
                const float d=2*sqrtf(1+tr);
                return {(r.y.z-r.z.y)/d,(r.z.x-r.x.z)/d,(r.x.y-r.y.x)/d,.25f*d};
            }
            if(r.x.x>r.y.y&&r.x.x>r.z.z)
            {
                const float d=2*sqrtf(1+r.x.x-r.y.y-r.z.z);
                return {.25f*d,(r.x.y+r.y.x)/d,(r.z.x+r.x.z)/d,(r.y.z-r.z.y)/d};
            }
            if(r.y.y>r.z.z)
            {
                const float d=2*sqrtf(1+r.y.y-r.x.x-r.z.z);
                return {(r.x.y+r.y.x)/d,.25f*d,(r.y.z+r.z.y)/d,(r.z.x-r.x.z)/d};
            }
            const float d=2*sqrtf(1+r.z.z-r.x.x-r.y.y);
            return {(r.z.x+r.x.z)/d,(r.y.z+r.z.y)/d,.25f*d,(r.x.y-r.y.x)/d};
        };
        Q u=quat(a),v=quat(b);
        const float s=u.x*v.x+u.y*v.y+u.z*v.z+u.w*v.w<0?-t:t;
        const float x=u.x*(1-t)+v.x*s,y=u.y*(1-t)+v.y*s;
        const float z=u.z*(1-t)+v.z*s,w=u.w*(1-t)+v.w*s;
        const float k=2/(x*x+y*y+z*z+w*w);
        return {{1-k*(y*y+z*z),k*(x*y+w*z),k*(x*z-w*y)},
                {k*(x*y-w*z),1-k*(x*x+z*z),k*(y*z+w*x)},
                {k*(x*z+w*y),k*(y*z-w*x),1-k*(x*x+y*y)}};
    }
    static Axes along(P vector,P side)
    {
        P up=vector.norm()*-1;
        if(up.cross(side).length()<.02f)side={0,0,1};
        P back=side.cross(up).norm();
        return {up.cross(back),up,back};
    }
};
struct Joint
{
    float x,y,z,rx,ry,rz;
    void set(P p,Axes t)
    {
        float cr=sqrtf(t.z.x*t.z.x+t.z.z*t.z.z);
        *this={p.x,p.y,p.z,atan2f(-t.z.y,cr),
            cr>.0001f?atan2f(t.z.x,t.z.z):atan2f(-t.x.z,t.x.x),
            cr>.0001f?atan2f(t.x.y,t.y.y):0};
    }
};
inline void twoBone(Joint& upper,Joint& lower,Joint* end,P pivot,P target,P pole,P side,
                    float a,float b,Axes tip)
{
    P delta=target-pivot;
    float length=minf(a+b-.0007f,maxf(.04f,delta.length()));
    float along=(a*a-b*b+length*length)/(2*length);
    float offset=sqrtf(maxf(0,a*a-along*along));
    P axis=delta.norm();
    P elbow=axis*along+(pole-axis*axis.dot(pole)).norm()*offset;
    Axes r=Axes::along(elbow,side),s=Axes::along(axis*length-elbow,side);
    upper.set(pivot,r);
    lower.set({0,-a,0},r.inv()*s);
    if(end)end->set({0,-b,0},s.inv()*tip);
}
}
