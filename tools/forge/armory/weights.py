"""Smooth fields are evaluated at each point of every contiguous layer.
The lining, embroidered cranes and metal thread therefore follow the same
drape even though the pieces have independent topology.
"""
from rig import *


def skin(rig,p,parts):
    ix=np.zeros((len(p),4),'i');w=np.zeros_like(ix,dtype='f')
    idx=rig.index;P=rig.pos;role=rig.role
    def line(q,a,b):
        r=(b-a)
        return ((q-a)@r)/max(1e-6,r@r)
    for c,n,g,path,start,stop,_ in parts:
        q=p[start:stop]
        x,y,z=q.T
        ids=ix[start:stop];mix=w[start:stop]
        def solid(k):
            ids[:,0]=idx[k];mix[:,0]=1
        def layer(a,b,t):
            ids[:,:2]=[idx[a],idx[b]]
            mix[:,0]=1-t;mix[:,1]=t
        def track(k,count,t):
            h=clip(t)*(count-1);i=np.minimum(h.astype(int),count-2);f=h-i
            ids[:,0]=idx[k+'0']+i;ids[:,1]=ids[:,0]+1
            mix[:,0]=1-f;mix[:,1]=f
        s=-1 if '.R' in g else 1 if '.L' in g else int(1 if x.mean()>0 else -1)
        sk=side(s);parents=' '.join(path)
        if c<3:
            solid('Skull')
        elif c==3:
            # Temple locks and crest. Keep brows, stubble and the wrapped cord rigid.
            delta=q-P['Skull']
            if role=='Raijin' and not g.startswith('3.1'):solid('Skull')
            elif role=='Sakuya' and g.startswith(('3.1','3.2')):solid('Skull')
            else:
                center=(role=='Akaki' and g.startswith('3.2') or role=='Tengu' and not g.startswith('3.1') or
                        role=='Sakuya' and g.startswith('3.3') or role=='Raijin' and abs(x.mean())<88)
                u=1 if center else (2 if s>0 else 0)
                d=norm(delta*[1,.87,1])
                if role=='Raijin':t=(delta[:,2]+.46*delta[:,1]-58)/272
                elif role=='Tengu' and center:t=(d-141)/635
                elif center:t=(d-127)/(414 if role=='Akaki' else 209)
                else:t=(-delta[:,2]-36)/329
                track('Lock'+str(u)+'_',4,t)
        elif c==4 and g.startswith('4.0') and role=='Raijin':
            # The jade skin and its gilded seams form a single continuous bust.
            # Use two smooth deltoid lobes then project onto each elbow bisector.
            ids[:,0]=idx['Trunk'];mix[:,0]=1
            for i in (-1,1):
                h=side(i)
                a,b,d=[P[k+h] for k in ('Shoulder','Elbow','Wrist')]
                u=ease(x*i,271,459)*ease(z,1197,1532)
                v=ease((q-b)@unit(unit(d-b)+unit(b-a)),-101,122)
                ids[u>0,1:3]=[idx['Shoulder'+h],idx['Elbow'+h]]
                mix[:,0]-=u
                mix[:,1]+=u*(1-v);mix[:,2]+=u*v
        elif c==4 and '片袖' in g:solid('Sode_L')
        elif c==4 and '羽披' in g:solid('Sode'+sk)
        elif c==4 and '风带' in g:track('Stream',7,(x-77)/1012)
        elif c==4:layer('Hips','Trunk',ease(z,WAIST[role]-137,WAIST[role]+169))
        elif c==5:
            upper='Shoulder'+sk;lower='Elbow'+sk;hand='Wrist'+sk
            if 'Grip.' in parents:
                # Flex the heel of the palm into the cuff, leaving the
                # distal fingers locked to the cylindrical hand grip.
                start_hand=P[hand];axis=P['Grip'+sk]-start_hand
                radius=norm(axis)
                d=norm(q-start_hand)
                h=ease(d,.21*radius,.72*radius)
                layer(lower,hand,h)
            elif '大袖' in g:solid('Sode'+sk)
            elif 'Kote' in parents or '金籠手' in parents or n.startswith(('Lining','Kote')):solid(lower)
            else:
                a,b,d=P[upper],P[lower],P[hand]
                t=ease(line(q,a,b),-.19,.44)
                h=ease((q-b)@unit(unit(b-a)+unit(d-b)),-68,84)
                ids[:,:3]=[idx['Trunk'],idx[upper],idx[lower]]
                mix[:,0]=1-t;mix[:,1]=t*(1-h);mix[:,2]=t*h
        elif c==6:
            if '裂帛' in g:track('Stream',7,(-x-333)/914)
            else:
                drop={'Sakuya':381,'Akaki':217,'Tengu':341,'Raijin':851}[role]
                track('Knot',5,(WAIST[role]-z-67)/drop)
        elif c==7:
            if g.startswith('07'):solid('Hips')
            elif '草摺' in g or '裙幅' in g:
                # The split skirt opens around both leading legs.
                t=ease(z,WAIST[role]-72,HIPS[role][2]-258)
                h=ease(x,-130,130)
                ids[:,:3]=[idx['Hips'],idx['Hip_R'],idx['Hip_L']]
                mix[:,0]=1-t;mix[:,1]=t*(1-h);mix[:,2]=t*h
            elif (n.startswith(('Tabi','Toe post','Kutsu','Sole','Geta','Hanao','Waraji','Instep','Lightning / instep','Thunder / nail')) or
                  any(k in parents for k in ('Geta.','Kutsu.','脚絆 / Waraji','Raijin / waraji'))):
                solid('Ankle'+sk)
            else:
                a,b,d=P['Hip'+sk],P['Knee'+sk],P['Ankle'+sk]
                t=ease(z,a[2]+36,a[2]-150)
                h=ease(z,b[2]+82,b[2]-95)
                f=ease(z,d[2]+54,d[2]-24)
                ids[:]=[idx['Hips'],idx['Hip'+sk],idx['Knee'+sk],idx['Ankle'+sk]]
                mix[:,0]=1-t;mix[:,1]=t*(1-h);mix[:,2]=t*h*(1-f);mix[:,3]=t*h*f
        elif c==8:
            if role=='Sakuya' or '千切' in g:
                top,bot,width,tw=(1428,470,298,186) if role=='Sakuya' else (1581,113,586,256)
                h=clip((top-z)/(top-bot))
                u=clip(.5+.5*x/(tw*(1-h)+width*h))*4
                i=np.minimum(u.astype('i'),3);f=u-i
                v=h*5;j=np.minimum(v.astype('i'),4);k=v-j
                ids[:,0]=idx['Train0_0']+6*i+j;ids[:,1]=ids[:,0]+6
                ids[:,2:4]=ids[:,0:2]+1
                mix[:,0]=(1-f)*(1-k);mix[:,1]=f*(1-k)
                mix[:,2]=(1-f)*k;mix[:,3]=f*k
            elif role=='Tengu':
                low='下翼' in g
                j=(2 if low else 0)+int(s>0)
                # Wing membrane flexes smoothly through the wrist and primaries.
                track('Plume'+str(j)+'_',5,(abs(x)-159)/(1027 if low else 1637))
            elif role=='Raijin' and '8.2' in g:
                drum=re.search(r'Miya daiko (\d+)',parents)
                if drum:solid('Drum'+str(int(drum.group(1))-1))
                else:solid('Nimbus')
            else:solid('Nimbus')
        elif c==9:
            j=extra(g)
            if j>=0:
                h=str(j);a,b,d=[P[k+h] for k in ('Vow','Hinge','Fist')]
                if 'Grip.' in parents or g in parents:solid('Fist'+h)
                elif '鎏金臂' in parents:
                    u=ease((q-b)@unit(unit(d-b)+unit(b-a)),-51,56)
                    layer('Vow'+h,'Hinge'+h,u)
                else:solid('Vow'+h)
            elif role=='Sakuya' and n.startswith('Kage / 刃文'):solid('Edge_R')
            elif '黑鞘' in g or '羽团扇' in g or '.L' in g:solid('Grip_L')
            else:solid('Grip_R')
        else:raise RuntimeError(n)
    assert np.allclose(w.sum(1),1) and w.min()>-1.e-6 and ix.min()>=0 and ix.max()<len(rig.order)
    return ix,w
