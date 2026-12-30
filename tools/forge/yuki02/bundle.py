"""Local assembly of Cycles plates, H.264 review loop and portable archive.
Run in system Python. Neither Blender nor network access is needed here.
"""
from __future__ import annotations
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import zipfile

import presets as pr

CONCEPT = pr.ROOT / 'Art/Concepts/Yuki-02'
CODE = Path(__file__).resolve().parent
DEST = pr.SHOW.parent / 'Oboro-Yuki-02-Blender.zip'
LEAF = pr.SHOW / 'Yuki-Turntable.mp4'
SHEET = pr.SHOW / 'Yuki-Turnaround.png'
FRAMES = pr.WORK / 'spin'
GUARD = pr.SHOW / 'Yuki-Guard.mp4'
GUARD_POSTER = GUARD.with_suffix('.png')
GUARD_REAR = pr.SHOW / 'Yuki-Guard-Back.png'
GUARD_PLATE = pr.SHOW / 'Yuki-Guard-Turnaround.png'
START = """<!doctype html><html lang="zh-CN">
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>胧月 · 雪女「霜华」</title><meta http-equiv="refresh" content="0;url=Showcase/Yuki-02/index.html">
<a href="Showcase/Yuki-02/index.html">打开雪女「霜华」设定集</a></html>
"""
NOTES = """# 胧月 · 雪女「霜华」

解压后双击 [index.html](index.html) 查看原画、实渲和转台。离线打开即可。

- [Blender 工程说明](Art/Studies/Yuki-02/README.md) 含三份工程的操作方法和素材来源。
- [持扇雪庭](Art/Studies/Yuki-02/Yuki-Frostbride.blend)、[自然站姿与转台](Art/Studies/Yuki-02/Yuki-Atelier.blend) 和 [器物拆件](Art/Studies/Yuki-02/Yuki-Relics.blend) 在 Blender 5.3.1 中制作。内置材质，可分别移动。
- [雪庭实渲](Showcase/Yuki-02/Yuki-Key-Art.png)、[持扇三视图](Showcase/Yuki-02/Yuki-Guard-Turnaround.png)、[持扇转台](Showcase/Yuki-02/Yuki-Guard.mp4) 与 [自然站姿转台](Showcase/Yuki-02/Yuki-Turntable.mp4) 可直接打开。
- [原定妆](Art/Concepts/Yuki-02/README.md) 保留了概念阶段的历史记录。[建模脚本](tools/forge/yuki02/README.md) 供需要重建时使用。
- SHA256SUMS.txt 记录其余文件的 SHA-256 摘要。

本包为本地造型评审稿。未绑定战斗骨骼或替换线上角色。
"""

def ffmpeg(*options, capture=False):
    local = pr.ROOT / '.tools' / 'ffmpeg'
    binary = os.getenv('FFMPEG') or (str(local) if local.is_file() else shutil.which('ffmpeg'))
    if not binary:
        raise SystemExit('Set FFMPEG to the location of FFmpeg with libx264.')
    return subprocess.run([binary, '-nostdin', '-hide_banner', '-loglevel', 'error', '-y', *options],
                          check=True, stdout=subprocess.PIPE if capture else None).stdout

def dimensions(path, size):
    with path.open('rb') as f:
        sig, n, chunk, w, h = struct.unpack('>8sI4sII', f.read(24))
        f.seek(-12, 2)
        end = f.read()
    if (sig, n, chunk) != (b'\x89PNG\r\n\x1a\n', 13, b'IHDR') or (w,h) != size or end != b'\0\0\0\0IEND\xaeB\x60\x82':
        raise ValueError(f'Expected finished PNG {size} at {path}, found {w} x {h}')

def plate():
    parts = [pr.SHOW / f'Yuki-{name}.png' for name in ('Front', 'Profile', 'Back')]
    for src in parts:
        dimensions(src, (1200,2112))
    with tempfile.TemporaryDirectory(dir=pr.SHOW) as tmp:
        out = Path(tmp) / SHEET.name
        ffmpeg('-i', parts[0], '-i', parts[1], '-i', parts[2], '-filter_complex',
               'hstack=inputs=3', '-frames:v', '1', '-update', '1', out)
        dimensions(out, (3600,2112))
        out.replace(SHEET)
    print(SHEET)

def guard_plate():
    # Export the *actual* 0, 90 and 180 degree Cycles images, before video compression.
    src = [pr.WORK / 'guard' / f'{number:04}.png' for number in (1,55,109)]
    for image in src:dimensions(image,(896,1120))
    with tempfile.TemporaryDirectory(dir=pr.SHOW) as tmp:
        plate_out=Path(tmp)/GUARD_PLATE.name
        ffmpeg('-i',src[0],'-i',src[1],'-i',src[2],'-filter_complex',
               'hstack=inputs=3','-frames:v','1','-update','1',plate_out)
        dimensions(plate_out,(2688,1120))
        for dest,source in ((GUARD_POSTER,src[0]),(GUARD_REAR,src[2])):
            copy=Path(tmp)/dest.name
            shutil.copyfile(source,copy)
            copy.replace(dest)
        plate_out.replace(GUARD_PLATE)
    print(GUARD_PLATE)

