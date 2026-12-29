"""Collect a verified, self-contained Shipping web stage, with loopback launchers."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import hashlib, json, os

root = Path(__file__).resolve().parents[2]
os.chdir(root)
build = Path(os.environ.get('OBORO_WEB_ROOT','Build/Web/Wasm')).resolve()
dest = Path(os.environ.get('OBORO_ZIP','Showcase/Oboro-WebGPU.zip'))
dest.parent.mkdir(parents=True, exist_ok=True)
partial = dest.with_suffix('.tmp')
title = 'Oboro-WebGPU/'
items = json.loads((build/'wasm-manifest.json').read_text())
assert (build/'Oboro/Binaries/Wasm/Oboro-Wasm-Shipping.wasm').is_file()
for item in items:
    path = (build / item['url']).resolve()
    assert build in path.parents and path.stat().st_size == item['size'], item['url']
    assert hashlib.sha1(path.read_bytes()).hexdigest() == item['sha1'], item['url']
extras = ['serve.py','Play_Oboro.bat','play-oboro.sh']
extras = {name:build.parent/name for name in extras}
extras.update({'启动胧月-网页直跑.command':root/'启动胧月-网页直跑.command',
    'README.txt':root/'tools/webgpu/readme.txt'})
with ZipFile(partial,'w',ZIP_DEFLATED,compresslevel=6) as out:
    credits=(root/'CREDITS.md').read_text().split('## 其他版本')[0].rstrip()
    out.writestr(title+'CREDITS.md',credits+'\n')
    for name,path in extras.items():
        out.write(path,title+name)
    for path in sorted(build.rglob('*')):
        if not path.is_file() or path.name.startswith('.'):continue
        assert not path.is_symlink() and build in path.resolve().parents
        assert path.suffix not in ('.log','.map','.sym','.symbols','.dSYM','.pdb','.pem','.key')
        stored = path.suffix in ('.ucas','.br','.jpg','.woff2')
        out.write(path,title+'Wasm/'+path.relative_to(build).as_posix(), ZIP_STORED if stored else ZIP_DEFLATED)
with ZipFile(partial) as out:
    assert out.testzip() is None
    assert len(out.namelist()) == len(set(out.namelist()))
    assert out.getinfo(title+'启动胧月-网页直跑.command').external_attr >> 16 & 0o100
    print(len(out.namelist()),'files,',len(items),'UE assets checked')
partial.replace(dest)
print(dest, dest.stat().st_size,'bytes')
print('SHA256',hashlib.sha256(dest.read_bytes()).hexdigest())
