"""Reproduce gameplay audio events at fixed frame timestamps from the original masters."""
from pathlib import Path
import numpy as np
import soundfile as sf
import json,sys
from functools import lru_cache

prefix=sys.argv[1]
data=json.load(open(prefix+'.json'))
hz=48000
duration=data['seconds']
n=round(hz*duration)
music=np.zeros((n,2))
fx=np.zeros_like(music)
@lru_cache(None)
def wave(name):
    y,sr=sf.read(Path('Art/Mix')/(name+'.wav'),always_2d=True)
    assert sr==hz
    return np.broadcast_to(y,(len(y),2))
for j,(t,name) in enumerate(data['score']):
    start=round(t*hz)
    src=wave(name)
    stop=round(hz*data['score'][j+1][0]) if j+1<len(data['score']) else n
    end=min(n,stop+round(.87*hz))
    i=np.arange(end-start)
    gain=np.minimum(1.,i/(hz*.116))**1.5*np.exp(-np.maximum(0,start+i-stop)/(.188*hz))
    music[start:end]+=src[i%len(src)]*gain[:,None]*.74
envelope=np.ones(n)*.77
for time in data['dips']:
    t=np.arange(n)/hz-time
    w=np.minimum(1.,np.maximum(0,t/.028)) * np.exp(-np.maximum(0,t-.326)/.34)
    envelope=np.minimum(envelope,.77-.378*w)
for time,name,gain,rate,pan in data['clips']:
    i=max(0,round(hz*time))
    if i>=n:continue
    y=wave(name)
    idx=np.arange(0,len(y)-1,rate)[:n-i]
    p=idx.astype(np.int64)
    out=y[p]+(y[p+1]-y[p])*(idx-p)[:,None]
    fx[i:i+len(out)]+=out*gain*np.sqrt(np.array([1.-pan,1.+pan]))*.735
ambience=wave('Eaves')
mix_gain=np.ones(n)
for time,quiet in data.get('quiet',[]):
    j=round(time*hz)
    mix_gain[j:]=.116 if quiet else 1
result=(music*envelope[:,None]+ambience[np.arange(n)%len(ambience)]*.172)*mix_gain[:,None]+fx
result=.921*np.tanh(1.73*result)
result[-min(n,hz):]*=np.linspace(1,0,min(n,hz))[:,None]
sf.write(prefix+'.wav',result,hz,subtype='PCM_24')
print('Audio mix',round(duration,3),'seconds',float(np.max(abs(result))))
