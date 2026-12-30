"""A silent review cut. Native frames, an unbroken 216-frame rotation per
character, details in the margin and the three two-shots. No retiming."""
import os,subprocess,statistics
from spec import *
from plates import cmd,dimension,ffmpeg
from series import order
render=WORK/'reel'
render.mkdir(exist_ok=True,parents=True)
font='Showcase/Guardians-02/ink/Titles.ttf'
ink='0x0b141e'
gold='0xe9c37f'
cream='0xfff8e7'
vermilion='0x923628'
seal='壹贰叁肆'
gap=12
W,H=1920,1080
inset=64
lead=60
tail=72
span=2*(W//2-inset)
frames=4*(lead+FRAMES)+3*tail
target=SHOW/'Oboro-Reel.mp4'
def title(n):
    index=order.index(n)
    a,b=ROLES[n].split(' · ')
    return seal[index],a,b
def text(s,x,y,sz,color=cream):
    return f"drawtext=fontfile={font}:text='{s}':x={x}:y={y}-text_h/2:fontsize={sz}:fontcolor={color}"
def block(x,y,w,h,col):
    return f'drawbox=x={x}:y={y}:w={w}:h={h}:t=fill:color={col}'
def stamp(n,x,y,side):
    return ','.join([block(x,y-side//2,side,side,vermilion),block(x+3,y-side//2+3,side-6,side-6,'0xe0ad74@0.26'),
                    block(x+4,y-side//2+4,side-8,side-8,vermilion),
                    text(title(n)[0],str(x+side//2)+'-text_w/2',y+1,int(side*.775))])
def layout(n):
    # Fit the whole moving character. The inserts have their own safe cropping.
    a,b=dimension(dst(n,'Guard-Front'))
    h=min(896,4*round((span-gap)/(a/b+.615)*.25))
    w=round(h*a/b*.5)*2
    side=span-w-gap
    top=2*round((H-h)*.304)
    return w,h,top,side
def save(*items,graph,path):
    cmd(*items,'-filter_complex',graph,'-map','[cut]','-an','-frames:v',1,'-threads',3,'-update',1,path)
    assert dimension(path)==(W,H)
def front(n):
    path=render/(n+'-intro.png')
    sig,mark,name=title(n)
    graph=';'.join([
       f'[0:v]scale={W}:{H}:flags=lanczos,setsar=1,format=rgb24[photo]',
       f'gradients=s={W}x{H}:x0=0:y0=1080:x1=795:y1=741:c0=0x010a12@0.95:c1=0x050c14@0.0:type=radial:speed=0:d=0.2,format=rgba[shade]',
       '[photo][shade]overlay=0:0:format=rgb,'+','.join([
          stamp(n,98,740,58),text(' '.join(mark),182,740,44,gold),
          block(327,739,106,1,'0xd5b980@0.63'),text(name,79,885,174 if len(name)==2 else 154),
          'format=rgb24[cut]'])])
    save('-i',dst(n,'Duel'),graph=graph,path=path)
    return path
def plate(n,half):
    w,h,top,side=layout(n)
    y=top+h
    line=(y+H)//2
    sig,mark,name=title(n)
    labels=[z for _,z,_,_ in standard(n,'hero')]
    special=['Kasa','Embroidery'] if n=='Sakuya' else labels[-2:]
    pair=special if half else ['Close','Grip']
    height=(h-gap)//2
    x=inset+w+gap
    gapY=top//2
    path=render/(n+'-panel'+str(half)+'.png')
    sep=inset+86+len(name)*65
    markX=sep+35
    strips=[stamp(n,inset,gapY,46),text(name,inset+66,gapY,66),
           block(sep,gapY-16,1,32,'0xc7ae7d@0.53'),text(' '.join(mark),markX,gapY,34,gold),
           text('胧月',W-inset-225,gapY,45,gold),block(W-inset-106,gapY-13,1,26,'0x756650'),
           text('人物志','w-text_w-'+str(inset),gapY,27,'0xd4cab8'),
           block(inset,line,span,2,'0x35414c')]
    for i in range(5):strips.append(block(inset+round((span-2)*i/4),line-5,2,12,'0xb4986f'))
    graph=[f'color=c={ink}:s={W}x{H}:r=24:d=0.042,format=rgb24,'+','.join(strips)+'[bg]']
    inputs=[]
    focus={'Close':.381,'Grip':.49,'Votive':.393,'Embroidery':.455}
    for i,label in enumerate(pair):
        inputs+=['-i',dst(n,label)]
        ty=focus.get(label,.5)
        graph.append(f'[{i}:v]scale={side}:{height}:force_original_aspect_ratio=increase:flags=lanczos,'
                     f'format=rgb24,crop={side}:{height}:(iw-ow)/2:(ih-oh)*{ty},setsar=1[i{i}]')
        graph.append(f'[{("bg" if not i else "half")}][i{i}]overlay={x}:{top+i*(height+gap)}:format=rgb[{("half" if not i else "cut")}]')
    save(*inputs,graph=';'.join(graph),path=path)
    return path
def proof(n):
    front(n)
    w,h,top,_=layout(n)
    for i,view in enumerate(['Guard-Front','Guard-Back']):
        side=plate(n,i)
        graph=f'[1:v]scale={w}:{h}:flags=lanczos,format=rgb24,setsar=1[actor];[0:v][actor]overlay={inset}:{top}:format=rgb[cut]'
        save('-i',side,'-i',dst(n,view),graph=graph,path=render/(n+'-sheet'+str(i)+'.png'))
    print('Plates',n,layout(n),flush=True)
def still(i,n):
    return (f'[{i}:v]format=rgb24,setsar=1,loop=loop={n-1}:size=1:start=0,'
            f'trim=end_frame={n},settb=1/{FPS},setpts=N')

def appearance(n):
    return render/f'{n}.mp4'
def check(path,count):
    q=cmd('-threads',3,'-i',path,'-progress','pipe:1','-f','null','-')
    props=dict(row.split('=',1) for row in q.splitlines() if '=' in row)
    assert props['progress']=='end' and int(props['frame'])==count,(path,props)
    assert abs(int(props['out_time_us'])-count*1e6/FPS)<1,(path,props)
    print(path.name,count,props['out_time'],path.stat().st_size,flush=True)
def encode(inputs,graph,path,count):
    tmp=path.with_suffix('.stage.mp4')
    graph+=';[album]settb=1/24,setpts=N,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[cut]'
    cmd(*inputs,'-filter_complex',graph,'-map','[cut]','-an','-r',FPS,'-frames:v',count,
        '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-video_track_timescale',24000,
        '-c:v','libx264','-g',24,'-threads',4,'-crf',16,'-preset','fast','-movflags','+faststart',tmp)
    check(tmp,count)
    tmp.replace(path)
def chapter(n):
    # The move itself always comes from the sequential rotation. Titles and
    # macro inserts are held as prints. They do not replace any motion frames.
    proof(n)
    inp=[]
    for slug in ['intro','panel0','panel1']:
        inp+=['-framerate',FPS,'-threads',2,'-i',render/(n+'-'+slug+'.png')]
    if 'from-video' in args:inp+=['-threads',3,'-i',dst(n,'Guard','.mp4')]
    else:
        folder=turns(n,'guard')
        assert dimension(folder/'0001.png')==dimension(folder/f'{FRAMES:04}.png')
        inp+=['-framerate',FPS,'-threads',2,'-start_number',1,'-i',folder/'%04d.png']
    w,h,top,_=layout(n)
    line=(top+h+H)//2
    graph=[still(0,lead)+'[open]',still(1,FRAMES//2)+'[left]',still(2,FRAMES//2)+'[right]',
           '[left][right]concat=n=2:v=1:a=0,settb=1/24,setpts=N[page]',
           f'[3:v]scale={w}:{h}:flags=lanczos,setsar=1,format=rgb24,settb=1/24,setpts=N[turn]',
           f'[page][turn]overlay={inset}:{top}:format=rgb:shortest=1[composed]',
           f'color=c={gold}:s=24x6:r=24:d=9,format=rgb24[bead]',
           f"[composed][bead]overlay=x='{inset}+(n-1)*{span-24}/{FRAMES-1}':y={line-2}:format=rgb:shortest=1,setsar=1[running]",
           '[open][running]concat=n=2:v=1:a=0[album]']
    encode(inp,';'.join(graph),appearance(n),lead+FRAMES)
def end():
    graph=[];inputs=[]
    for n in order[1:]:
        for label,length in [('Gaze',30),('Encounter',tail-30)]:
            path=dst(n,label)
            assert dimension(path)==(3200,1600)
            inputs+=['-framerate',FPS,'-threads',2,'-i',path]
            i=len(graph)
            graph.append(f'[{i}:v]scale=1920:960:flags=lanczos,pad=1920:1080:0:60:{ink},format=rgb24,setsar=1,'
                         f'loop=loop={length-1}:size=1:start=0,trim=end_frame={length},settb=1/24,setpts=N[v{i}]')
    graph.append(''.join(f'[v{i}]' for i in range(6))+f'concat=n=6:v=1:a=0,fade=t=out:s={3*tail-10}:n=10[album]')
    encode(inputs,';'.join(graph),appearance('Three'),tail*3)
def combine():
    sub=render/'segments.txt'
    cuts=[appearance(n) for n in order+['Three']]
    assert all(f.exists() for f in cuts)
    sub.write_text(''.join('file '+f.name+'\n' for f in cuts),encoding='utf-8')
    tmp=target.with_suffix('.stage.mp4')
    cmd('-f','concat','-safe','1','-i',sub,'-c:v','copy','-an','-metadata','title=胧月 · 人物志',
        '-movflags','+faststart',tmp)
    check(tmp,frames)
    tmp.replace(target)
def review(path=target):
    # Check the time of each rotation as well as its end points. A freeze or
    # off-by-one edit at a cut is difficult to catch by checking duration alone.
    check(path,frames)
    length=120*68
    data=subprocess.check_output([ffmpeg,'-nostdin','-v','error','-xerror','-threads','3','-i',str(path),
        '-filter_threads','2','-vf','scale=120:68:flags=area,format=gray','-f','rawvideo','pipe:1'])
    assert len(data)==frames*length
    a=[data[i:i+length] for i in range(0,len(data),length)]
    def diff(i,j):return sum(abs(v-u) for v,u in zip(a[i],a[j]))/length
    for i,n in enumerate(order):
        t=i*(lead+FRAMES)
        start=t+lead
        stop=start+FRAMES
        assert diff(t,start-1)<1 and diff(start,start-1)>8,n
        # Only the turntable should wrap. The two macro inserts deliberately
        # change halfway through and a moving playhead can conceal a freeze.
        w,h,y,_=layout(n)
        x0=(inset*120+W-1)//W
        x1=(inset+w)*120//W
        y0=(y*68+H-1)//H
        y1=(y+h)*68//H
        def plate(frame,left,right):
            return b''.join(frame[k*120+left:k*120+right] for k in range(y0,y1))
        film=[plate(frame,x0,x1) for frame in a[start:stop]]
        assert len(set(film))==FRAMES,(n,'duplicates')
        def distance(first,last):return sum(abs(v-u) for v,u in zip(first,last))/len(first)
        delta=[distance(frame,film[j-1]) for j,frame in enumerate(film)]
        nominal=statistics.median(delta)
        assert min(delta)>.095*nominal and max(delta)<4*nominal,(n,min(delta),nominal,max(delta))
        assert .2<delta[0]/nominal<2.7,(n,'wrap',delta[0],nominal)
        pos=((inset+w+gap)*120+W-1)//W
        inserts=[plate(a[j],pos,120-x0) for j in (start,start+FRAMES//2-1,start+FRAMES//2,stop-1)]
        assert distance(*inserts[:2])<1 and distance(*inserts[2:])<1 and distance(*inserts[1:3])>4,(n,'inserts')
        print('Continuous',n,FRAMES,round(min(delta),2),round(nominal,2),round(delta[0],2),flush=True)
    for k in range(3):
        start=4*(lead+FRAMES)+k*tail
        assert diff(start,start-1)>5 and diff(start+30,start+29)>5
if __name__=='__main__':
    os.chdir(BASE)
    if 'join' in args:
        end()
        combine()
        review()
    elif 'verify' in args:review()
    else:
        for n in param('role',','.join(order)).split(','):
            if 'proof' in args:proof(n)
            else:chapter(n)
        if 'role' not in args and 'proof' not in args:
            end()
            combine()
            review()
