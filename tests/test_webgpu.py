from pathlib import Path
import subprocess
import unittest
from tools.webgpu.static_worker import patch_worker


class PagesWorker(unittest.TestCase):
    reader = Path('tools/webgpu/pages-parts.js').read_text()
    # Intentionally unfamiliar whitespace and nested closing braces.
    ue = """const loads = new Map();
function typeOf ( url ) { return "application/wasm"; }
async   function fetchWhole (
  key, entry ,url,
  load = loads .get ( key ),
) {
if (entry.body) {
  if (load) return 'signal';
}
return entry.value;
}
"""

    def test_fallback_and_wrapper(self):
        worker = patch_worker(self.ue, self.reader)
        self.assertIn("if (load) return 'signal';", worker)
        self.assertIn('return entry.value;', worker)
        subprocess.run(['node', '--input-type=module'], check=True, input=worker + """
import assert from 'node:assert/strict';
assert.equal(await fetchWhole('k', {value: 5}, 'u'), 5)
assert.equal(await fetchWhole('k', {parts: [{url:'stock'}], value: 4}, 'u'), 4)
const signal = new AbortController().signal
loads.set('k', {abort:{signal}})
assert.equal(await fetchWhole('k', {body:true}, 'u'), 'signal')
oboroFetchParts = (entry,url,parent)=>[entry.size,url,parent]
assert.deepEqual(await fetchWhole('k', {parts:[{sha256:'abc'}],size:7}, 'u'), [7,'u',signal])
""", text=True)

    def test_fails_closed_on_unsupported_contracts(self):
        for source in (self.ue.replace('fetchWhole', 'changed'),
                       self.ue.replace('typeOf', 'changed'),
                       self.ue.replace('key, entry', 'entry, key'),
                       self.ue + self.ue,
                       patch_worker(self.ue, self.reader)):
            with self.assertRaises(ValueError):
                patch_worker(source, self.reader)


class PagesTitle(unittest.TestCase):
    def test_title_survives_first_paint_and_browser_handoff(self):
        platform = Path('Platforms/Wasm/Config/WasmEngine.ini').read_text()
        title, = [line.split('=', 1)[1].strip()
                  for line in platform.splitlines() if line.startswith('PageTitle=')]
        self.assertTrue(title)
        for file, marker in {
            'Config/DefaultGame.ini': '"WindowTitle", "' + title + '"',
            'tools/webgpu/arrival.js': "document.title='" + title + "'",
            'tools/webgpu/pages.py': 'property="og:title" content="' + title + '"',
            'tools/webgpu/pages-analytics.js': "title: '" + title + "'",
            'tools/stream/client/index.html': '<title>' + title + '</title>',
            'index.html': '<title>' + title + '</title>',
        }.items():
            with self.subTest(file=file):
                self.assertIn(marker, Path(file).read_text())