def verify_loop(path):
    # Decode all samples. Include the wrap-around seam in duplicate detection.
    pixels = ffmpeg('-xerror','-i',path,'-map','0:v:0','-vf','scale=84:112',
                    '-pix_fmt','gray','-f','rawvideo','-',capture=True)
    size = 84*112
    if len(pixels) != pr.LENGTH*size:
        raise ValueError(f'Wrong number of frames in {path}')
    frames = [pixels[i:i+size] for i in range(0,len(pixels),size)]
    delta = []
    for i,frame in enumerate(frames):
        if max(frame)-min(frame) < 40:
            raise ValueError(f'Blank frame {i+1} in {path}')
        delta.append(sum(abs(a-b) for a,b in zip(frame,frames[i-1]))/size)
    if min(delta) < .1 or max(delta)>3*sum(delta)/len(delta):
        raise ValueError(f'Duplicate or discontinuity in {path}')
    print(path.name, len(frames), 'frames, mean absolute differences min/max/wrap',
          *(round(x,3) for x in (min(delta),max(delta),delta[0])))

def movie(guard=False):
    dest,frames,size = (GUARD,pr.WORK/'guard',(896,1120)) if guard else (LEAF,FRAMES,(768,1344))
    for i in range(1, pr.LENGTH+1):
        dimensions(frames / f'{i:04}.png',size)
    with tempfile.TemporaryDirectory(dir=pr.SHOW) as tmp:
        out = Path(tmp) / dest.name
        ffmpeg('-framerate', str(pr.FPS), '-start_number', '1', '-i', frames / '%04d.png',
               '-frames:v', str(pr.LENGTH), '-an', '-vf',
               'scale=iw:ih:out_color_matrix=bt709:out_range=tv,format=yuv420p',
               '-c:v', 'libx264', '-threads', '6', '-crf', '15', '-preset', 'slow',
               '-g', '12', '-bf', '2', '-colorspace', 'bt709', '-color_trc', 'bt709',
               '-color_primaries', 'bt709', '-movflags', '+faststart', out)
        verify_loop(out)
        if guard:guard_plate()
        out.replace(dest)
    print(dest)

def contents():
    for shots in pr.SHOTS.values():
        for _, _, suffix, w, h, _ in shots:
            dest = pr.SHOW / f'Yuki-{suffix}.png'
            dimensions(dest, (w,h))
            yield dest
    clay = pr.SHOW / 'Yuki-Clay.png'
    dimensions(clay, (1920,2400))
    dimensions(SHEET, (3600,2112))
    dimensions(GUARD_POSTER, (896,1120))
    dimensions(GUARD_REAR, (896,1120))
    dimensions(GUARD_PLATE, (2688,1120))
    yield from [clay, SHEET, LEAF, GUARD, GUARD_POSTER, GUARD_REAR, GUARD_PLATE, pr.SHOW / 'index.html']
    for key in pr.NAMES:
        yield pr.path(key)
    for name in ('Cranium.npz', 'Palm.npz', 'README.md'):
        yield pr.ART / name
    for name in ('Yuki-Key-Art.png','Yuki-Props.png','Yuki-Turnaround.png','README.md'):
        yield CONCEPT / name
    if (CONCEPT / 'Prompts.md').is_file():
        yield CONCEPT / 'Prompts.md'
    yield CODE / 'README.md'
    for mod in ('armor brocade build bundle clay cord delivery dress florals guard hair hands ice '
                'objects photograph pose present presets relics showroom shrine skirt sleeve '
                'studio surfaces topology visage').split():
        yield CODE / f'{mod}.py'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def archive():
    checks = {}
    with tempfile.TemporaryDirectory(dir=DEST.parent) as tmp:
        path = Path(tmp) / DEST.name
        with zipfile.ZipFile(path,'w') as zf:
            def add(rel, data):
                if not data or rel in checks:
                    raise ValueError(rel)
                code = zipfile.ZIP_DEFLATED if rel.endswith(('.py','.md','.html')) else zipfile.ZIP_STORED
                zf.writestr(rel, data, compress_type=code)
                checks[rel] = digest(data)
            add('index.html', START.encode())
            add('README.md', NOTES.encode())
            for item in contents():
                if item.is_symlink() or not item.is_file():
                    raise ValueError(item)
                add(item.relative_to(pr.ROOT).as_posix(), item.read_bytes())
            record = ''.join(f'{sha}  {rel}\n' for rel,sha in checks.items()).encode()
            add('SHA256SUMS.txt', record)
        # Reading every member also checks its CRC. Replace only a verified archive.
        with zipfile.ZipFile(path,'r') as zf:
            if zf.namelist() != list(checks):
                raise ValueError('Unexpected members')
            for rel,sha in checks.items():
                if digest(zf.read(rel)) != sha:
                    raise ValueError(rel)
        path.replace(DEST)
    print(f'{DEST}  {len(checks)} files  {DEST.stat().st_size:,} bytes')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('steps',nargs='+',choices=('plate','guardplate','movie','guard','verify','archive'))
    for job in parser.parse_args().steps:
        if job=='verify':
            for p in (LEAF, GUARD):verify_loop(p)
        else:
            {'plate':plate, 'guardplate':guard_plate, 'movie':movie, 'guard':lambda:movie(True), 'archive':archive}[job]()
