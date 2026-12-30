"""Archive the editable project and authored inputs, excluding engine and local build folders."""
import os, re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

root=Path(__file__).resolve().parents[2]
os.chdir(root)
selected=['Oboro.uproject','Source','Content/Oboro','Content/Stage','Art/Sculpt','Art/Mix','Art/Audio',
          'Art/Studies/Guardians-02','Art/Studies/Guardians-Combat','Art/Studies/Yuki-02','Art/Studies/Yuki-Combat',
          'Art/Concepts/Guardians-02','Art/Concepts/Sakuya-02','Art/Concepts/Yuki-02/README.md',
          *Path('Art/Concepts/Yuki-02').glob('*.png'),'output/pdf/Oboro-Comparison.pdf',
          'Showcase/Guardians-02','Showcase/Guardians-Combat','Showcase/Yuki-02','Showcase/Yuki-Combat',
          'Art/Library','Art/UI','Platforms/Wasm/Config','Config','tools','web','tests','Showcase/Blender','Showcase/V2','Showcase/V3',
          'worker/cloudflare.config.ts','worker/index.js','worker/judge.js','worker/leaderboard.js',
          'worker/package.json','worker/package-lock.json','worker/referee.cpp','worker/referee.wasm','worker/schema.sql',
          'package.json','package-lock.json','index.html','vite.config.js','CREDITS.md','README.md','.gitignore',
          '.gitattributes','.github/workflows/pages.yml','.githooks/pre-push',
          '启动胧月-UE.command','启动胧月-网页直跑.command','启动轻量预览.command']
for optional in ['QA.md','Showcase/UE/Prologue.png','Showcase/UE/Reunion.png',
                 'Showcase/WebGPU/MoonShrine.jpg','Showcase/WebGPU/Arrival.jpg','Showcase/WebGPU/Victory.jpg',
                 'Showcase/WebGPU/Defeat.jpg','Showcase/WebGPU/Touch.jpg','Showcase/WebGPU/TouchPhoto.png',
                 'Showcase/WebGPU/Summon.jpg','Showcase/UE/FirstAsura.png','Showcase/UE/StreamVictory.jpg',
                 'Showcase/WebGPU/RecordedVictory.jpg','Showcase/WebGPU/Parry.jpg','Showcase/WebGPU/Asura.jpg',
                 'Showcase/WebGPU/BloodFox.jpg','Showcase/WebGPU/Sakuya.jpg','Showcase/WebGPU/PackagedVictory.jpg',
                 'Showcase/WebGPU/PagesShrine.jpg','Showcase/WebGPU/PagesVictory.jpg','Showcase/WebGPU/UmamiGate.jpg',
                 'Showcase/WebGPU/ReviewedVictory.jpg','Showcase/WebGPU/ReviewedDefeat.jpg',
                 'Showcase/WebGPU/ReviewedPhoto.png','Showcase/UE/ReviewedStream.jpg']:
    if Path(optional).is_file():selected.append(optional)
files=set()
for name in selected:
    top=Path(name)
    if not top.exists():raise FileNotFoundError(top)
    for path in top.rglob('*') if top.is_dir() else (top,):
        if any(p in {'node_modules','__pycache__','.DS_Store','Intermediate','DerivedDataCache'} for p in path.parts):continue
        if not path.is_file() or path.is_symlink():continue
        if path.suffix.lower() in {'.pyc','.blend1','.blend2','.log','.tmp','.mp4','.zip'}:continue
        if top.parts[0]=='Showcase' and path.suffix.lower()=='.blend':continue
        assert not any(p.startswith('.') and p not in {'.gitignore','.gitattributes','.github','.githooks'}
                       for p in path.parts),path
        assert root in path.resolve().parents
        files.add(path)
prefix='Oboro/'
dest=Path(os.environ.get('OBORO_SOURCE_ARCHIVE','Showcase/Oboro-Source.zip'))
dest.parent.mkdir(parents=True,exist_ok=True)
partial=dest.with_suffix('.tmp')
with ZipFile(partial,'w',ZIP_DEFLATED,compresslevel=6) as z:
    for path in sorted(files):
        if path == Path('README.md'):
            # Finished builds and films travel separately. Avoid broken links
            # in this standalone copy of the editable project.
            def packaged_link(match):
                target = Path(match.group(2))
                if target in files:
                    return match.group()
                return match.group(1) + '（单独提供 ' + target.name + '）'
            guide=re.sub(r'\[([^\]]+)\]\((Showcase/[^)]+)\)',packaged_link,path.read_text(encoding='utf-8'))
            z.writestr(prefix+path.as_posix(),guide)
            continue
        stored=path.suffix.lower() in {'.gz','.jpg','.woff2','.png','.blend'}
        z.write(path,prefix+path.as_posix(),ZIP_STORED if stored else ZIP_DEFLATED)
    z.writestr(prefix+'工程说明.txt','此包保留 UE 工程、Blender 场景、原始音轨、素材、生成脚本和测试。\n'
        '解压后先阅读 README.md。首次使用 UE 5.9 请编译 OboroEditor 目标。\n'
        '预编译的网页游戏与演示视频另行提供。此包不含引擎、Xcode、Blender、编译缓存或依赖目录。\n')
