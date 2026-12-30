"""Local derivatives for the character selector. Full Cycles prints remain unmodified."""
import subprocess
from spec import *
from plates import ffmpeg,dimension

def derivative(path,output,size):
    subprocess.run([ffmpeg,'-y','-loglevel','error','-nostdin','-i',path,'-vf',
                    f'scale={size}:-2:flags=lanczos,format=yuvj444p','-threads','3','-frames:v','1',
                    '-q:v','2','-update','1',output],check=True)
def make(role):
    for label,size in [('Key-Art',1672),('Close',322)]:
        image=dst(role,label)
        if 'draft' in args:image=WORK/'proof'/role/image.name
        w,h=dimension(image)
        derivative(image,SHOW/'ink'/f'{role}-{label}.jpg',min(w,size))
if __name__=='__main__':
    for n in param('role',','.join(CAST)).split(','):make(n)
