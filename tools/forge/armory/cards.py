"""Convert approved Cycles renders to the JPEG assets used by the UE launcher.
Keep the WebGL portraits/studies paired with the original compact models.
"""
import os,shutil,struct,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[3]
FF=os.environ.get('FFMPEG') or shutil.which('ffmpeg') or str(root/'.tools/ffmpeg')
dst=root/'Art/UI/Trials/Guardians'
dst.mkdir(parents=True,exist_ok=True)

def encode(role,view,file,setup):
    src=root/'Showcase/Guardians-02'/role/(role+'-'+view+'.png')
    with src.open('rb') as f:
        f.seek(16);w,h=struct.unpack('>II',f.read(8))
    target=dst/(file+'.jpg')
    subprocess.run([FF,'-nostdin','-y','-v','error','-filter_threads','2','-i',str(src),
        '-map_metadata','-1','-vf',setup,'-pix_fmt','yuvj444p','-c:v','mjpeg','-q:v','3',
        '-frames:v','1','-update','1',str(target)],check=True)
    print(role,view,w,h,target.name,target.stat().st_size)

for name in ('Sakuya','Akaki','Tengu','Raijin'):
    if name=='Sakuya':
        encode(name,'Duel','Overture','scale=2240:1260:flags=lanczos')
    else:
        encode(name,'Portrait',name,'scale=-2:750:flags=lanczos,crop=600:750')
    # Equal columns. Preserve *all* of the polearm, flight feathers and
    # crossed weapons, including those outside the neutral body silhouette.
    encode(name,'Guard-Turnaround',name+'-views','scale=3600:-2:flags=lanczos')
