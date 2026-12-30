"""Post-encode QC at presentation order, including the loop boundary."""
import hashlib,statistics,subprocess
from spec import *
from plates import verify,ffmpeg
def quality(path):
    verify(path)
    base=96*72
    pixels=subprocess.check_output([ffmpeg,'-nostdin','-v','error','-xerror','-threads','3',
        '-i',str(path),'-filter_threads','2','-vf','scale=96:72:flags=area,format=gray',
        '-f','rawvideo','pipe:1'])
    assert len(pixels)==FRAMES*base,(path,len(pixels))
    frames=[pixels[j:j+base] for j in range(0,len(pixels),base)]
    assert len(set(frames))==FRAMES,path
    energy=[statistics.pstdev(f) for f in frames]
    assert min(energy)>10,(path,min(energy))
    delta=[sum(abs(a-b) for a,b in zip(frames[i-1],frames[i]))/base for i in range(FRAMES)]
    typical=statistics.median(delta)
    assert min(delta)>.095*typical and max(delta)<4*typical,path
    assert .201<delta[0]/typical<2.67,(path,'loop',delta[0],typical)
    print(path.name,'luma difference low / median / peak / wrap',
        *(round(x,3) for x in (min(delta),typical,max(delta),delta[0])),flush=True)
if __name__=='__main__':
    for role in param('role',','.join(CAST)).split(','):
        for k in ('guard','studio'):quality(dst(role,LABEL[k],'.mp4'))
    if 'group' in args:
        for name in ('Four-Guards.mp4','Four-Atelier.mp4'):quality(SHOW/name)
