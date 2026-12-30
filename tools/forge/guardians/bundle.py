"""Self-contained review handoff. Build from an explicit list, and compare
every byte in the finished archive to the inputs by SHA-256 before publication.
"""
from spec import *
from plates import dimension
from pathlib import PurePosixPath
from collections import Counter
import re,zipfile,hashlib,os,json,shutil

TOOLS=BASE/'tools/forge/guardians'
CONCEPTS=BASE/'Art/Concepts'
PACKAGE=BASE/'Showcase/Oboro-Characters-02.zip'
ROOT='Oboro-Characters-02/'
SHARED='cord hair hands shrine studio surfaces visage'.split()
HELPERS=['README.md','test-book.mjs']
START='''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="0;url=Showcase/Guardians-02/index.html">
<title>胧月 · 人物志</title><a href="Showcase/Guardians-02/index.html">打开人物志</a></html>
'''
INFO='''# 胧月 · 人物志

解压整个目录，打开 [index.html](index.html) 即可离线查看。保留各目录的相对位置。

- [55 秒造型短片](Showcase/Guardians-02/Oboro-Reel.mp4)连续展示四人的雨夜定妆、持械转台和对阵场景。
- [14 页对照册](output/pdf/Oboro-Comparison.pdf)将定稿原画与模型并排展示，点击封面头像可跳到对应章节。
- [造型画册](Showcase/Guardians-02/README.md)收录四人定妆、器物、细节、站姿和持械转台。
- [模型目录](Art/Studies/Guardians-02/README.md)包含 12 份 Blender 工程，以及各部件、相机和灯光的说明。
- [朔夜原稿](Art/Concepts/Sakuya-02/README.md)和[三位守门人原稿](Art/Concepts/Guardians-02/README.md)用于逐项对照。
- [制作说明](tools/forge/guardians/README.md)说明如何重新渲染或生成网格。
- [校验清单](SHA256SUMS.txt)列出本目录除清单自身之外每个文件的 SHA-256。

画册和视频展示 Blender 造型原件。完整游戏工程另外提供 UE 战斗骨架及动作。短片和转台都没有音轨。
'''
def references():
    for name in CAST:
        d=CONCEPTS/'Sakuya-02' if name=='Sakuya' else CONCEPTS/'Guardians-02'/name
        for label in ['Key-Art','Turnaround','Props']:yield d/f'{name}-{label}.png'
    for fn in ('index.html','README.md','Prompts.md','OFL.txt','MaShanZheng-Guardians.woff2'):
        yield CONCEPTS/'Guardians-02'/fn
    for fn in ('README.md','Prompts.md'):yield CONCEPTS/'Sakuya-02'/fn
def sources():
    yield from sorted(TOOLS.glob('*.py'))
    for fn in HELPERS:yield TOOLS/fn
    for n in SHARED:yield TOOLS.parent/'yuki02'/(n+'.py')
    for name in ['Temple','Chest','Foot']:yield ART/(name+'.npz')
    yield ART.parent/'Yuki-02/Palm.npz'
def native():
    yield ART/'README.md'
    yield ART/'Inventory.json'
    for name in CAST:
        for k in ('hero','studio','relics'):yield paths(name,k,ART)
def prints():
    for name in CAST:
        for k in ('hero','studio','relics','guard'):
            for key,tag,width,spp in standard(name,k):
                path=dst(name,tag)
                if path.is_file():assert max(dimension(path))==width,path
                yield path
        for tag in ['Clay','Turnaround','Guard-Turnaround']:yield dst(name,tag)
        if name!='Sakuya':
            for tag in ['Encounter','Gaze']:
                path=dst(name,tag)
                if path.is_file():assert dimension(path)==(3200,1600),path
                yield path
def gallery():
    yield BASE/'output/pdf/Oboro-Comparison.pdf'
    for fn in ['index.html','README.md','ink/OFL.txt','ink/MaShanZheng.woff2','ink/book.js','ink/silk.css','ink/crest.svg','ink/Titles.ttf','Oboro-Reel.mp4']:
        yield SHOW/fn
    for name in CAST:
        for label in ['Key-Art','Close']:yield SHOW/'ink'/f'{name}-{label}.jpg'
        for k in ['studio','guard']:yield dst(name,LABEL[k],'.mp4')
    for name in ['Four-Characters.png','Four-Faces.png','Scale-Front.png','Scale-Back.png','Four-Guards.mp4','Four-Atelier.mp4']:
        yield SHOW/name
    yield from prints()
def sha256(f):
    h=hashlib.sha256()
    for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def digest(path):
    with path.open('rb') as f:return sha256(f)
