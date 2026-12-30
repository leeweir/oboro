"""Two synchronous viewpoints and an alternate outcome from native UE.
The short reel changes only camera. It neither drops frames nor retimes a hit.
"""
import os,sys,tempfile,shutil,subprocess as sp
from pathlib import Path

root=Path(__file__).resolve().parents[3]
os.chdir(root)
base=int(os.environ.get('FROST_BASE',220))
out=Path('Showcase/Yuki-Combat')
out.mkdir(exist_ok=True,parents=True)
def slot(offset):return root/'Saved'/f'Film-{base+offset}'
def still(offset,frame,name):
    shutil.copyfile(slot(offset)/f'{frame:05d}.jpg',out/('Yuki-UE-'+name+'.jpg'))

def encode(what,take,folder,stem,maxrate):
    env=dict(os.environ,OBORO_FILM_SLOT=str(base+take),OBORO_FILM_SOURCE=str(folder),
        OBORO_MOVIE=str(out/('Yuki-UE-'+stem+'.mp4')),OBORO_FILM_WIDTH='1920',
        OBORO_FILM_TITLE='胧月 · 霜华  /  '+what+'  /  UE 5.9',
        OBORO_FILM_CRF='17',OBORO_FILM_MBPS=str(maxrate))
    sp.run([sys.executable,'tools/unreal/film.py'],check=True,env=env)
def game():
    encode('修罗试炼',0,slot(0),'Gameplay',13)
    still(0,132,'Intro')
    still(0,981,'Parry')
    still(0,1284,'Winter')

def solo():
    encode('双扇收势',6,slot(6),'Reversal',20)
    still(6,741,'Blade')
    still(6,752,'Whitefall')
def verify_stem(take):
    # Every simulated pose, including free strands, must be bit-identical.
    stream=(slot(take)/'frost.f32').read_bytes()
    with (slot(0)/'frost.f32').open('rb') as native:
        if not stream or stream!=native.read(len(stream)):
            raise ValueError('Angle '+str(take)+' differs from the uncut match')
    rows=(slot(take)/'sound.csv').read_text().splitlines()
    original=(slot(0)/'sound.csv').read_text().splitlines()
    if rows[:-1]!=original[:len(rows)-1]:
        raise ValueError('Mismatched combat cues in angle '+str(take))
    return int(rows[-1].split(',')[1])
def close():
    count={k:verify_stem(k) for k in range(1,6)}
    # Cut on changes of momentum. Keep the fox's dash in profile, and stay
    # with the counter long enough to see both wrists and sleeves settle.
    cuts=[(0,2),(47,1),(169,2),(295,5),(383,4),(520,3),
          (654,5),(755,3),(1005,4),(1216,5),(1331,3)]
    # Duplicate filenames via temporary symlinks, never recompress the JPEGs.
    with tempfile.TemporaryDirectory(prefix='camera-',dir='Intermediate/Frost') as folder:
        for (a,k),(b,_) in zip(cuts,cuts[1:]+[(count[3],0)]):
            assert a<b<=count[k]
            for i in range(a,b):
                file=f'{i:05d}.jpg'
                (Path(folder)/file).symlink_to(slot(k)/file)
        encode('雪女近景',3,folder,'Motion',25)
    still(1,146,'Close')
    still(2,36,'Hair')
    still(3,610,'Fans')
    still(3,1468,'Ice')
def silk():
    # Show both sides at half speed with one source frame per output frame.
    start=1216
    end=verify_stem(3)
    assert end==verify_stem(5) and end>start
    still(3,1282,'Rise')
    still(5,1305,'Silk')
    ff=os.environ.get('FFMPEG','.tools/ffmpeg' if Path('.tools/ffmpeg').is_file() else 'ffmpeg')
    cmd=[ff,'-nostdin','-hide_banner','-loglevel','warning','-y']
    for angle in (3,5):
        cmd+=['-framerate','30','-start_number',str(start),'-i',slot(angle)/'%05d.jpg']
    scale=('crop=1280:1440:640:0,scale=960:1080:flags=lanczos:in_range=pc:out_range=tv:'
           'in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p')
    graph=(f'[0:v]{scale}[a];[1:v]{scale}[b];[a][b]hstack,'
           'drawbox=x=958:y=0:w=4:h=ih:color=0x0a0f15:t=fill[out]')
    sp.run(cmd+['-filter_complex',graph,'-map','[out]','-an','-frames:v',str(end-start),
        '-c:v','libx264','-pix_fmt','yuv420p','-threads','8','-preset','fast','-crf','17',
        '-maxrate','16M','-bufsize','24M','-colorspace','bt709','-color_primaries','bt709',
        '-color_trc','bt709','-movflags','+faststart','-metadata','title=霜华 · 衣发对照  /  UE 5.9  /  ½×',
        out/'Yuki-UE-Silk.mp4'],check=True)
def browser():
    src=Path(os.environ.get('BROWSER_RECORDING','.tools/atelier-yuki/webship'))
    ff=os.environ.get('FFMPEG','.tools/ffmpeg' if Path('.tools/ffmpeg').is_file() else 'ffmpeg')
    # Preserve variable frame timestamps and the live stereo WebAudio capture.
    sp.run([ff,'-nostdin','-y','-hide_banner','-loglevel','warning','-i',src/'Oboro-Browser.mp4',
        '-map','0:v:0','-map','0:a:0','-fps_mode','passthrough','-c:v','libx264','-crf','18','-threads','9',
        '-maxrate','12M','-bufsize','18M','-preset','fast','-pix_fmt','yuv420p','-c:a','copy',
        '-map_metadata','-1','-metadata','title=胧月 · 雪女  /  Chrome  /  UE WebGPU',
        '-movflags','+faststart',out/'Yuki-WebGPU.mp4'],check=True)
    shutil.copyfile(src/'Duel.oboro',out/'Yuki-Web.oboro')
    shutil.copyfile(src/'04-Oni.jpg',out/'Yuki-Web.jpg')

if __name__=='__main__':
    jobs={'game':game,'solo':solo,'close':close,'silk':silk,'browser':browser}
    for task in sys.argv[1:] or jobs:jobs[task]()
