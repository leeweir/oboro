import gzip
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.webgpu import check_publish as publish


def put(root, name, data):
    file = root / name
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(data)


def chunk(root, data):
    packed = gzip.compress(data)
    digest = hashlib.sha256(packed).hexdigest()
    name = f'pack/{digest[:24]}.bin'
    put(root, name, packed)
    return dict(url=name, sha256=digest, size=len(packed), unpacked=len(data), gzip=True)


class PublishChecks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name) / 'site'
        for name in publish.SHELL:
            put(root, name, b'shell')
        tracker = Path('tools/webgpu/pages-analytics.js').read_bytes()
        put(root, 'index.html', b'<link href="https://leeweir.github.io/oboro/">'
            b'<meta name="ue-sw-isolation" content="1"><script id="oboro-analytics">'
            + tracker + b'</script>')
        put(root, 'sw.js', b'oboroFetchParts')
        items = []
        for name in sorted(publish.REQUIRED):
            data = b'oboro-duel' + name.encode()
            entry = dict(url=name, size=len(data), sha1=hashlib.sha1(data).hexdigest())
            if name.endswith('.wasm'):
                self.part = chunk(root, data)
                entry['parts'] = [self.part]
            else:
                put(root, name, data)
            items.append(entry)
        for name in ('wasm-cache.json', 'wasm-manifest.json'):
            put(root, name, json.dumps(items).encode())

    def test_reject_extra_source_and_links(self):
        publish.validate(self.root)
        path = self.root / 'private.blend'
        path.write_bytes(b'private')
        with self.assertRaisesRegex(ValueError, 'Unexpected'):
            publish.validate(self.root)
        path.unlink()
        path.symlink_to(self.root / 'index.html')
        with self.assertRaisesRegex(ValueError, 'Symlink'):
            publish.validate(self.root)

    def test_missing_tracker_and_bad_part(self):
        index = self.root / 'index.html'
        saved = index.read_bytes()
        index.write_bytes(saved.replace(b"tag: 'oboro'", b"tag: 'other'"))
        with self.assertRaisesRegex(ValueError, 'Umami'):
            publish.validate(self.root)
        index.write_bytes(saved)
        put(self.root, self.part['url'], b'corrupt')
        with self.assertRaisesRegex(ValueError, 'Bad chunk'):
            publish.validate(self.root)

    def test_only_copy_previous_manifest_chunks(self):
        previous = self.root.parent / 'old'
        part = chunk(previous, b'last version')
        stale = chunk(previous, b'two versions ago')
        put(previous, 'wasm-cache.json', json.dumps([dict(parts=[part])]).encode())
        publish.retain_previous(self.root, previous)
        self.assertEqual((self.root / part['url']).read_bytes(), (previous / part['url']).read_bytes())
        self.assertFalse((self.root / stale['url']).exists())
        with self.assertRaisesRegex(ValueError, 'Invalid part name'):
            publish.checked_part(previous, dict(part, url='../index.html'))
