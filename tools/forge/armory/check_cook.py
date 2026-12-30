"""Verify the UE cook actually carries the assets loaded on demand by the stage.
Usage: python3 tools/forge/armory/check_cook.py [ReferencedSet.txt]
"""
from pathlib import Path
import sys

root=Path(__file__).resolve().parents[3]
path=Path(sys.argv[1]) if len(sys.argv)>1 else root/'Saved/Cooked/Wasm/Oboro/Metadata/ReferencedSet.txt'
cooked={s.strip().lower() for s in path.read_text().splitlines()}
names={'frost/sk_frostbride','frost/da_frost','maps/moonshrine'}
for key in ('sakuya','akaki','tengu','raijin'):
    names.update({'guardians/sk_'+key,'guardians/skel_'+key})
for name in ('sanctuary','spirit','ruins'):
    names.add('sculpts/da_'+name)
    assert any(k.startswith('/game/oboro/sculpts/sm_'+name+'_') for k in cooked),name
for asset in (root/'Content/Oboro/Guardians').glob('M_Ward*.uasset'):
    names.add('guardians/'+asset.stem.lower())
missing={'/game/oboro/'+a for a in names}-cooked
legacy=sorted(k for k in cooked if k.startswith('/game/oboro/sculpts/') and
              any(tag in k for tag in ('_sakuya','_akaki','_warriors','_raijin','_yuki','_tengu')))
if missing or legacy:
    raise SystemExit(f'Missing {sorted(missing)}, {len(legacy)} obsolete assets including {legacy[:4]}')
print(f'Checked {len(names)} packages plus static scenery. No legacy fighters in {path.name}.')
