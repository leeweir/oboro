"""Naming and dimension manifest, imported by Blender and standalone QC tools."""
import sys,math
from pathlib import Path
BASE=Path(__file__).resolve().parents[3]
ART=BASE/'Art/Studies/Guardians-02'
SHOW=BASE/'Showcase/Guardians-02'
WORK=BASE/'.tools/atelier-guardians'
DRAFT=WORK/'build'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
def param(name,default=None):
    return args[args.index(name)+1] if name in args else default
CAST=['Akaki','Tengu','Raijin','Sakuya']
ROLES={'Akaki':'镜界 · 赤鬼武者','Tengu':'风葬 · 鸦天狗','Raijin':'万钧 · 雷公','Sakuya':'月影 · 朔夜'}
LABEL={'hero':'Duel','studio':'Atelier','relics':'Relics','guard':'Guard'}
DESC={'hero':'雨夜定妆','studio':'本体转台','relics':'装备陈列','guard':'持械转台'}
FRAMES=216
FPS=24
SEED=1936
CARDINALS={'Front':1,'Profile':55,'Back':109,'Reverse':163}
def paths(role,variant,source=DRAFT):
    return source/role/(role+'-'+LABEL[variant]+'.blend')
def dst(role,label,ext='.png'):return SHOW/role/(role+'-'+label+ext)
def ratio(size,asp):
    w=round(size*min(1,asp)/2)*2
    h=round(size*min(1,1/asp)/2)*2
    return (w,h)
def turns(role,variant):
    return WORK/'frames'/role/variant
def standard(role,variant):
    # (key, display label, maximum dimension, samples per pixel)
    hero=[('hero','Key-Art',3000,72),('bust','Portrait',2200,54),('mask','Close',2100,56),
          ('grip','Grip',1980,48),('duel','Duel',2688,48)]
    custom={
        'Akaki':[('coin','Crest',1976,48),('axe','Votive',2016,44)],
        'Tengu':[('plume','Plume',2112,56),('fan','Fan',2072,50)],
        'Raijin':[('thunder','Thunder',2208,54),('knot','Knot',2024,48)],
        'Sakuya':[('reverse','Player',2660,58),('kasa','Kasa',2024,54)]}
    if variant=='hero':return hero+custom[role]
    if variant=='studio':
        photos=[('0',k,2048,36) for k in CARDINALS]
        if role=='Sakuya':photos.append(('thread','Embroidery',2192,56))
        return photos
    if variant=='guard':return [('guard','Guard-'+k,2220,32) for k in CARDINALS]
    if variant=='relics':return [('display','Catalog',2840,48)]
    raise ValueError(variant)
