"""Sakuya's sewn riding gloves. Bend the whole hand inside the leather,
then gather the shell at the creases and project the seams onto the result."""
from finish import *
def soften(points,polys,rest):
    adj=[set() for _ in points]
    for face in polys:
        for i,j in zip(face,face[1:]+face[:1]):
            adj[i].add(j);adj[j].add(i)
    weights=[.491*ramp(4,21,p.x)*ramp(-67,-47,p.z)*ramp(1,-21,p.z)
        *ramp(-11,3,p.y)*ramp(45,25,p.y) for p,t in rest]
    for _ in range(7):
        points=[v.lerp(sum((points[j] for j in neighbors),V())/len(neighbors),w)
                if neighbors and w>0 else v for v,w,neighbors in zip(points,weights,adj)]
    return points
def guide(hand,j,t):
    p,d=hand.thumb(t) if j==4 else hand.finger(j,t)
    w=unit(X-d*d.dot(X)) if j!=4 else unit(d.cross(-Y-X*.56-Z*.37 if hand.close else Y))
    b=unit(d.cross(w))
    c=hand.warp(p)
    h=unit(hand.warp(p+d)-hand.warp(p-d))
    return c,h,unit(hand.warp(p+w)-hand.warp(p-w)),unit(hand.warp(p+b)-hand.warp(p-b))
def wrinkle(o,hand):
    # Subdivide in object space before putting the soft ridges into the leather.
    o.modifiers[0].levels=2
    deps=bpy.context.evaluated_depsgraph_get()
    evaluated=o.evaluated_get(deps)
    mesh=bpy.data.meshes.new_from_object(evaluated,depsgraph=deps)
    mesh.name=o.name+'   /   folded leather'
    o.modifiers.clear();o.data=mesh
    n=len(mesh.vertices)
    pos=np.empty((n,3),np.float32);nrm=pos.copy()
    mesh.vertices.foreach_get('co',pos.ravel())
    mesh.vertices.foreach_get('normal',nrm.ravel())
    p=pos.astype(np.float64)*1000
    shift=np.zeros(n)
    def crease(c,h,w,b,r,scale,phase):
        f=p-np.array(c)
        t=np.sum(f*np.array(h),axis=1)
        d2=np.sum(f*f,axis=1)-t*t
        around=np.arctan2(np.sum(f*np.array(w),axis=1),np.sum(f*np.array(b),axis=1))
        a=around+phase
        gate=np.exp(-np.square(d2/(r*r*1.38)))
        wave=1.312*np.cos(a+.333*np.sin(a*3))+.419*np.sin(4*a+phase)
        q=t-.63*wave
        ripple=(.919*np.exp(-((q-2.67)/1.577)**2)-.782*np.exp(-(q/1.157)**2)
                +.792*np.exp(-((q+2.859+.437*np.sin(3*a))/1.69)**2)
                -.584*np.exp(-((q+5.213+wave)/1.377)**2))
        shift[:]+=ripple*gate*(.731+.186*np.cos(2*a+.6)+.18*np.cos(5*a))*scale
    for j in range(5):
        ts=(.273,.536,.783) if j!=4 else (.269,.507,.749)
        for k,t in enumerate(ts):
            crease(*guide(hand,j,t),11.327 if j==4 else 9.53,.873 if hand.close else .597,2.131*j-.991*k)
    for i,d in enumerate([17.,31.,45.]):
        c=hand.warp(-Z*d)
        h=unit(hand.warp(-Z*(d+1))-c)
        x=unit(hand.warp(-Z*d+X)-c)
        w=unit(h.cross(x))
        tangent=unit(h+x*(.337-.153*i)+w*(.22*math.cos(i)))
        crease(c,tangent,x,w,35.187,1.017,.631+i*2.14)
    shift=np.clip(shift*1.724,-1.641,1.79)
    if hand.close:
        # The large arc to the opposing thumb compresses the thenar pad.
        # Restore its thickness before the skin takes the smaller folds.
        swell=np.zeros(n)
        for i in range(21):
            u=i/20
            c,h,w,b=guide(hand,4,u)
            d=p-np.array(c);r=np.linalg.norm(d,axis=1)
            side=np.sum(nrm*d,axis=1)/np.maximum(r,.1)
            wanted=hermite(u,[(0.,15.671),(.22,14.931),(.46,12.624),(.65,10.411),(.81,9.864),(1,8.076)])
            pillow=1.7*np.exp(-np.square((r-9)/8.11))*math.sin(u*math.pi)**.51
            add=3.56*np.tanh(np.maximum(0,wanted-r)*.273)
            swell=np.maximum(swell,(add+pillow)*np.clip(side*1.6,0,1))
        shift+=swell*.816
    pos+=(shift*.001)[:,None]*nrm
    mesh.vertices.foreach_set('co',pos.ravel())
    mesh.update()
    sub=o.modifiers.new('Calfskin   /   rolled pleats','SUBSURF')
    sub.levels=1;sub.render_levels=1
