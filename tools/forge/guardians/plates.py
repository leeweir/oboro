"""Assemble original Blender renders in display space. No interpolation,
no repeated last frame, and no compositing or denoising over the model."""
import hashlib,os,shutil,struct,subprocess
from spec import *
ffmpeg=os.environ.get('FFMPEG') or shutil.which('ffmpeg') or str(BASE/'.tools/ffmpeg')
def cmd(*flags):
    return subprocess.run([ffmpeg,'-y','-hide_banner','-nostdin','-loglevel','error','-xerror',
        '-filter_complex_threads','3',*map(str,flags)],stdout=subprocess.PIPE,text=True,check=True).stdout
def dimension(path):
    with path.open('rb') as f:
        assert f.read(8)==b'\x89PNG\r\n\x1a\n',path
        f.seek(16)
        size=struct.unpack('>II',f.read(8))
        f.seek(-8,2)
        assert f.read()==b'IEND\xaeB`\x82',path
        return size
def sheets(role,k):
    tag='' if k=='studio' else 'Guard-'
    views=[dst(role,tag+side) for side in ('Front','Profile','Back')]
    sizes=[dimension(f) for f in views]
    assert len(set(sizes))==1
    w,h=sizes[0]
    target=dst(role,tag+'Turnaround')
    stage=target.with_suffix('.stage.png')
    flags=[]
    for path in views:flags+=['-i',path]
    cmd(*flags,'-filter_complex','hstack=inputs=3','-frames:v',1,'-update',1,stage)
    assert dimension(stage)==(3*w,h)
    stage.replace(target)
    print('Triptych',target.name,dimension(target),flush=True)
def verify(video):
    stats=cmd('-threads',4,'-i',video,'-progress','pipe:1','-f','null','-')
    props=dict(line.split('=',1) for line in stats.splitlines() if '=' in line)
    assert int(props['frame'])==FRAMES and props['progress']=='end',props
    assert int(props['out_time_us'])==FRAMES*1000000//FPS,props
    print('Verified',video.name,FRAMES,'frames',props['out_time'],video.stat().st_size,flush=True)
def encode(role,k):
    folder=turns(role,k)
    images=[folder/f'{i:04d}.png' for i in range(1,FRAMES+1)]
    sizes=set(dimension(im) for im in images)
    assert len(sizes)==1
    assert len({hashlib.sha256(im.read_bytes()).digest() for im in images})==FRAMES
    out=dst(role,LABEL[k],'.mp4')
    temp=out.with_suffix('.stage.mp4')
    print('Orbit',role,k,sizes,flush=True)
    cmd('-framerate',FPS,'-threads',3,'-start_number',1,'-i',folder/'%04d.png',
        '-frames:v',FRAMES,'-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
        '-c:v','libx264','-threads',6,'-crf',15,'-preset','medium','-g',24,
        '-metadata','title='+ROLES[role]+' · '+DESC[k],'-movflags','+faststart',temp)
    verify(temp)
    temp.replace(out)
if __name__=='__main__':
    for role in param('role',','.join(CAST)).split(','):
        for k in param('kind','guard,studio').split(','):
            if 'sheets' in args:sheets(role,k)
            if 'encode' in args:encode(role,k)
            elif 'verify' in args:verify(dst(role,LABEL[k],'.mp4'))
