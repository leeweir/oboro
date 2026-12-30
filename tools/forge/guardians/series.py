"""Four Cycles cameras in sync. Preserve the entire image and the original timing."""
from spec import *
from plates import cmd,dimension,verify

order=['Sakuya','Akaki','Tengu','Raijin']
def pair(parts,gap,width):
    # Round all sizes to even values for H.264 chroma subsampling.
    x=width-gap
    h=x/sum(parts)
    w0=2*round(parts[0]*h/2)
    return [(w0,2*round(h/2)),(x-w0,2*round(h/2))]
def layout(ratios,variant):
    if variant=='studio':
        h=1116
        return [4],[(round(h*r/2)*2,h) for r in ratios]
    width=3200 if variant in ('poster','faces') else 2776
    return [2,2],pair(ratios[:2],10,width)+pair(ratios[2:],10,width)
def program(variant):
    movie=variant not in ('poster','faces')
    title={'guard':'Four-Guards','studio':'Four-Atelier','poster':'Four-Characters','faces':'Four-Faces'}[variant]
    source=[];ratios=[]
    for name in order:
        if movie:
            folder=turns(name,variant)
            path=folder/'0001.png'
            source+=['-framerate',FPS,'-threads',2,'-start_number',1,'-i',folder/'%04d.png']
        else:
            path=dst(name,'Close' if variant=='faces' else 'Key-Art')
            if not path.is_file() and 'draft' in args:path=WORK/'proof'/name/path.name
            source+=['-i',path]
        w,h=dimension(path)
        ratios.append(w/h)
    group,sizes=layout(ratios,variant)
    filters=[];indices=[];i=0
    top=0
    for number in group:
        left=0
        for j in range(number):
            w,h=sizes[i]
            filters.append(f'[{i}:v]scale={w}:{h}:flags=lanczos,setsar=1,format=gbrp[v{i}]')
            indices.append(f'{left}_{top}')
            left+=w+10
            i+=1
        top+=h+10
    stack=''.join('[v%d]'%n for n in range(len(sizes)))+'xstack=inputs=4:fill=0x101a24:layout='+'|'.join(indices)
    if movie:
        stack+=',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
    else:
        stack+=',format=rgb24'
    filters.append(stack+'[full]')
    dest=SHOW/(title+('.mp4' if movie else '.png'))
    if 'draft' in args:dest=WORK/dest.name
    stage=dest.with_suffix('.stage'+dest.suffix)
    inc=[*source,'-filter_complex',';'.join(filters),'-map','[full]']
    if movie:
        cmd(*inc,'-frames:v',FRAMES,'-an','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
             '-c:v','libx264','-threads',5,'-crf',15,'-preset','medium','-g',24,'-movflags','+faststart',stage)
        verify(stage)
    else:
        cmd(*inc,'-frames:v',1,'-update',1,stage)
        assert dimension(stage)==(left-10,top-10)
    stage.replace(dest)
    print('Saved',dest,left-10,top-10)
if __name__=='__main__':
    for label in param('kind','poster,faces,guard,studio').split(','):program(label)
