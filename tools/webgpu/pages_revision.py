"""Find the Mac-built web payload for exactly the UE inputs in a Git commit."""
import hashlib
import subprocess
import sys


BRANCH = 'refs/heads/web-build'
# Include the full UE project and everything read by cook.sh, prepare.mjs and
# pages.py. Blender sources are exported to Content before the engine cook.
INPUTS = (
    'Oboro.uproject', 'Source', 'Config', 'Content', 'Platforms', 'Plugins',
    'Shaders', 'Build/Wasm', 'CREDITS.md', 'Showcase/Blender/Oboro-0042.jpg',
    *('Showcase/V3/' + name + '-views.jpg' for name in ('Akaki','Tengu','Yuki','Raijin','Sakuya')),
    'web/brush.woff2', 'web/OFL.txt', 'Art/UI/Trials', 'web/trials', 'tools/stream/client',
    'tools/unreal/engine.sh', 'tools/unreal/build.sh', 'tools/unreal/cook.sh',
    'tools/webgpu/prepare.mjs', 'tools/webgpu/arrival.js',
    'tools/webgpu/pages.py', 'tools/webgpu/static_worker.py',
    'tools/webgpu/pages-analytics.js', 'tools/webgpu/pages-parts.js',
)


def git(*args, **kwargs):
    return subprocess.check_output(['git', *args], **kwargs).decode().strip()


def key(revision, cwd=None):
    # Hash Git paths, modes and blob IDs, independent of OS and sparse checkout.
    tree = subprocess.check_output(['git', 'ls-tree', '-rz', revision, '--', *INPUTS], cwd=cwd)
    if b'\tOboro.uproject\0' not in tree:
        raise SystemExit('No Oboro project in the selected source commit')
    return hashlib.sha256(tree).hexdigest()


def subject(digest):
    return 'Oboro WebGPU ' + digest


def find(tip, digest):
    # The build branch may already be ahead of a queued or re-run deployment.
    return git('log', '-1', '--format=%H', '--grep=^' + subject(digest) + '$', tip)


if __name__ == '__main__':
    digest = key(sys.argv[1])
    # CI only needs commit messages here. Checkout downloads the matched build.
    git('fetch', '--quiet', '--no-tags', '--filter=tree:0', 'origin', BRANCH)
    commit = find('FETCH_HEAD', digest)
    if not commit:
        raise SystemExit('Missing matching UE build. Run npm run pages:prepare on the build Mac '
                         'for this main commit, then re-run the failed deployment.')
    print(commit)
