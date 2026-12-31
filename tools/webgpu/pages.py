"""Build the public UE game folder for a static host without header configuration.
Run in the project root with a clean staging directory. Does not modify the
canonical UE build, the source tree of the site or the existing web zip.
"""
import argparse
import concurrent.futures as jobs
import gzip
import hashlib
import html
import json
from pathlib import Path
from itertools import repeat
from textwrap import dedent
from urllib.parse import urlsplit
from static_worker import patch_worker

root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--stage',type=Path,default=root/'Build/Web/Wasm')
parser.add_argument('--out',type=Path,default=root/'.tools/pages-build/oboro')
parser.add_argument('--url',default='https://leeweir.github.io/oboro/')
opts=parser.parse_args()
stage=opts.stage.resolve()
out=opts.out.resolve()
url=opts.url
assert urlsplit(url).scheme=='https' and url.endswith('/') and not urlsplit(url).query
assert out != stage and stage not in out.parents and out not in stage.parents
if out.exists() and any(out.iterdir()):
    raise SystemExit('Choose an empty --out directory. The existing site was left alone.')
out.mkdir(exist_ok=True, parents=True)

def data(path):
    source=stage/path
    assert source.is_file() and not source.is_symlink() and stage in source.resolve().parents, path
    return source.read_bytes()
def put(path,raw):
    target=out/path
    assert out in target.resolve().parents and not target.exists(), path
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_bytes(raw if isinstance(raw,bytes) else raw.encode('utf-8'))
def sha1(b):
    return hashlib.sha1(b).hexdigest()
def checked(entry):
    payload=data(entry['url'])
    assert entry['size']==len(payload) and entry['sha1']==sha1(payload), entry['url']
    return payload

# A pre-analytics Shipping build has the same map but emits no duel events.
# Catch that during staging so a later publish cannot silently lose reports.
if b'oboro-duel' not in data('Oboro/Binaries/Wasm/Oboro-Wasm-Shipping.js'):
    raise SystemExit('Rebuild with npm run ue:web or pass --stage for the updated Oboro Shipping build.')

# Use the UE 5.9 worker's scoped isolation option. Never claim the origin root.
page=data('index.html').decode()
old='<meta name="ue-sw-isolation" content="0">'
assert page.count(old)==1 and 'content="Oboro"' in page and 'ue-query-args" content="safe"' in page
page=page.replace(old,old.replace('"0"','"1"'))
intro='胧月 3.0「修罗试炼」。雨夜神社，四位强敌。战赤鬼，破鸦阵，踏雪迎雷。挑战每日誓约、登上全球榜或分享你的战斗回放。建议使用支持 WebGPU 的桌面 Chrome。'
addr=html.escape(url,quote=True)
share=dedent(f'''
    <link rel="canonical" href="{addr}">
    <link rel="license" href="./CREDITS.txt">
    <link rel="manifest" href="./manifest.webmanifest">
    <link rel="icon" href="./icon.svg" type="image/svg+xml">
    <meta name="mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="description" content="{intro}">
    <meta property="og:title" content="胧月 · 修罗试炼">
    <meta property="og:type" content="website">
    <meta property="og:locale" content="zh_CN">
    <meta property="og:description" content="{intro}">
    <meta property="og:image" content="{addr}shell/overture.jpg">
    <meta property="og:image:alt" content="月下拔刀的狐面武士朔夜">
    <meta property="og:url" content="{addr}">
    <meta name="twitter:card" content="summary_large_image">
''')
page=page.replace('<html><head>','<html lang="zh-Hans"><head>').replace('</title>','</title>'+share)
# Load only after the UE visit gate exists. The observer sees terminal states
# even when browser compatibility checks prevent the game from loading.
marker='<script src="wasm-loader.js"></script>'
analytics=(root/'tools/webgpu/pages-analytics.js').read_text()
assert page.count(marker)==1 and '</script' not in analytics.lower()
page=page.replace(marker,'<script id="oboro-analytics">\n'+analytics+'</script>\n'+marker)
note=dedent('''
    <style>
    #oboro-stats-note{position:absolute;z-index:3;pointer-events:none;bottom:5%;right:max(3.6%,env(safe-area-inset-right));color:#e6dcc6;font:12px/1.35 system-ui,sans-serif;text-shadow:0 1px 4px #05080b,0 0 8px #05080b}
    @media(max-aspect-ratio:5/6),(max-width:620px){#oboro-stats-note{top:max(16px,env(safe-area-inset-top));bottom:auto;font-size:11px}}
    body:is([data-cover=failed],[data-cover=ended],[data-cover=lifted]) #oboro-stats-note{display:none}
    </style>
''')
page=page.replace('</head>',note+'</head>')
put('index.html',page)
worker=patch_worker(data('sw.js').decode(),(root/'tools/webgpu/pages-parts.js').read_text())
put('sw.js',worker)

