"""Select the right payload during overlapping pushes and reject stale builds."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from tools.webgpu import pages_revision


class PagesRevision(unittest.TestCase):
    def test_selection(self):
        with TemporaryDirectory() as tmp:
            repo = Path(tmp)
            selector = Path(pages_revision.__file__).resolve()

            def git(*args):
                return subprocess.check_output(['git', *args], cwd=repo, text=True).strip()

            def commit(message):
                git('add', '.')
                git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                    '-c', 'commit.gpgsign=false', 'commit', '-q', '-m', message)
                return git('rev-parse', 'HEAD')

            def fingerprint():
                return pages_revision.key('HEAD', cwd=repo)

            git('init', '-q', '-b', 'main')
            git('remote', 'add', 'origin', str(repo))
            git('config', 'uploadpack.allowFilter', 'true')
            (repo / 'Oboro.uproject').write_text('{}')
            (repo / 'Source').mkdir()
            code = repo / 'Source/Duel.h'
            code.write_text('one')
            first = commit('game')
            initial = fingerprint()
            (repo / 'README.md').write_text('new docs')
            docs = commit('documentation')
            self.assertEqual(initial, fingerprint())
            code.write_text('two')
            second = commit('gameplay')
            latest = fingerprint()
            self.assertNotEqual(initial, latest)
            (repo / 'Content').mkdir()
            (repo / 'Content/scene.umap').write_bytes(b'new level')
            missing = commit('new level')
            git('switch', '-qc', 'web-build')
            (repo / 'index.html').write_text('first')
            build1 = commit(pages_revision.subject(initial))
            (repo / 'index.html').write_text('second')
            build2 = commit(pages_revision.subject(latest))
            for revision, expected in ((first, build1), (docs, build1), (second, build2)):
                out = subprocess.check_output([sys.executable, selector, revision],
                                              cwd=repo, text=True)
                self.assertEqual(out.strip(), expected)
            result = subprocess.run([sys.executable, selector, missing],
                                    cwd=repo, text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Missing matching UE build', result.stderr)
