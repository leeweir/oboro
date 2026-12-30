"""Output names, camera gates and turntable timings for 霜华."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
ART = ROOT / 'Art/Studies/Yuki-02'
SHOW = ROOT / 'Showcase/Yuki-02'
WORK = ROOT / '.tools/atelier-yuki'
NAMES = {'hero': 'Yuki-Frostbride','studio': 'Yuki-Atelier','relics': 'Yuki-Relics'}
# Camera id, frame, image suffix, width, height, maximum samples.
SHOTS = {
    'hero': [
        ('hero', 1, 'Key-Art', 2048, 2560, 72),
        ('close', 1, 'Close', 2048, 2048, 70),
        ('wide', 1, 'Duel', 2560, 1440, 60),
        ('mask', 1, 'Kintsugi', 1536, 1664, 60),
        ('obi', 1, 'Obi', 1440, 1760, 50),
        ('trim', 1, 'Embroidery', 1440, 1728, 50),
        ('fan', 1, 'Fan', 2016, 1376, 48),
        ('bust', 1, 'Portrait', 1680, 2100, 60),
    ],
    'studio': [
        ('0', 1, 'Front', 1200, 2112, 48),
        ('0', 55, 'Profile', 1200, 2112, 48),
        ('0', 109, 'Back', 1200, 2112, 48),
        ('0', 163, 'Reverse', 1200, 2112, 44),
        ('hero', 1, 'Atelier', 1320, 1980, 54),
    ],
    'relics': [('catalog', 1, 'Catalog', 2400, 1600, 54)]
}
FPS=24
LENGTH=216
def path(which):
    return ART / (NAMES[which]+'.blend')