manifest=json.loads(data('wasm-manifest.json'))
entries=json.loads(data('wasm-cache.json'))
assert all('/Wasm-Debug/' not in f['url'] for f in entries)
assert any(f['url'].endswith('/Oboro-Wasm-Shipping.wasm') for f in entries)
assert all(not f.get('late') and not f.get('parts') for f in entries)
assert len({item['url'] for item in entries})==len(entries)
assert {f['url'] for f in manifest} <= {f['url'] for f in entries}
for item in manifest:
    checked(item)
# These are the complete root assets of this UE Shipping shell. No explicit
# .br, _headers, server scripts, debug symbols or local utilities are served.
for name in ('NOTICES.txt','UECommandLine.txt','wasm-tiers.json','wasm-manifest.json',
             'wasm-compat.js','wasm-debug.js','wasm-gate.js','wasm-harness.js',
             'wasm-loader.js','wasm-memory.js','wasm-play.js','wasm-prewarm.js',
             'wasm-profile.js','wasm-strings.js'):
    put(name,data(name))
notices=(root/'CREDITS.md').read_text().split('## 其他版本')[0].rstrip()
notices=notices.replace('Wasm/NOTICES.txt','NOTICES.txt').replace('Wasm/shell/OFL.txt','shell/OFL.txt')
put('CREDITS.txt',notices+'\n')
put('icon.svg','''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="96" fill="#07101c"/><circle cx="256" cy="256" r="196" fill="none" stroke="#e8c987" stroke-width="10" stroke-dasharray="24 14"/><path d="M338 96A170 170 0 1 0 430 372A158 158 0 0 1 338 96" fill="#efcc88"/><path d="M286 196l16 44 44 16-44 16-16 44-16-44-44-16 44-16z" fill="#9c341f"/></svg>''')
put('manifest.webmanifest',json.dumps({
    'name':'胧月 · 修罗试炼','short_name':'胧月','lang':'zh-Hans','start_url':'./','scope':'./',
    'display':'fullscreen','orientation':'landscape','background_color':'#06101d','theme_color':'#06101d',
    'description':'雨夜神社，四位守门人。挑战每日誓约，登上全球榜。',
    'icons':[{'src':'./icon.svg','sizes':'any','type':'image/svg+xml','purpose':'any maskable'}]
},ensure_ascii=False,separators=(',',':'))+'\n')

def make_part(block,compress):
    # The .pak and .ucas containers are already compressed by Unreal.
    blob=gzip.compress(block,compresslevel=7,mtime=0) if compress else block
    compressed=len(blob)<len(block)*.96
    if not compressed:
        blob=block
    digest=hashlib.sha256(blob).hexdigest()
    return dict(url='pack/'+digest[:24]+'.bin',sha1=sha1(blob),sha256=digest,
                size=len(blob),unpacked=len(block),gzip=compressed),blob

count=0
with jobs.ThreadPoolExecutor(max_workers=5) as pool:
    for item in entries:
        raw=checked(item)
        path=item['url']
        item['br']=0
        if not path.endswith(('.wasm','.ucas','.pak','.ushaderbytecode')) or len(raw)<1024*1024:
            put(path,raw)
            continue
        compress=not path.endswith(('.ucas','.pak'))
        stride=(8 if compress else 4)*1024*1024
        parts=[]
        assembled=hashlib.sha1()
        blocks=(raw[i:i+stride] for i in range(0,len(raw),stride))
        for part,blob in pool.map(make_part,blocks,repeat(compress)):
            file=out/part['url']
            if not file.exists():
                put(part['url'],blob)
            written=file.read_bytes()
            assert hashlib.sha256(written).hexdigest()==part['sha256']
            assembled.update(gzip.decompress(written) if part['gzip'] else written)
            parts.append(part)
        assert sum(p['unpacked'] for p in parts)==len(raw) and assembled.hexdigest()==item['sha1']
        item['parts']=parts
        count+=len(parts)
        print(Path(path).name, len(raw), '->', sum(p['size'] for p in parts), 'bytes in',len(parts),'parts')
put('wasm-cache.json',json.dumps(entries,ensure_ascii=False,separators=(',',':'))+'\n')
files=[f for f in out.rglob('*') if f.is_file()]
assert all(f.stat().st_size < 10*1024*1024 and not f.is_symlink() for f in files)
print(len(files),'static files,',count,'verified parts,',sum(f.stat().st_size for f in files),'bytes in',out)
