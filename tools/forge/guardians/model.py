"""One fresh Blender process per guardian and pose. See README for production recipes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
from finish import *
import importlib
from lighting import *
def run():
    phase('begin',args)
    model=importlib.import_module(role.lower())
    model.create()
    phase('Built')
    if 'bare' in args:
        inspect_scene()
        return
    import raindrops
    raindrops.cling()
    if 'night' in args:
        import garden
        garden.film(model)
    else:setup()
    cams=optics(model)
    inspect_scene()
    if 'save' in args:
        import bindery
        bindery.save(model,cams)
    preview(cams)
if __name__=='__main__':run()