def inventory():
    data={'edition':'Oboro · Characters 02','software':'Blender 5.3.1 · Cycles · AgX',
          'notes':['Cage dimensions in mm include costume and handheld objects before subdivision.',
                   'Animation is limited to the turntable. Rendered geometry and game budgets differ.'],
          'turntable':{'fps':FPS,'frames':FRAMES,'angles':CARDINALS},'subjects':[]}
    for n in CAST:
        item={'id':n,'name':ROLES[n],'files':[],'scenes':{}}
        for k in ('hero','studio','relics'):
            path=paths(n,k,ART)
            item['files'].append({'path':path.relative_to(ART).as_posix(),'bytes':path.stat().st_size,'sha256':digest(path)})
        for k in ('guard','studio'):
            scene=json.loads((WORK/'final/survey'/f'{n}-{k}.json').read_text(encoding='utf-8'))
            assert min(scene['margin_percent'])>0 and scene['character']==n
            item['scenes'][k]=scene
        data['subjects'].append(item)
    (ART/'Inventory.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def safety(paths):
    for name in paths:
        p=PurePosixPath(name)
        assert not p.is_absolute() and '..' not in p.parts and p.name not in ('','.DS_Store'),p
        assert str(p)==name and not any(t in name for t in ('\\','\n','\r')),p
def links(files):
    # The checksum file is assembled after hashing every other member.
    names=set(files)|{'SHA256SUMS.txt'}
    for path,src in files.items():
        if not path.endswith('.md'):continue
        body=src.decode() if isinstance(src,bytes) else src.read_text(encoding='utf-8')
        for url in re.findall(r'\]\(([^()\s]+)\)',body):
            if '://' in url or url.startswith('#'):continue
            target=os.path.normpath(str(Path(path).parent/url.split('#')[0])).replace(os.sep,'/')
            assert target in names,(path,target)
def validate(paths):
    for n in CAST:
        for prefix in ['','Guard-']:
            sizes=[dimension(dst(n,prefix+suffix)) for suffix in CARDINALS]
            print('Images',n,prefix or 'Atelier',sizes[0])
            assert len(set(sizes))==1
            assert dimension(dst(n,prefix+'Turnaround'))==(sizes[0][0]*3,sizes[0][1])
        assert max(dimension(dst(n,'Clay')))==2400
    for p in paths:
        assert p.is_file() and not p.is_symlink() and p.stat().st_size>32,p
        assert p.resolve()==p and BASE in p.parents,p
        if p.suffix=='.png':dimension(p)
    count=Counter(p.suffix for p in paths)
    print('Files',len(paths),sorted(count.items()))
    assert count['.pdf']==1 and count['.mp4']==11 and count['.blend']==12 and count['.png']==99


def members():
    paths=[*sources(),*native(),*gallery(),*references()]
    validate(paths)
    files={p.relative_to(BASE).as_posix():p for p in paths}
    assert len(files)==len(paths)
    files.update({'index.html':START.encode('utf-8'),'README.md':INFO.encode('utf-8')})
    safety(files);links(files)
    return files
def verify(path,expected=None,extract=None):
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        assert len(names)==len(set(names)) and all(p.startswith(ROOT) for p in names)
        safety(names)
        checks=z.read(ROOT+'SHA256SUMS.txt').decode('utf-8')
        rows=[s.split('  ',1) for s in checks.splitlines()]
        want={n:sha for sha,n in rows}
        assert len(rows)==len(want)
        assert {ROOT+n for n in want}==set(names)-{ROOT+'SHA256SUMS.txt'}
        if expected is not None:assert expected==want
        for name,sha in want.items():
            with z.open(ROOT+name) as f:assert sha256(f)==sha,name
        if extract:
            assert not extract.exists()
            z.extractall(extract)
    print('Passed',path.name,len(names),'files',path.stat().st_size,'bytes')
def build():
    files=members()
    tmp=PACKAGE.with_suffix('.stage.zip')
    checks={}
    with zipfile.ZipFile(tmp,mode='w',allowZip64=True) as z:
        for key,src in sorted(files.items()):
            if isinstance(src,bytes):
                z.writestr(ROOT+key,src,compress_type=zipfile.ZIP_DEFLATED)
                checks[key]=hashlib.sha256(src).hexdigest()
            else:
                stored=src.suffix.lower() in ('.blend','.png','.jpg','.mp4','.woff2','.npz')
                z.write(src,ROOT+key,compress_type=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED)
                checks[key]=digest(src)
        z.writestr(ROOT+'SHA256SUMS.txt',''.join(f'{s}  {p}\n' for p,s in checks.items()),compress_type=zipfile.ZIP_DEFLATED)
    verify(tmp,checks)
    tmp.replace(PACKAGE)
    manifest=PACKAGE.with_suffix('.sha256')
    manifest.write_text(digest(PACKAGE)+'  '+PACKAGE.name+'\n',encoding='utf-8')
    print('Archive',PACKAGE,manifest.read_text().strip())
def standalone():
    # Copy only the self-contained construction sources into an empty
    # scratch project and use it to check whether a dependency is implicit.
    path=WORK/'standalone'/param('trial','rebuild')
    assert path.parent==WORK/'standalone' and not path.exists()
    for src in sources():
        dest=path/src.relative_to(BASE)
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copy2(src,dest)
    print('Clean rebuild folder',path)
def main():
    if 'inventory' in args:inventory()
    if 'standalone' in args:standalone()
    if 'check' in args:members()
    if 'build' in args:build()
    if 'verify' in args:
        dest=WORK/'unpacked'/param('trial','archive') if 'unpack' in args else None
        if dest:assert dest.parent==WORK/'unpacked'
        verify(PACKAGE,extract=dest)
if __name__=='__main__':main()
