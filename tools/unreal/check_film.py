"""Check that the encoded movie retained the exact timing of the in-game cue sheet."""
from pathlib import Path
import csv, json, os, subprocess, sys
import numpy as np
import soundfile as sf
root=Path(__file__).resolve().parents[2]
os.chdir(root)
film=Path(sys.argv[1] if len(sys.argv)>1 else 'Showcase/Oboro-UE.mp4')
bin=os.environ.get('FFMPEG','.tools/ffmpeg' if Path('.tools/ffmpeg').exists() else 'ffmpeg')
trailer=film.name=='Oboro-UE-V3.mp4' or '--trials' in sys.argv
folder=Path('.tools/trials-film' if trailer else 'Saved/Film')
if trailer:
    data=json.loads((folder/'score.json').read_text())
    n,rate=data['count'],data['rate']
    assert [k for _,k in data['score']]==['Mist','Moon','Blood','Resolve']
    assert [flag for _,flag in data['quiet']]==[1,0]
    rows=[('fx',round(t*rate),*fx) for t,*fx in data['clips']]
    assert len(rows)>180
else:
    rows=list(csv.reader((folder/'sound.csv').read_text().splitlines()))
    assert rows[-1][0]=='end'
    n,rate=map(int,rows[-1][1:])
if not trailer and n/rate>=58:
    assert [r[2] for r in rows if r[0]=='song']==['Mist','Moon','Blood','Mirror','Resolve']
    assert any(r[0]=='fx' and r[2]=='Chime' for r in rows)
    assert [r[2] for r in rows if r[0]=='quiet']==['1','0']
ff=[bin,'-v','error','-nostdin','-threads','6','-i',str(film)]
proc=subprocess.run([*ff,'-vf','scale=16:9','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','-'],check=True,stdout=subprocess.PIPE)
frames=np.frombuffer(proc.stdout,dtype=np.uint8).reshape((-1,9,16))
assert len(frames)==n,(n,len(frames))
lightness=frames.mean(axis=(1,2))
if trailer:
    # The final 29 frames are the deliberate fade on Sakuya's bow.
    assert (lightness[-1]<2 and lightness[-29]>20)
    lightness=lightness[:-29]
assert lightness.min()>5,'black frame'
out=subprocess.check_output([*ff,'-map','0:a:0','-ac','2','-ar','48000','-f','f32le','-'])
mix=np.frombuffer(out,dtype='<f4').reshape(-1,2)
src,sr=sf.read(folder/'score.wav',always_2d=True)
assert sr==48000
assert abs(len(mix)-n*sr/rate)<1536
assert np.isfinite(mix).all() and np.max(np.abs(mix))<1
print('verified',len(frames),'video frames,',len(mix),'stereo samples, peak',round(np.abs(mix).max().item(),3))
verified=0
for r in rows:
    if not(r[0]=='fx' and (r[2] in ('Unsheathe','Deflect','Chime','Sever') or r[2]=='Ring' and float(r[4])==.849)):continue
    t=int(r[1])/rate
    a,b=round(t*sr),round((t+.17)*sr)
    x,y=mix[a:b].mean(axis=1),src[a:b].mean(axis=1)
    corr=float(np.corrcoef(x,y)[0,1])
    print(r[2],r[1],round(t,3),round(corr,4))
    assert corr>.953
    verified+=1
if trailer:assert verified>2

