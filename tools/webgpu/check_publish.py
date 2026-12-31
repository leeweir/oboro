"""Validate a public Oboro payload before handing it to Pages.

Only accept the shipping web shell and the files referenced by its two
manifests. Never publish the checkout, an arbitrary UE archive or a debug build.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re


SHELL = {
    'index.html', 'sw.js', 'CREDITS.txt', 'NOTICES.txt', 'UECommandLine.txt',
    'wasm-cache.json', 'wasm-manifest.json', 'wasm-tiers.json',
    *('wasm-' + name + '.js' for name in
      'compat debug gate harness loader memory play prewarm profile strings'.split()),
    'manifest.webmanifest', 'icon.svg',
}
SHIPPING = 'Oboro/Binaries/Wasm/Oboro-Wasm-Shipping'
REQUIRED = {SHIPPING + '.wasm', SHIPPING + '.js', 'Oboro/Content/Paks/Oboro-Wasm.ucas',
            'Oboro/Content/Paks/Oboro-Wasm.pak', 'shell/arrival.js', 'shell/brush.woff2',
            'shell/OFL.txt', 'shell/overture.jpg'}
STUDIES = {'shell/'+name+'-views.jpg' for name in ('Akaki','Tengu','Yuki','Raijin','Sakuya')}
ASSET = re.compile(
    r'Engine/(?:Config/StagedBuild_Oboro\.ini|Content/Renderer/TessellationTable\.bin|GlobalShaderCache-[\w-]+\.bin)'
    r'|Oboro/Content/(?:Paks/(?:global|Oboro-Wasm)\.(?:ucas|utoc|pak)|Shader[\w-]+\.(?:stinfo|ushaderbytecode))'
)
PART = re.compile(r'pack/([a-f0-9]{24})\.bin')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checked_part(root, part):
    name = part['url']
    match = PART.fullmatch(name)
    require(match and part['sha256'].startswith(match[1]), f'Invalid part name: {name}')
    file = root / name
    require(not file.is_symlink() and not file.parent.is_symlink(), name)
    raw = file.read_bytes()
    require(len(raw) == part['size'] and hashlib.sha256(raw).hexdigest() == part['sha256'],
            f'Bad chunk: {name}')
    return raw


def validate(root):
    files = set()
    for path in root.rglob('*'):
        require(not path.is_symlink(), f'Symlink in publish directory: {path}')
        if not path.is_dir():
            require(path.is_file() and path.stat().st_size < 10 * 1024 * 1024, str(path))
            files.add(path.relative_to(root).as_posix())
    require(SHELL <= files, f'Missing shell files: {sorted(SHELL - files)}')
    page = (root / 'index.html').read_text()
    tracker = Path(__file__).with_name('pages-analytics.js').read_text()
    require(page.count('id="oboro-analytics"') == 1 and page.count(tracker) == 1
            and "websiteId: 'b72a1b50-0b5a-4d61-a9f5-d3878d826048'" in tracker
            and "tag: 'oboro'" in tracker and "domains: 'leeweir.github.io'" in tracker,
            'Missing or unexpected Umami configuration')
    require('href="https://leeweir.github.io/oboro/"' in page
            and 'name="ue-sw-isolation" content="1"' in page
            and 'oboroFetchParts' in (root / 'sw.js').read_text(), 'Broken Pages URL or worker')
    expected = SHELL.copy()
    assets = {}
    for item in json.loads((root / 'wasm-cache.json').read_bytes()):
        name = item['url']
        require(name not in assets and (name in REQUIRED or name in STUDIES or ASSET.fullmatch(name)),
                f'Unexpected cache asset: {name}')
        digest = hashlib.sha1()
        size = 0
        if item.get('parts'):
            for part in item['parts']:
                raw = checked_part(root, part)
                block = gzip.decompress(raw) if part['gzip'] else raw
                require(len(block) == part['unpacked'], part['url'])
                digest.update(block)
                size += len(block)
                expected.add(part['url'])
        else:
            data = (root / name).read_bytes()
            digest.update(data)
            size = len(data)
            expected.add(name)
        require((size, digest.hexdigest()) == (item['size'], item['sha1']), name)
        assets[name] = (size, digest.hexdigest())
    require(REQUIRED <= assets.keys(), f'Missing UE resources: {sorted(REQUIRED - assets.keys())}')
    # Older builds had no gallery. A new one must serve all five plates.
    if b'-views.jpg' in (root/'shell/arrival.js').read_bytes():
        require(STUDIES <= assets.keys(), 'Incomplete character gallery')
    require(b'oboro-duel' in (root / (SHIPPING + '.js')).read_bytes(), 'Missing UE events')
    manifest = json.loads((root / 'wasm-manifest.json').read_bytes())
    require(manifest and all(assets.get(row['url']) == (row['size'], row['sha1'])
                             for row in manifest), 'UE manifests disagree')
    require(expected == files, f'Unexpected or missing publish files: {sorted(expected ^ files)}')
    print(f'Verified {len(files)} public files, {len(assets)} UE assets and the Oboro Umami tag.')


def retain_previous(root, previous):
    # A page open during deployment can still request chunks from its old cache
    # manifest. Retain that single generation, never all of the old pack folder.
    copied = 0
    for item in json.loads((previous / 'wasm-cache.json').read_bytes()):
        for part in item.get('parts', []):
            raw = checked_part(previous, part)
            dest = root / part['url']
            if dest.exists():
                require(dest.read_bytes() == raw, f'Chunk collision: {dest}')
            else:
                dest.write_bytes(raw)
                copied += 1
    print(f'Retained {copied} verified chunks for open sessions.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--previous', type=Path)
    args = parser.parse_args()
    validate(args.directory)
    if args.previous:
        retain_previous(args.directory, args.previous)