with ZipFile(partial) as z:
    assert z.testzip() is None
    for name in ('Oboro.uproject','Content/Oboro/Maps/MoonShrine.umap','Art/Sculpt/Oboro.blend','web/duel.wasm',
                 'Showcase/Blender/Oboro-0042.jpg','tools/stream/package-lock.json','tools/forge/atelier.py',
                 'tools/forge/check_scene.py','tools/webgpu/outcome.mjs','tools/webgpu/record.mjs',
                 'tools/webgpu/pages.py','tools/webgpu/pages-parts.js','tools/webgpu/pages-check.mjs',
                 'tools/webgpu/pages-analytics.js','tools/webgpu/analytics-check.mjs',
                 'tools/webgpu/control-check.mjs','tools/webgpu/upgrade-check.mjs','tools/webgpu/static_worker.py',
                 'Source/Oboro/GuardianMotion.h','Source/Oboro/GuardianBind.inl',
                 'tools/forge/armory/forge.sh','tools/forge/armory/wardrobe.py','tools/unreal/guardians.py',
                 *(f'Content/Oboro/Guardians/SK_{key}.uasset' for key in ('Sakuya','Akaki','Tengu','Raijin')),
                 *(f'Art/Studies/Guardians-Combat/{key}-Combat.blend' for key in ('Sakuya','Akaki','Tengu','Raijin')),
                 *(f'Art/Studies/Guardians-02/{key}/{key}-{outfit}.blend' for key in ('Sakuya','Akaki','Tengu','Raijin')
                   for outfit in ('Atelier','Duel','Relics')),
                 'Source/Oboro/FrameStats.inl','web/schema.js','tools/frame-schema.mjs','tests/interfaces.test.mjs',
                 'tests/invariants.cpp','tests/test_webgpu.py','Art/Sculpt/Ruins.blend',
                 'Content/Oboro/Sculpts/DA_Ruins.uasset','Content/Stage/Ruins.meshbin.gz',
                 'Art/Audio/Kagami.wav','Art/Mix/Mirror.wav','Art/Mix/Chime.wav',
                 'Source/Oboro/Ruins.h','Source/Oboro/Framing.h','Source/Oboro/OboroRealm.cpp',
                 'tools/duel-vision.mjs','tools/rehearsal.mjs','tools/forge/ruins.py','tools/forge/cover.py',
                 'web/realm.js','tools/mirror-check.mjs','tools/webgpu/touch-duel.mjs','Showcase/V2/Shrine.jpg',
                 'Source/Oboro/Trial.h','Source/Oboro/OboroTrials.cpp','Source/Oboro/Footwork.h',
                 'tools/forge/night.py','tools/forge/turnaround.py','tools/forge/study.py','Art/Sculpt/README.md',
                 'web/trials/hub.js','web/trials/session.js','web/trials/record.js',
                 'worker/index.js','worker/referee.cpp','worker/referee.wasm','worker/schema.sql',
                 'tests/trials.test.mjs','tools/trial-check.mjs','tools/webgpu/rank-check.mjs',
                 *(f'Art/Sculpt/{key}.blend' for key in ('Warriors','Spirit','Sanctuary','Tengu','Yuki','Raijin')),
                 *(f'Content/Oboro/Sculpts/DA_{key}.uasset' for key in ('Tengu','Yuki','Raijin')),
                 *(f'Content/Stage/{key}.meshbin.gz' for key in ('Tengu','Yuki','Raijin')),
                 *(f'Showcase/V3/{key}-study.jpg' for key in ('Tengu','Yuki','Raijin')),
                 *(f'Showcase/V3/{key}-views.jpg' for key in ('Tengu','Yuki','Raijin','Akaki','Sakuya')),
                 *(f'Showcase/V3/{key}.oboro' for key in ('Tengu','Yuki','Raijin','Akaki','DailyWin','DailyLoss'))):
        assert z.getinfo(prefix+name).file_size > 0
    for name in ['README.md','QA.md','CREDITS.md']:
        if prefix+name not in z.namelist():
            continue
        for target in re.findall(r'\]\(([^)]+)\)',z.read(prefix+name).decode('utf-8')):
            if '://' not in target and not target.startswith('#'):
                assert prefix+target.split('#',1)[0] in z.namelist(), (name,target)
    print(len(z.namelist()),'verified entries')
partial.replace(dest)
print(dest,dest.stat().st_size,'bytes')
