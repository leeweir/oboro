#pragma once
#include "Pose.h"

// Native and offline playback share one solver. All motion is cosmetic:
// this file only reads a Match and never advances its clock or RNG.
namespace Oboro::Ward
{
enum class Kind { Sakuya, Akaki, Tengu, Raijin };
#include "GuardianBind.inl"

inline float limit(float a,float lo,float hi){return maxf(lo,minf(hi,a));}
inline P trim(P a,float d){return a*minf(1,d/maxf(.00001f,a.length()));}
inline Axes rotation(const Joint& j){return Axes::rotate(j.rx,j.ry,j.rz);}
inline P xyz(const Joint& j){return {j.x,j.y,j.z};}
inline Axes basis(P x,P y)
{
    x=x.norm();
    P z=x.cross(y);
    if(z.length()<.0001f)z=x.cross(x.y*x.y<.6f?P{0,1,0}:P{0,0,1});
    z=z.norm();
    return {x,z.cross(x),z};
}
inline Axes swing(P from,P to)
{
    P a=from.norm(),b=to.norm(),h=a+b;
    if(h.dot(h)<.00001f)
    {
        P n=basis(a,{0,1,0}).z;
        return basis(b,n.cross(b))*basis(a,n.cross(a)).inv();
    }
    h=h.norm();
    auto turn=[a,h](P u)
    {
        // Two reflections: the shortest rotation from a to b.
        u=u-a*(2*a.dot(u));
        return u-h*(2*h.dot(u));
    };
    return {turn({1,0,0}),turn({0,1,0}),turn({0,0,1})};
}
inline Kind opponent(int id)
{
    return id==Oboro::Tengu?Kind::Tengu:id==Oboro::Raijin?Kind::Raijin:Kind::Akaki;
}
struct Transform
{
    P p;
    Axes q=Axes::rotate();
    float scale=1;
    P apply(P d)const{return p+q*(d*scale);}
};
struct Support {float height[15];};
struct Rig
{
    Kind kind=Kind::Sakuya;
    int count=0,order[PinCount]{},parent[PinCount]{};
    const char* names[PinCount]{};
    P ref[PinCount]{};
    Support soles[2]{};
    float footYaw[2]{};
    void add(int id,const char* label,int base,P position)
    {
        names[id]=label;parent[id]=base;ref[id]=position;
        order[count++]=id;
    }
    void sole(int side,float yaw,Support data){footYaw[side]=yaw;soles[side]=data;}
    void init(Kind type){count=0;kind=type;layout(type,*this);}
    float ground(int side,float pitch)const
    {
        const float u=limit(8+10*pitch,0,13.9999f);
        const int i=int(u);
        return mix(soles[side].height[i],soles[side].height[i+1],u-i);
    }
};
struct Breeze
{
    // Elastic follow-through in character space. The cape lags the knot,
    // the tips of the hair lag the roots. Hit stop and photography freeze it.
    float last=-1,yaw=0;
    P at,signal[5]{},rate[5]{};
    void reset(){*this=Breeze{};}
    // A hit, parry or dash kicks the spring directly without moving the body.
    void gust(const P& dir,float power)
    {
        for(int k=0;k<5;++k)rate[k]=rate[k]+dir*(power*(1.f-.12f*k));
    }
    void step(const Joint& origin,float clock)
    {
        const float dt=clock-last;
        const P now=xyz(origin);
        const P travel=now-at;
        const float turn=angleDiff(yaw,origin.ry);
        if(last<0||dt<0||dt>.21f||travel.length()>1.7f)reset();
        else if(dt>.00001f)
        {
            const P v=Axes::rotate(0,-origin.ry)*travel*(1/dt);
            const P goal={limit(-.169f*v.x+.077f*turn/dt,-1.41f,1.41f),
                          limit(-.164f*v.y,-1.2f,1.2f),limit(-.137f*v.z,-.61f,1.21f)};
            float remain=dt;
            while(remain>.000001f)
            {
                const float h=minf(remain,.00833f);remain-=h;
                for(int k=0;k<5;++k)
                {
                    const P target=k?blend(goal,signal[k-1],.763f):goal;
                    const float w=27-2.63f*k;
                    rate[k]=rate[k]+((target-signal[k])*(w*w)-rate[k]*(1.53f*w))*h;
                    signal[k]=trim(signal[k]+rate[k]*h,2.01f);
                }
            }
        }
        last=clock;yaw=origin.ry;at=now;
    }
};
struct Motion
{
    Rig rig;
    Breeze air;
    Transform pose[PinCount]{};
    Transform fk[BoneCount]{};
    Transform world;
    void init(Kind type){rig.init(type);air.reset();}
    P point(int k)const{return world.apply(pose[k].p);}
    void follow(int k,int base,Axes turn,float scale=1)
    {
        pose[k]={pose[base].apply(rig.ref[k]-rig.ref[base]),turn,scale};
    }
    void rigid(int k,int base){follow(k,base,pose[base].q,pose[base].scale);}
    void chain(int k,Axes rotation){follow(k,rig.parent[k],rotation);}
    void legacy(const Joint* j)
    {
        // The authored anticipation, pole timing and recovery curves still
        // come from Pose. Retarget only the constraints to the new anatomy.
        fk[Root]={};world={{j[Root].x,0,j[Root].z},Axes::rotate(0,j[Root].ry)};
        for(int i=1;i<BoneCount;++i)
        {
            const Transform& f=fk[Parent[i]];
            fk[i]={f.apply(xyz(j[i])),f.q*rotation(j[i])};
        }
    }
    P reach(int a,int b,int c,P origin,P target)const
    {
        const float upper=(rig.ref[b]-rig.ref[a]).length(),lower=(rig.ref[c]-rig.ref[b]).length();
        const float shortest=maxf(upper-lower,lower-upper)+.025f;
        const P delta=target-origin;
        if(delta.length()<shortest)return origin+(delta.length()<.0001f?P{0,-1,0}:delta.norm())*shortest;
        return origin+trim(delta,upper+lower-.0012f);
    }
    void limb(int a,int b,int c,P start,P end,P pole,Axes finish,Axes prior,float dt=-1)
    {
        const P u=rig.ref[b]-rig.ref[a],v=rig.ref[c]-rig.ref[b];
        const P offset=end-start;
        const float d=maxf(.001f,offset.length()),axis=(u.dot(u)-v.dot(v)+d*d)/(2*d);
        const P dir=offset*(1/d);
        P side=pole-dir*dir.dot(pole);
        if(side.length()<.001f)side=basis(dir,{0,1,0}).y;
        if(dt>=0&&dt<.18f)
        {
            const P last=pose[c].p-pose[a].p;
            const P hinge=pose[b].p-pose[a].p;
            const P normal=last.norm();
            const P old=hinge-normal*hinge.dot(normal);
            if(old.length()>.0001f)
            {
                const P hold=swing(normal,dir)*old.norm();
                const float theta=atan2f(dir.dot(hold.cross(side)),hold.dot(side));
                const float step=limit(theta,-13.f*dt,13.f*dt);
                side=hold*cosf(step)+dir.cross(hold)*sinf(step);
            }
        }
        const P mid=start+dir*axis+side.norm()*sqrtf(maxf(0,u.dot(u)-axis*axis));
        pose[a]={start,swing(prior*u,mid-start)*prior};
        pose[b]={mid,swing(prior*v,end-mid)*prior};
        pose[c]={end,finish};
    }
    void body(const Joint* j,bool echo)
    {
        const auto type=rig.kind;const bool hero=type==Kind::Sakuya;
        const bool titan=type==Kind::Raijin;
        const float scale=hero?1.f:1.17f;
        const auto& chest=j[Body];
        const Axes hip=Axes::rotate(j[Belt].rx*.68f,j[Belt].ry*.67f,j[Belt].rz);
        const Axes trunk=Axes::rotate(chest.rx*(titan?.79f:.947f),chest.ry*.929f,chest.rz*.916f);
        const float rootY=j[Root].y;
        const P shift=xyz(chest)*scale;
        P pivot=rig.ref[Hips]+P{shift.x*.57f,scale*(rootY-.864f),shift.z*.51f};
        P feet[2],start[2];Axes shoes[2];
        for(int i=0;i<2;++i)
        {
            const int a=i?Hip_L:Hip_R,b=i?Knee_L:Knee_R,c=i?Ankle_L:Ankle_R;
            const auto& source=fk[i?LFoot:RFoot];
            const float pitch=limit(atan2f(-source.q.z.y,sqrtf(source.q.z.x*source.q.z.x+source.q.z.z*source.q.z.z)),-.8f,.599f);
            const float yaw=atan2f(source.q.z.x,source.q.z.z);
            shoes[i]=Axes::rotate(pitch,yaw)*Axes::rotate(0,-rig.footYaw[i]);
            start[i]=hip*(rig.ref[a]-rig.ref[Hips]);
            const float toe=rig.ground(i,pitch);
            const float altitude=rootY+source.p.y-.092f;
            feet[i]={source.p.x*scale+(titan?(i?-.151f:.151f):0),toe+scale*(echo?altitude:maxf(0,altitude)),source.p.z*scale};
            const float length=(rig.ref[b]-rig.ref[a]).length()+(rig.ref[c]-rig.ref[b]).length()-.004f;
            const P d=feet[i]-pivot-start[i];
            const float maxRise=sqrtf(maxf(.074f,length*length-d.x*d.x-d.z*d.z));
            pivot.y=minf(pivot.y,feet[i].y+maxRise-start[i].y);
        }
        pose[Origin]={};
        pose[Hips]={pivot,hip};
        for(int i=0;i<2;++i)
        {
            const int a=i?Hip_L:Hip_R,b=i?Knee_L:Knee_R,c=i?Ankle_L:Ankle_R;
            const float side=i?-1.f:1.f;
            limb(a,b,c,pivot+start[i],feet[i],{side*(titan?.63f:.42f),.12f,-1},shoes[i],hip);
        }
        pose[Trunk]={pivot+trunk*(rig.ref[Trunk]-rig.ref[Hips])+shift*.47f,trunk};
        const auto& head=j[Head];
        follow(Skull,Trunk,trunk*Axes::rotate(head.rx*(hero?.74f:1.f)+(hero?.101f:.021f),
            head.ry*.963f,head.rz*.86f));
    }
    Axes gripRotation(int k,Axes aim,float roll)const
    {
        const P& pin=rig.ref[k];
        const P x=rig.ref[k+1]-pin,y=rig.ref[k+3]-pin;
        return aim*Axes::rotate(roll)*basis(x,y).inv();
    }
    static Axes lift(Axes frame,float slope)
    {
        if(frame.x.y>=slope)return frame;
        P flat={frame.x.x,0,frame.x.z};
        if(flat.length()<.001f)flat={0,0,-1};
        slope=limit(slope,-.975f,.881f);
        const P up=flat.norm()*sqrtf(maxf(0,1-slope*slope))+P{0,slope,0};
        return swing(frame.x,up)*frame;
    }
    void arms(const Match& match,float reveal,bool echo)
    {
        const Kind who=rig.kind;
        const bool hero=who==Kind::Sakuya,pair=who==Kind::Akaki,titan=who==Kind::Raijin;
        const auto& fighter=hero?match.you:match.oni;
        const float dt=air.last<0?-1.f:match.clock-air.last;
        const float u=fighter.progress();
        const float strike=fighter.act==Windup?ease(u/.64f):fighter.act==Cleave?1-ease((u-.58f)/.42f):
            fighter.act==Ascend||fighter.act==Invoke?1.f:fighter.act==Recover?.25f*(1-u):0;
        const float active=echo?1.f:strike;
        const float scale=hero?1.f:titan?1.49f:1.126f;
        const P center=pose[Hips].p;
        const auto& body=pose[Trunk];
        P socket[2]={body.apply(rig.ref[Shoulder_R]-rig.ref[Trunk]),
                     body.apply(rig.ref[Shoulder_L]-rig.ref[Trunk])};
        P g[2]={center+fk[Katana].p*scale,center+fk[Palm].p*scale};
        Axes right=fk[Katana].q,left=fk[Palm].q;
        if(hero)
        {
            // During noto and battō the thumb leads the saya. Shift only
            // while clearing the lip; the sword's tang stays in the fist.
            const float free=ease(reveal);
            g[0]=g[0]+P{.012f,-.014f,-.147f}*free;
            const auto& sheath=fk[Saya];
            const float seated=match.cinematic?1-ease((match.clock-1.064f)/.269f):
                match.result>0?ease((match.endTime-.824f)/.908f):0;
            const float draw=1-ease(reveal/.374f);
            if(fighter.act==Prepare||fighter.act==Iaido||fighter.act==LastCut)
            {
                right=Axes::interpolate(right,Axes::rotate(0,-1.856f,-.211f),draw);
                g[0]=blend(g[0],center+P{-.104f,.129f,-.351f},draw);
            }
            const P sliding=center+P{-.086f+.493f*reveal,.103f+.223f*free,-.347f-.137f*reveal};
            g[0]=blend(g[0],sliding,seated);
            const P belt=center+sheath.p+P{-.048f,0,.012f};
            const P mouth=blend(blend(g[0]+right.x*.089f,belt,free),
                g[0]+right.x*(.089f+.788f*reveal),seated);
            const Axes shaft=Axes::interpolate(right,sheath.q,free);
            left={shaft.x*(-1),shaft.y*(-1),shaft.z};
            g[1]=mouth+shaft.x*.091f;
        }
        else if(pair)
        {
            // Pull both hands towards the centreline. A single transform
            // drives the sword and both fists, including the cutting arc.
            const P guard=center+P{.076f,.082f,-.514f+.031f*sinf(match.clock*2.17f)};
            g[0]=blend(guard,g[0]+P{-.051f,-.012f,-.096f},.88f*active+.12f);
            const float span=(rig.ref[Tip_R]-rig.ref[Grip_R]).length();
            if(!echo)right=lift(right,(.049f-g[0].y)/span);
        }
        else if(titan)
        {
            g[0]=g[0]+P{.142f,-.054f,-.104f}*(1-.66f*active);
            g[1]=g[1]+P{-.213f,-.358f,-.034f}*(1-.57f*active);
            const float q=(1-active)*(.55f+.45f*sinf(match.clock*1.738f));
            left=left*Axes::rotate(0,.237f,-.731f+.183f*q);
            right=lift(right,(.121f-g[0].y)/.753f);
            left=lift(left,(.121f-g[1].y)/.753f);
        }
        else
        {
            // A full polearm also has a 96 cm rear ferrule.
            g[0]=g[0]+P{.071f,.016f,-.101f};
            g[1]=g[1]+P{.082f,.128f,-.062f};
            right=lift(right,(.127f-g[0].y)/1.431f);
            left=left*Axes::rotate(.12f,.14f,.636f);
        }
        if(pair&&!echo&&fighter.act==Fallen)
        {
            const float drop=ease(u);
            g[0]=blend(g[0],(socket[0]+socket[1])*.5f+P{.094f,-.189f,-.231f},drop);
            right=lift(right,(.08f-g[0].y)/1.573f);
        }
        Axes q[2]={gripRotation(Grip_R,right,titan?-.167f:pair?.044f:-.131f),
                   gripRotation(Grip_L,left,hero?.087f:titan?.153f:-.206f)};
        if(pair)q[1]=q[0];
        // Limit abrupt grip travel on entry or a cancelled attack.
        // Follow root motion freely and constrain only the arm's local reach.
        if(dt>=0&&dt<.18f)
        {
            const float rate=titan?12.1f:pair?11.7f:9.62f;
            for(int i=0;i<(pair?1:2);++i)
            {
                const P previous=pose[i?Grip_L:Grip_R].p;
                g[i]=previous+trim(g[i]-previous,dt*rate);
            }
        }
        const P delta=q[0]*(rig.ref[Grip_L]-rig.ref[Grip_R]);
        if(pair)g[1]=g[0]+delta;
        Axes palms[2];
        P shift[2],poles[2];
        for(int i=0;i<2;++i)
        {
            const int grip=i?Grip_L:Grip_R,elbow=i?Elbow_L:Elbow_R,wrist=i?Wrist_L:Wrist_R;
            const float sign=i?-1.f:1.f;
            const P pole=body.q*P{sign*(titan?.75f:.89f),titan?-.389f:-.746f,.672f};
            // The palms can roll around the cylindrical tsuka without
            // rolling the cutting edge or shifting either contact point.
            const P axis=q[i]*(rig.ref[grip+1]-rig.ref[grip]).norm();
            const P heel=q[i]*(rig.ref[grip]-rig.ref[wrist]);
            const P flex=q[i]*(rig.ref[wrist]-rig.ref[elbow]).norm();
            const P original=heel.norm()*.59f+flex*.41f;
            const P desired=g[i]-socket[i]-pole*(titan?.27f:.194f)+original*.085f;
            const Axes roll=basis(axis,desired)*basis(axis,original).inv();
            palms[i]=roll*q[i];
            // Near collinearity the projected elbow direction has no
            // unique angle. Parallel transport the old palm and bound its
            // angular velocity about the tang, even across +/- pi.
            if(dt>=0&&dt<.18f)
            {
                const P local=(rig.ref[grip+1]-rig.ref[grip]).norm();
                const P spoke=(rig.ref[grip+3]-rig.ref[grip]).norm();
                const Axes was=pose[wrist].q;
                const Axes carrier=swing(was*local,axis)*was;
                const P before=carrier*spoke,after=palms[i]*spoke;
                const float spin=atan2f(axis.dot(before.cross(after)),before.dot(after));
                const float turn=limit(spin,-12.f*dt,12.f*dt);
                palms[i]=basis(axis,before)*Axes::rotate(turn)*basis(local,spoke).inv();
            }
            shift[i]=palms[i]*(rig.ref[wrist]-rig.ref[grip]);
            const P palm=palms[i]*(rig.ref[wrist]-rig.ref[elbow]).norm();
            poles[i]=pole*.431f-palm*.973f;
        }
        // Project the common grip onto the intersection of both reach
        // spheres. Never clamp the wrists independently on a two-hand cut.
        const float lock=hero?1-ease(reveal/.386f):0;
        if(hero)g[1]=blend(g[1],g[0]+right.x*.089f+left.x*(-.091f),lock);
        for(int iteration=0;iteration<(pair||lock>0?10:1);++iteration)
            for(int i=0;i<2;++i)
            {
                const int a=i?Shoulder_L:Shoulder_R,b=i?Elbow_L:Elbow_R,c=i?Wrist_L:Wrist_R;
                const P goal=g[i]+shift[i];
                const P adjust=reach(a,b,c,socket[i],goal)-goal;
                g[i]=g[i]+adjust;
                if(pair||lock>0)g[1-i]=g[1-i]+adjust*(pair?1.f:lock);
            }
        for(int i=0;i<2;++i)
        {
            const int a=i?Shoulder_L:Shoulder_R,b=i?Elbow_L:Elbow_R,c=i?Wrist_L:Wrist_R;
            const int grip=i?Grip_L:Grip_R,plate=i?Sode_L:Sode_R;
            limb(a,b,c,socket[i],g[i]+shift[i],poles[i],palms[i],body.q,dt);
            follow(plate,a,Axes::interpolate(body.q,pose[a].q,.537f));
            pose[grip]={g[i],q[i]};
            rigid(grip+1,grip);
            if(!i&&hero)pose[Edge_R].scale=maxf(.00018f,reveal);
            rigid(grip+2,grip+1);
            rigid(grip+3,grip);
        }
    }
    void garments(float t,float parry=0)
    {
        const auto& chest=pose[Trunk];
        const auto& head=pose[Skull];
        const auto kind=rig.kind;
        const bool giant=kind==Kind::Raijin;
        const float breath=sinf(t*2.17f);
        const float shock=parry*sinf(t*17.3f);
        for(int i=0;i<3;++i)
        {
            const int start=Lock0_0+4*i;
            for(int k=0;k<4;++k)
            {
                const float u=k/3.f;
                const P v=air.signal[k];
                float ripple=.072f*sinf(t*4.96f+i*2.19f-u*2.87f)+.033f*sinf(t*7.32f-u*4.069f)
                    +.115f*parry*sinf(t*18.1f+i*2.1f-u*7.4f);
                const float dir=giant?1.f:-1.f;
                const Axes drift=Axes::rotate(dir*(.061f+.23f*v.z+ripple)*u,
                    u*(-.107f*v.x+.035f*breath),u*(ripple-dir*.286f*v.x));
                chain(start+k,Axes::interpolate(head.q,chest.q,.371f*u)*drift);
            }
        }
        for(int i=0;i<5;++i)
        {
            const float u=i*.25f;
            const P v=air.signal[i];
            const Axes sway=Axes::rotate(u*(.082f+.058f*breath-.17f*v.z+.09f*shock),
                -.1f*v.x*u,u*(.17f*v.x+.051f*sinf(t*4.3f-u)+.14f*shock));
            chain(Knot0+i,Axes::interpolate(pose[Hips].q,Axes::rotate(),.69f*u)*sway);
            pose[Knot0+i].p.y=maxf(.112f,pose[Knot0+i].p.y);
        }
        if(kind==Kind::Sakuya||giant)
        {
            const Axes frame=pose[rig.parent[Stream0]].q;
            for(int i=0;i<7;++i)
            {
                const float u=i/6.f;
                const P v=air.signal[i*4/6];
                const float wave=sinf(4.84f*t-u*5.18f);
                chain(Stream0+i,Axes::interpolate(frame,Axes::rotate(),.8f*u)*
                    Axes::rotate(.187f*u*wave,(giant?1.f:-1.f)*(.114f+.181f*wave+.23f*v.z)*u,
                                 u*(.136f*cosf(t*3.62f-u*6.76f)+.112f*v.y+.121f*v.x)));
                pose[Stream0+i].p.y=maxf(.121f,pose[Stream0+i].p.y);
            }
        }
        if(kind==Kind::Sakuya||kind==Kind::Akaki)
        {
            const bool train=kind==Kind::Akaki;
            const float floorY=train?.177f:.127f;
            // Five ribs share a pressure front but flutter independently at
            // the free hem. Resolve stone and the rear knee in world height.
            for(int panel=0;panel<5;++panel)
            {
                const float s=(panel-2)*.5f;
                const int first=Train0_0+panel*6;
                const float aft=maxf(pose[Ankle_L].p.z,pose[Ankle_R].p.z);
                for(int j=0;j<6;++j)
                {
                    const float u=j*.2f;
                    const P v=air.signal[j?j-1:0];
                    const float wave=sinf(3.87f*t-4.73f*u+1.693f*s)+.36f*sinf(7.81f*t+3.53f*s-3.14f*u);
                    const float lag=.072f+.114f*v.z+.176f*maxf(0,aft)+.065f*wave;
                    const Axes turn=Axes::interpolate(chest.q,Axes::rotate(),ease(u*1.51f)*.886f);
                    const int k=first+j;
                    chain(k,turn*Axes::rotate(-u*(lag+.102f*u),u*(.061f*s+.083f*v.x),
                                              u*(.176f*v.x+.057f*wave)));
                    auto& p=pose[k].p;
                    const float push=maxf(0,floorY-p.y);
                    p.y+=push;p.z+=push*.737f;
                    const float gust=sinf(t*1.761f-1.413f*u+s*.421f);
                    const float drift=(train?.091f:.155f)+.097f*gust+.133f*v.x;
                    p.x+=u*u*(-drift+s*(train?.023f:.069f));
                    p.y+=u*u*((.079f+.076f*gust)*(.541f-.461f*s)+.059f*maxf(0,v.z));
                    const float back=pose[Hips].p.z+.171f+(.114f+maxf(0,aft)*.533f)*u;
                    p.z+=maxf(0,back-p.z)*ease(u*2.41f)*(.97f-.53f*s*s);
                }
            }
        }
    }
    void wings(const Match& m)
    {
        const float t=m.clock,u=m.oni.progress();
        const float cast=m.oni.act==Invoke?ease(u/.251f)*(1-ease((u-.78f)/.22f)):0;
        const float wind=m.oni.act==Windup?ease(u):m.oni.act==Cleave?1-ease(u):0;
        const float strike=m.oni.act==Cleave?sinf(Pi*u):0;
        const float shock=m.parryFX*.42f;
        const Axes rack=Axes::interpolate(Axes::rotate(),pose[Trunk].q,.396f);
        for(int j=0;j<4;++j)
        {
            const float side=j%2?-1.f:1.f,phase=j>=2?1.23f:0;
            const int pin=Plume0_0+j*5;
            for(int i=0;i<5;++i)
            {
                const P v=air.signal[i];
                const float lag=i*.25f;
                const float wave=sinf(t*2.357f-.949f*lag+phase+side*.178f);
                const float down=sinf(11.6f*u-1.67f*lag+phase*.37f)*cast;
                const float sweep=.187f+.191f*lag-.256f*cast-.167f*wind+.316f*strike+.068f*wave+.119f*v.z
                    +.14f*shock*sinf(t*21.3f-lag*3.1f);
                const float flap=(j>=2?.076f:0)+.083f*wave+.322f*down+.228f*wind-.151f*strike
                    +.195f*shock*sinf(t*23.7f-lag*4.3f+phase);
                const int k=pin+i;
                chain(k,rack*Axes::rotate(.076f*down,-side*sweep,side*flap));
                pose[k].p.y=maxf(.291f,pose[k].p.y);
            }
        }
    }
    void thunder(const Match& m)
    {
        const float t=m.clock;
        const float charge=m.oni.act==Invoke?m.oni.progress():0;
        const float kick=1-ease(m.burstAge/.421f);
        const float yaw=.037f*sinf(t*1.951f)+.094f*kick;
        const Axes rack=Axes::interpolate(Axes::rotate(),pose[Trunk].q,.299f);
        const Axes roll=rack*Axes::rotate(.078f*kick,yaw,.088f*sinf(t*1.224f)+.189f*charge);
        pose[Nimbus]={pose[Hips].p+rack*(rig.ref[Nimbus]-rig.ref[Hips])+P{0,.041f*sinf(t*2.42f),.081f*kick},roll};
        for(int j=0;j<7;++j)
        {
            const float delay=(j>3?j-3:3-j)*.033f;
            const float pulse=maxf(0,m.burstAge-delay);
            const float thump=sinf(pulse*46.f)*(1-ease(pulse/.51f));
            const float r=.037f*sinf(t*4.23f+j*2.84f)+.095f*thump;
            follow(Drum0+j,Nimbus,roll*Axes::rotate(r,-r*.72f));
            pose[Drum0+j].p.z+=thump*.059f;
        }
    }
    void vows(const Match& m,float halo)
    {
        const float t=m.clock;
        const Axes rack=Axes::interpolate(Axes::rotate(),pose[Trunk].q,.259f);
        const Axes turn=rack*Axes::rotate(.023f*sinf(t*2.17f),.044f*sinf(t*1.37f),.064f*sinf(t*2.34f));
        const float scale=maxf(.00013f,halo);
        pose[Nimbus]={pose[Hips].p+rack*(rig.ref[Nimbus]-rig.ref[Hips])+P{0,.019f*sinf(t*2.716f),0},turn,scale};
        for(int j=0;j<4;++j)
        {
            const int arm=j^1,base=Vow0+3*j;
            const int pin=HighLeft+3*arm;
            const float s=j%2?-1.f:1.f,top=j<2?1.f:-1.f;
            const float size=maxf(.00013f,scale*m.armSize(arm));
            const bool severed=m.lastArm==arm&&m.severAge<.588f;
            const float wave=sinf(t*2.75f+j*1.684f);
            float lunge=0;
            if(m.activeArm()==arm)
                lunge=m.oni.act==Windup?.427f*ease(m.oni.progress()):
                    m.oni.act==Cleave?.427f+.57f*sinf(Pi*m.oni.progress()):0;
            const float fold=(1-halo)*.92f;
            const Axes upper=turn*Axes::rotate(-.058f*wave,s*(.134f*wave+.843f*lunge-fold),
                s*top*(.121f*wave+.092f-.119f*lunge));
            const Axes lower=upper*Axes::rotate(.128f*wave,s*(.093f+.139f*lunge),s*.126f*wave);
            follow(base,Nimbus,upper,size);
            if(severed)
            {
                const P nominal={s*.129f,j<2?.172f:-.063f,.066f};
                pose[base].p=pose[base].p+(fk[pin].p-fk[Aureole].apply(nominal))*1.17f;
            }
            follow(base+1,base,lower,size);
            const Axes weapon=lower*Axes::rotate(.153f*wave+.246f*lunge,s*(.07f*wave+.173f*lunge),
                -.108f*wave-s*top*.41f*lunge+(severed?s*m.severAge*6.71f:0));
            follow(base+2,base+1,weapon,size);
        }
    }
    void solve(const Joint* j,const Match& match,float reveal,float halo,bool echo=false)
    {
        legacy(j);
        body(j,echo);
        arms(match,reveal,echo);
        air.step(j[Root],match.clock);
        if(!echo)
        {
            const bool hero=rig.kind==Kind::Sakuya;
            const V delta=hero?match.you.p-match.oni.p:match.oni.p-match.you.p;
            const P back=delta.length()>.001f?P{delta.x,0,delta.z}.norm():P{0,0,-1};
            if(hero)
            {
                if(match.cues&Parry)air.gust(back*.6f+P{0,.55f,0},2.6f);
                else if(match.cues&(Hurt|Hit))air.gust(back,1.45f);
                if(match.you.act==Dash)
                    air.gust(P{match.you.momentum.x,0,match.you.momentum.z}.norm(),1.55f);
                if(match.you.act==Art)air.gust(P{dir(match.you.facing).x,0,dir(match.you.facing).z},.55f*sinf(Pi*match.you.progress()));
            }
            else
            {
                if(match.cues&Hurt)air.gust(back,1.6f);
                if(match.cues&Enrage)air.gust(back,2.2f);
                if(match.oni.act==Cleave)
                    air.gust(P{dir(match.oni.facing).x,0,dir(match.oni.facing).z},.62f*sinf(Pi*match.oni.progress()));
            }
        }
        garments(match.clock,match.parryFX);
        if(rig.kind==Kind::Akaki)vows(match,echo?0:halo);
        if(rig.kind==Kind::Tengu)wings(match);
        if(rig.kind==Kind::Raijin)thunder(match);
    }
    Frame::Edge blade()const
    {
        if(rig.kind==Kind::Raijin)return {point(Grip_R),point(Tip_R)};
        return {point(Edge_R),point(Tip_R)};
    }
};
}
