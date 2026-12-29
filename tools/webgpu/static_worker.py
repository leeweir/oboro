"""Attach the Pages reader to UE's worker without rewriting any UE branch."""
import re

# Only depend on the function contract, never the spelling of a local statement,
# indentation, or the closing brace of a nested stream reader.
_FETCH = re.compile(
    r'\basync\s+function\s+fetchWhole\s*\(\s*key\s*,\s*entry\s*,\s*url\s*,\s*'
    r'load\s*=\s*loads\s*\.\s*get\s*\(\s*key\s*\)\s*,?\s*\)\s*\{'
)
_HOOK = """
  if (entry.parts?.[0]?.sha256) return oboroFetchParts(entry, url, load?.abort?.signal);
"""


def patch_worker(worker, reader):
    if ('oboroFetchParts' in worker or len(_FETCH.findall(worker)) != 1
            or not re.search(r'\bfunction\s+typeOf\s*\(', worker)
            or 'async function oboroFetchParts(' not in reader):
        raise ValueError('Unrecognized UE service worker. Check fetchWhole, typeOf and the Pages reader before publishing.')
    return _FETCH.sub(lambda m: m.group() + _HOOK, worker) + '\n' + reader.rstrip() + '\n'
