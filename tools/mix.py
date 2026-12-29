"""Cut the original Sound session into sample-accurate game cues for UE and browser playback."""
from pathlib import Path
import subprocess, shutil, sys
import numpy as np
import soundfile as sf

root=Path(__file__).resolve().parents[1]
src=root/'Art/Audio'
ue=root/'Art/Mix'
web=root/'Content/Stage/Sound'
ue.mkdir(parents=True,exist_ok=True)
web.mkdir(parents=True,exist_ok=True)
ffmpeg=shutil.which('ffmpeg') or str(root/'.tools/ffmpeg')
def mix(song,cuts):
    if len(sys.argv)>1 and song not in sys.argv[1:]:return
    wave,hz=sf.read(src/(song+'.wav'),always_2d=True)
    assert hz==48000
    for name,start,end,level,head,tail in cuts:
        x=wave[round(start*hz):round(end*hz)].copy()
        x-=x.mean(axis=0)
        if name=='Mirror':
            # Raise the opening bell above the dying drums. The strings
            # enter just after the inverted sanctuary settles.
            x*=1.+np.clip((3.94-np.arange(len(x))/hz)/.82,0,1)[:,None]*1.5
        if name=='Eaves':
            # Constant-power splice at the loop seam so the wind never pulses.
            blend=int(hz*1.15)
            a=np.linspace(0,np.pi/2,blend).reshape(-1,1)
            x[blend:2*blend]=x[blend:2*blend]*np.sin(a)+x[-blend:]*np.cos(a)
            x=x[blend:-blend]
            # Keep the delicate glass chime. Roll off sharpness and subsonic rumble.
            fq=np.fft.rfftfreq(len(x),1/hz)[:,None]
            filt=(1.-np.exp(-np.square(fq/78)))/(1.+np.power(fq/9200.,6.))
            x=np.fft.irfft(np.fft.rfft(x,axis=0)*filt,n=len(x),axis=0)
        x*=10**(level/20.)/max(np.abs(x).max(),1.e-6)
        a,b=round(head*hz),round(tail*hz)
        if a:x[:a]*=np.linspace(0,1,a).reshape(-1,1)**.73
        if b:x[-b:]*=np.linspace(1,0,b).reshape(-1,1)**.73
        sf.write(ue/(name+'.wav'),x,hz,subtype='PCM_16')
        subprocess.run([ffmpeg,'-nostdin','-v','error','-y','-i',str(ue/(name+'.wav')),
            '-map_metadata','-1','-codec:a','libmp3lame','-b:a','192k','-ar','48000',str(web/(name+'.mp3'))],check=True)
        print(name,len(x)/hz)
mix('Rain',[
    ('Eaves',0.,17.974,-4.,0.,0.),
    ('PuddleA',18.276,18.699,-4,.004,.159),('PuddleB',20.176,20.583,-4.7,.003,.124),
    ('PuddleC',22.092,22.559,-4.3,.003,.128),('PuddleD',24.026,24.439,-4.5,.003,.149),
    ('Splash',24.95,26.902,-3.1,.012,.52)])
mix('Steel',[
    ('Unsheathe',.221,1.883,-2,.005,.201), ('Cut',2.697,3.325,-2,.008,.077),
    ('Deflect',4.534,5.906,-1.9,.011,.27), ('Impact',7.254,8.323,-1.7,.009,.214),
    ('Dodge',9.467,10.156,-4.2,.008,.13), ('Step',10.258,10.738,-5,.007,.082),
    ('Sever',11.23,14.388,-1.8,.018,.61), ('Ring',4.602,5.564,-3,.002,.304),
    ('Thunder',11.459,13.56,-3.1,.009,.56), ('Spark',.286,1.002,-6,.009,.174)])
mix('Oboro',[
    ('Mist',0,7.97,-4.35,.09,.36), ('Moon',7.982,39.425,-3.85,.026,.34),
    ('Blood',39.462,71.784,-3.4,.04,.581), ('Resolve',71.824,80,-4,.1,.612)])

mix('Kagami',[
    ('Mirror',11.84,32,-3.7,.003,.134), ('Chime',0,2.72,-5,.002,.38)])
