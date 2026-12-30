"""Export portable copies of the project's packed Blender 5.x files.

Run with Python 3.14+ after a fresh bake. Packed textures and appended library
records can retain the original absolute location even after Blender's Make
Paths Relative. Convert just those local path strings, without moving any DNA
fields or touching the texture bytes. Refuse unrecognised containers and paths.
"""
from compression import zstd
from pathlib import Path
import argparse
import os
import re
import struct

root=Path(__file__).resolve().parents[2]
art=root/'Art/Sculpt'
home=Path.home()
locations=sorted({os.fsencode(root),os.fsencode(home)},key=len,reverse=True)
strings=re.compile(b'(?<=\x00)(?:'+b'|'.join(map(re.escape,locations))+b')[^\x00]{0,1023}(?=\x00)')


def portable(source):
    data=source.read_bytes()
    total,flags,magic=struct.unpack('<IBI',data[-9:])
    assert magic==0x8f92eab1 and flags==0
    table=len(data)-17-total*8
    assert table>=0 and struct.unpack_from('<II',data,table)==(0x184d2a5e,total*8+9)
    original=zstd.decompress(data)
    updated=bytearray(original)
    count=0
    for match in strings.finditer(original):
        path=Path(os.fsdecode(match[0]))
        if path==home:
            target=b'//'
        else:
            assert root in path.parents and path.is_file(),path
            target=b'//'+os.fsencode(os.path.relpath(path,art))
            assert (art/os.fsdecode(target[2:])).resolve()==path
        assert len(target)<=len(match[0])
        updated[match.start():match.end()]=target.ljust(len(match[0]),b'\x00')
        count+=1
    assert not any(path in updated for path in locations)
    assert len(updated)==len(original)
    if not count:
        return data,0

    # Preserve seekable zstd frames and the original uncompressed offsets.
    pos=off=0
    blocks=[]
    index=[]
    for size,unpacked in struct.iter_unpack('<II',data[table+8:-9]):
        frame=data[off:off+size]
        raw=original[pos:pos+unpacked]
        assert raw==zstd.decompress(frame)
        newraw=bytes(updated[pos:pos+unpacked])
        if raw!=newraw:
            frame=zstd.compress(newraw,level=5)
        blocks.append(frame)
        index.append(struct.pack('<II',len(frame),unpacked))
        off+=size
        pos+=unpacked
    assert pos==len(original) and off==table
    target=b''.join(blocks)+data[table:table+8]+b''.join(index)+data[-9:]
    assert zstd.decompress(target)==updated
    return target,count


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=root/'.tools/portable/Art/Sculpt')
    output=parser.parse_args().out.resolve()
    if output==art:
        raise SystemExit('Choose a separate destination and verify the export in Blender first.')
    output.mkdir(parents=True,exist_ok=True)
    for scene in sorted(art.glob('*.blend')):
        target,count=portable(scene)
        (output/scene.name).write_bytes(target)
        print(scene.name,count,'paths remapped',len(target),'bytes')
