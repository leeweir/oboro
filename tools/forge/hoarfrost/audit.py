"""Check the local screening files, skin probes and rig import from the project root."""
import json
import os
import re
import subprocess
from pathlib import Path
from reel import out, slot, base, verify_stem

work=Path('Intermediate/Frost')
tools=Path('.tools/atelier-yuki')

def load(path):
    return json.loads(path.read_text())

def movie(name,expected,*,rate=60,sound=True):
    path=out/(name+'.mp4')
    ffmpeg=os.environ.get('FFMPEG','.tools/ffmpeg' if Path('.tools/ffmpeg').is_file() else 'ffmpeg')
    # Decode the entire file including its stereo soundtrack. Never count
    # duplicated frames to compensate for WebGPU's variable presentation times.
    audio=['-map','0:a:0','-af','volumedetect'] if sound else ['-an']
    p=subprocess.run([ffmpeg,'-hide_banner','-nostdin','-nostats','-xerror','-threads','5',
        '-i',path,'-map','0:v:0',*audio,'-fps_mode','passthrough',
        '-vf','blackdetect=d=0.2:pix_th=0.06',
        '-progress','pipe:1','-f','null','-'],capture_output=True,text=True)
    if p.returncode:raise RuntimeError(p.stderr[-1200:])
    fields=dict(line.split('=',1) for line in p.stdout.splitlines() if '=' in line)
    assert fields['progress']=='end'
    lines=p.stderr.split('Stream mapping:')[0]
    size='1920x1080' if expected else '1600x900'
    assert re.search(r'Video: h264.*'+size,lines),name
    if sound:assert re.search(r'Audio: aac.*stereo',lines),name
    else:assert 'Audio:' not in lines,name
    frames=int(fields['frame'])
    duration=int(fields['out_time_us'])*1.e-6
    if expected:assert frames==expected and abs(duration-expected/rate)<.075,(name,frames,duration)
    else:assert frames>300 and duration>10
    level=None
    if sound:
        level=float(re.search(r'mean_volume: ([-.\d]+) dB',p.stderr).group(1))
        assert -55.<level<-2.,(name,level)
    gaps=re.findall(r'black_start:\S+ black_end:\S+ black_duration:\S+',p.stderr)
    print(name,frames,round(duration,3),level,gaps,flush=True)
    return dict(file=path.name,size=size,frames=frames,seconds=round(duration,3),
        fps=rate if expected else 'variable',stereo_aac_dbfs=level,black_intervals=gaps)

def take(offset):
    n=base+offset
    data=load(work/('run%d.json'%n))
    frames=data['samples']
    assert data['slot']==n and data['skinned_samples']==data['vertices']*frames
    assert len((slot(offset)/'frost.f32').read_bytes())==4*(13*frames+7*data['transforms'])
    assert data['freeze_max_cm']==data['freeze_rotation_max_delta']==0
    heights={k:v['worst_ground_cm'] for k,v in data.items() if isinstance(v,dict) and 'worst_ground_cm' in v}
    assert len(heights)>=9 and min(heights.values())>=-.05
    return dict(frames=frames,result=data['finish'],samples=data['skinned_samples'],
        freeze_frames=data['frozen_frames'],max_frozen_delta_cm=data['freeze_max_cm'],
        max_frozen_quaternion_delta=data['freeze_rotation_max_delta'],
        lowest_vertex_cm=heights,secondary_motion=data['secondary'])

def browser(path):
    data=load(path/'report.json')
    assert not any(data.get(k) for k in ['issue','errors','external','httpFailures'])
    assert data['replay']['code']==6 and data['replay']['result']==1
    result=dict(chrome=data['browser'],resolution=data['initial']['resolution'],
        replay=data['replay'],signals=data['milestones'],errors=len(data['errors']),warnings=len(data['warnings']))
    if data['samples']:result['fps_samples']=[s['fps'] for s in data['samples']]
    return result

if __name__=='__main__':
    rig=load(work/'rig-report.json')
    rig['roundtrip']=load(work/'roundtrip.json')
    animations=sorted(p.stem[8:] for p in Path('Content/Oboro/Frost').glob('A_Frost_*.uasset'))
    assert len(animations)==rig['actions']==rig['roundtrip']['clips']
    assert rig['roundtrip']['transforms']==rig['bones']*rig['roundtrip']['frames']
    data=dict(rig=rig,ue_animation_sequences=animations,matching_camera_frames=[verify_stem(n) for n in range(1,6)])
    data['native']={'asura':take(0),'asura_hold':take(6)}
    assert data['native']['asura']['result']==1 and data['native']['asura_hold']['result']==-1
    data['units']='centimetres in pre-scale component space. Secondary motion is relative to the named driver.'
    web=Path(os.environ.get('BROWSER_RECORDING',tools/'webship'))
    assert (out/'Yuki-Web.oboro').read_bytes()==(web/'Duel.oboro').read_bytes()
    data['local_chrome']=browser(web)
    if os.environ.get('TOUCH_RECORDING'):
        data['chrome_emulated_touch']=browser(Path(os.environ['TOUCH_RECORDING']))
    for key in ('PILGRIM','ABYSS'):
        if key+'_SLOT' in os.environ:
            data['native'][key.lower()]=take(int(os.environ[key+'_SLOT'])-base)
    if (work/'study.json').is_file() and (out/'Yuki-UE-Poses.blend').is_file():
        inspected=load(work/'study.json')
        for n,label in ((base,'asura'),(base+6,'asura_hold')):
            values=inspected[str(n)]
            assert values['frames']==data['native'][label]['frames']
            assert values['transforms']==values['frames']*rig['bones']
            assert values['max_position_error_mm']<.04 and values['min_abs_quaternion_dot']>.99999
        data['ue_to_blender']=inspected
    data['screening']=[movie(name,frames) for name,frames in [
        ('Yuki-UE-Motion',data['matching_camera_frames'][2]),
        ('Yuki-UE-Gameplay',data['native']['asura']['frames']),
        ('Yuki-UE-Reversal',data['native']['asura_hold']['frames']),
        ('Yuki-WebGPU',None)]]
    data['silk_half_speed']=movie('Yuki-UE-Silk',data['matching_camera_frames'][2]-1216,rate=30,sound=False)
    (out/'Verification.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
