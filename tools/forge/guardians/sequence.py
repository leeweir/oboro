"""Local, finite, resumable print and turntable batch. One Blender process at
a time, checkpointing short runs to release persistent Cycles caches."""
import os,subprocess,sys,time,shutil
from spec import *
blender=os.environ.get('BLENDER') or shutil.which('blender') or '/Applications/Blender.app/Contents/MacOS/Blender'
metal='metal' in args
def wait_turn():
    if not metal or sys.platform!='darwin':return
    # A second background Metal job would compete with this one for unified
    # memory. Only the process name and flags needed for detection are read.
    def busy():
        run=subprocess.run(['pgrep','-f',r'(^|/)([Bb]lender) .* (-b|--background) '],capture_output=True,text=True)
        low=subprocess.run(['sysctl','-n','kern.memorystatus_vm_pressure_level'],capture_output=True,text=True)
        return bool(run.stdout.strip()) or low.stdout.strip() in ('2','4')
    while busy():
        print('Waiting for memory or another Blender export',flush=True)
        time.sleep(18)
def take(n,k,opts,script='capture.py'):
    wait_turn()
    items=[blender,'--factory-startup','-b','-t',param('threads','7'),'--disable-autoexec','--python-exit-code','1',
            '-P',str(Path(__file__).with_name(script).resolve()),'--','role',n,'kind',k,'resume',*opts]
    if metal:items+=['metal']
    if 'final' in args:items+=['final']
    for key in ['spp','res','h']:
        if key in args:items+=[key,param(key)]
    print('Batch',n,k,opts,flush=True)
    subprocess.run(items,check=True)
def png(path):
    if not path.exists() or path.stat().st_size<16000:return False
    with path.open('rb') as f:
        f.seek(-8,2)
        return f.read()==b'IEND\xaeB\x60\x82'
def turns_batch(n,k):
    steps=int(param('block','36'))
    todo=list(f for f in range(int(param('start',1)),int(param('end',FRAMES))+1) if not png(turns(n,k)/f'{f:04}.png'))
    while todo:
        group=todo[:steps];todo=todo[steps:]
        take(n,k,['spin','frames',','.join(map(str,group))])
        assert all(png(turns(n,k)/f'{j:04}.png') for j in group)
def prints(n,k):
    labels=[z for _,z,_,_ in standard(n,k)]+(['Clay'] if k=='guard' else [])
    remaining=[z for z in labels if not png(dst(n,z))]
    if remaining:
        if k=='hero':
            for ls in (remaining[:2],remaining[2:5],remaining[5:]):
                if ls:take(n,k,['select',','.join(ls)])
        else:take(n,k,['select',','.join(remaining)])
        assert all(png(dst(n,z)) for z in labels)
if __name__=='__main__':
    roles=param('role','Akaki').split(',')
    if 'print' in args:
        for n in roles:
            for k in param('kind','hero,guard,studio,relics').split(','):prints(n,k)
    if 'lineup' in args:
        sides=['Front','Back']
        todo=[s for s in sides if not png(SHOW/f'Scale-{s}.png')]
        if todo:take('Sakuya','studio',['sides',','.join(todo)],'lineup.py')
        assert all(png(SHOW/f'Scale-{s}.png') for s in sides)
    if 'pairs' in args:
        for n in param('vs','Akaki,Tengu,Raijin').split(','):
            shots=['Encounter','Gaze']
            todo=[name for name in shots if not png(dst(n,name))]
            if todo:take(n,'hero',['shots',','.join(todo)],'encounter.py')
            assert all(png(dst(n,name)) for name in shots)
    if 'spin' in args:
        for n in roles:
            for k in param('kind','guard,studio').split(','):
                if k in ('guard','studio'):turns_batch(n,k)
    print('All batches completed',flush=True)
