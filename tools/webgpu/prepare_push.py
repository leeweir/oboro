"""Local, opt-in pre-push build. Never stage files in the developer's index."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from check_publish import validate
from pages_revision import BRANCH, find, git, key, subject


ROOT = Path(__file__).resolve().parents[2]
REMOTE = re.compile(r'(?:git@github\.com:|https://github\.com/|ssh://git@github\.com/)leeweir/oboro(?:\.git)?/?', re.I)


def run(*command, **kwargs):
    subprocess.run(command, check=True, **kwargs)


def build(revision, folder):
    # Build the commit being pushed, never unstaged files in the artist's project.
    project = folder / 'Oboro'
    project.mkdir()
    with subprocess.Popen(['git', 'archive', '--format=tar', revision], stdout=subprocess.PIPE) as archive:
        run('tar', '-xf', '-', '-C', project, stdin=archive.stdout)
        if archive.wait():
            raise SystemExit('Could not export Oboro source')
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.setdefault('WASM_EMSDK_ROOT', str(ROOT / '.tools/emsdk'))
    env['BUILD_FLAVOUR'] = 'Shipping'
    env['OBORO_ARCHIVE'] = str(project / 'Build/Web')
    if not (Path(env['WASM_EMSDK_ROOT']) / 'emsdk_env.sh').is_file():
        raise SystemExit('Set WASM_EMSDK_ROOT to the Emscripten SDK used by UE 5.9')
    for script in ('build', 'cook'):
        run('bash', f'tools/unreal/{script}.sh', cwd=project, env=env)
    run(sys.executable, 'tools/webgpu/pages.py', '--out', folder / 'site', cwd=project, env=env)


def publish(folder, digest, parent, previous=None):
    validate(folder / 'site')
    # Build a separate linear history using a temporary index. Only the verified
    # site goes into the web branch. Git reuses the previous generation's blobs.
    gitdir = git('rev-parse', '--absolute-git-dir')
    env = dict(os.environ, GIT_DIR=gitdir, GIT_WORK_TREE=str(folder),
               GIT_INDEX_FILE=str(folder / 'index'))

    def index(*args):
        return git(*args, cwd=folder, env=env)

    index('read-tree', '--empty')
    index('add', '-f', '--', 'site')
    # The first deployment can be seeded with the verified pre-migration build.
    if previous:
        validate(previous)
        if parent:
            raise ValueError('Can only seed the first deployment')
        shutil.copytree(previous, folder / 'previous')
        index('add', '-f', '--', 'previous')
    else:
        source = parent or index('write-tree')
        index('read-tree', '--prefix=previous/', source + ':site')
    parents = ['-p', parent] if parent else []
    commit = index('commit-tree', index('write-tree'), *parents, '-m', subject(digest))
    # No forced updates. A simultaneous publisher can only make this push fail.
    run('git', 'push', '--no-follow-tags', 'origin', commit + ':' + BRANCH)
    print('Web build published:', commit, flush=True)


def prepare(revision):
    if not REMOTE.fullmatch(git('remote', 'get-url', '--push', 'origin')):
        raise SystemExit('The publishing remote must be leeweir/oboro')
    revision = git('rev-parse', '--verify', '--end-of-options', revision + '^{commit}')
    digest = key(revision)
    parent = None
    if git('ls-remote', '--heads', 'origin', BRANCH):
        git('fetch', '--quiet', '--no-tags', 'origin', BRANCH)
        parent = git('rev-parse', 'FETCH_HEAD')
        match = find(parent, digest)
        if match:
            print('Reusing verified web build', match)
            return
    print('Packaging UE for', revision, flush=True)
    (ROOT / '.tools').mkdir(exist_ok=True)
    with TemporaryDirectory(prefix='publish-', dir=ROOT / '.tools') as tmp:
        folder = Path(tmp)
        build(revision, folder)
        publish(folder, digest, parent)


if __name__ == '__main__':
    os.chdir(ROOT)
    prepare(sys.argv[1] if len(sys.argv) > 1 else 'HEAD')