def sew(hand,points,polys,rest):
    if hand.close:points=soften(points,polys,rest)
    hide=forge('Sakuya   /   doeskin',0x252128,.489,.058,scale=318,depth=.146,coat=.109)
    welt=forge('Sakuya   /   binding',0x19151c,.54,.047,scale=268,depth=.133,coat=.08)
    cord=textile('Sakuya   /   waxed silk',0x665040,.635,scale=360,chafe=.106)
    par,g=hand.holder,hand.g
    o=mesh('Hand   /   手'+side(hand.s),g,points,polys,hide,flip=hand.s>0,n=2,par=par)
    wrinkle(o,hand)
    tree=bvh(o)
    seams=LineSet('Doeskin   /   inseam',g,[welt,hide,cord],par=par,res=1)
    def stitched(points,weight=.726):
        pieces=[]
        for p in points:
            if p is not None and (not pieces or (pieces[-1]-p).length<4.73):
                pieces.append(p)
                continue
            if len(pieces)>=5:seam(pieces,weight)
            pieces=[p] if p is not None else []
        if len(pieces)>=5:seam(pieces,weight)
    def seam(pts,w):
        seams.add(pts,lambda t:w*(.221+.759*arch(t)**.279),0)
        for i in range(1,len(pts)-3,4):
            a,b,c,d=pts[i:i+4]
            mid,normal,_,dist=tree.find_nearest(c*L)
            if normal is not None:
                if normal.dot(c-mid/L)<0:normal=-normal
                seams.add([a,b+normal*(w*.829),c+normal*(w*.827),d],[.147,w*.299,w*.299,.124],2)
    def soft(c,dir,r):
        d=unit(dir)
        hit,n,_,depth=tree.ray_cast(c*L,d,(r+4.5)*L)
        if hit is None or depth<.36*r*L:return None
        return hit/L+d*.23
    for j in range(5):
        a0=.256 if j==4 else .124
        w=10.74 if j==4 else 8.91
        for s in both:
            pts=[]
            for i in range(58):
                c,h,x,b=guide(hand,j,mix(a0,.947,i/57))
                pts.append(soft(c,x*s-b*.123,w))
            stitched(pts,.513)
    def along(a,b,width):
        pts=[]
        for i in range(64):
            t=i/63
            point=hand.warp(a(t))
            ray=unit(hand.warp(a(t)+b(t)*5)-point)
            hit,n,_,dist=tree.ray_cast(point*L+ray*.061,-ray,.078)
            pts.append(None if hit is None else hit/L+ray*.123)
        stitched(pts,width)
    for i in (0,1):
        along(lambda t:V((7+.632*t,2,-10-t*65)),lambda t:unit(X-Y*(.747+.278*i-.636*t+.526*arch(t))),.626)
    for j in (-1,0,1):
        along(lambda t:V(((8+11*t)*j,1.67,-20-t*58)),lambda t:-Y+.151*X*arch(t),.66)
    for s in both:
        q=[]
        for i in range(58):
            t=i/57
            c=hand.warp(V((s*(10+7*t),1,-mix(4.21,72,t))))
            direction=unit(hand.warp(V((s*(36+6*t),5 if s<0 else -7,-mix(4.21,72,t))))-c)
            q.append(soft(c,direction,28))
        stitched(q,.844)
    if hand.close:
        for j in range(3):
            pts=[]
            for i in range(36):
                u=i/35
                c,h,x,b=guide(hand,4,.486+j*.073+.026*sin(3.247*u))
                a=-.21+u*2.63
                pts.append(soft(c,x*math.cos(a)+b*math.sin(a),13.46))
            stitched(pts,.49)
    return o
