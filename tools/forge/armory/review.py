"""Run four UE viewport battles. Reuse the existing deterministic input player.
Run after tools/unreal/build.sh and guardians.sh with no other review running.
"""
from pathlib import Path
import os,subprocess,sys,time,re,shutil

root=Path(__file__).resolve().parents[3]
out=root/'Showcase/Guardians-Combat'
out.mkdir(exist_ok=True,parents=True)
work=root/'.tools/guard-combat/ue'
work.mkdir(exist_ok=True,parents=True)
names={4:'Akaki',5:'Tengu',6:'Frost',7:'Raijin'}
for code in list(map(int,sys.argv[1:])) or list(names):
    name=names[code]
    assert code in names
    log=work/(name+'.log')
    folder=root/'Saved'/('Review' if code==4 else 'Trial-'+str(code))
    now=time.time()
    print('Running',name,log,flush=True)
    with log.open('w') as fp:
        subprocess.run(['bash','tools/unreal/review.sh','-OboroTrial='+str(code),'-NoScreenMessages'],cwd=root,
            stdout=fp,stderr=subprocess.STDOUT,check=True,timeout=840,env=dict(os.environ,WIDTH='1920',HEIGHT='1080'))
    text=log.read_text()
    guises=['Sakuya','Akaki'] if code==4 else ['Sakuya',name]
    for role in guises:
        assert (('OBORO FROST attached' if role=='Frost' else 'OBORO GUARDIAN '+role+' ready') in text),role
    assert 'OBORO READY live=1' in text
    assert 'OBORO END result=1' in text
    assert not re.search('Fatal error|Assertion failed|Ensure condition failed|Failed to compile Material|LogTemp: Error:',text)
    summary=re.search(r'OBORO REVIEW COMPLETE mask=(\d+) rendered=(\d+) result=1',text)
    assert summary and int(summary[2])>600
    want=['01-Fox','02-Oni','03-Shrine','05-Slash','07-Counter','08-Asura','12-Result']
    if code==4:want+=['16-Sever','19-Echo','21-Judgement']
    else:want+=['27-Signature','28-Impact']
    for stage in want:
        path=folder/(stage+'.png')
        assert path.is_file() and path.stat().st_mtime>=now and path.stat().st_size>100000,path
    print(name,summary[0],round(time.time()-now,1),'seconds',flush=True)
    if code==4:
        shutil.copyfile(folder/'01-Fox.png',out/'Sakuya.png')
        shutil.copyfile(folder/'03-Shrine.png',out/'Shrine.png')
        shutil.copyfile(folder/'08-Asura.png',out/'Akaki.png')
    else:shutil.copyfile(folder/'02-Oni.png',out/(name+'.png'))
