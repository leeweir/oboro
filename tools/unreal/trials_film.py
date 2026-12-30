"""Cut UE viewport takes at native speed and keep the authored gameplay audio events.
Pass --guardians --capture to record and cut the new cast, or --guardians to recut.
"""
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

os.chdir(Path(__file__).resolve().parents[2])
rate = 60
# Half-open frame intervals. Music changes only on the first draw, eclipse
# and resolution so the arena ambience and score continue across edits.
cuts = [
    (5, 0, 188), (5, 296, 605), (5, 661, 763),
    (5, 1038, 1469), (6, 423, 641), (6, 1188, 1604), (6, 1640, 1796),
    (7, 709, 852), (7, 1281, 1696), (7, 2718, 3184)
]
guardians = '--guardians' in sys.argv
if guardians:
    # Same review inputs as tools/forge/armory/review.py. One continuous
    # recording per boss. Slots are separate from previous review captures.
    cuts = [
        (4, 0, 243), (4, 288, 533),
        (5, 106, 232), (5, 461, 613),
        (6, 106, 232), (6, 468, 622),
        (7, 106, 232), (7, 697, 877),
        (4, 815, 1166), (5, 1034, 1217), (6, 1186, 1360),
        (7, 1277, 1482), (4, 1790, 2262), (4, 3020, 3424)
    ]
    cuts = [(code+240, start, end) for code,start,end in cuts]
count = sum(end-start for _, start, end in cuts)
data = dict(seconds=count/rate, count=count, rate=rate, clips=[], quiet=[], dips=[], score=[])
program = iter(["Mist", "Moon", "Blood", "Mirror", "Resolve"] if guardians else ["Mist", "Moon", "Blood", "Resolve"])
next_song = next(program)
ffmpeg = os.environ.get("FFMPEG", ".tools/ffmpeg" if Path(".tools/ffmpeg").is_file() else shutil.which("ffmpeg"))
if not ffmpeg:
    raise RuntimeError("Install FFmpeg or set FFMPEG")
default = 'Showcase/Guardians-Combat/Oboro-UE.mp4' if guardians else 'Showcase/Oboro-UE-V3.mp4'
out = Path(os.environ.get("OBORO_TRAILER", default))
out.parent.mkdir(exist_ok=True, parents=True)
folder = Path('.tools/guard-combat/capture' if guardians else '.tools/trials-film')
folder.mkdir(exist_ok=True, parents=True)
if guardians and '--capture' in sys.argv:
    for code in sorted({code for code, _, _ in cuts}):
        n = max(end for key, _, end in cuts if key == code)
        print(f'Capturing trial {code-240}, {n} frames', flush=True)
        log = folder/f'{code}.log'
        with log.open('w') as fp:
            subprocess.run(['bash','tools/unreal/review.sh','-OboroFilm',f'-OboroFilmSlot={code}',
                            f'-OboroFrames={n}',f'-OboroTrial={code-240}','-NoScreenMessages'],
                           check=True,timeout=1200,stdout=fp,stderr=subprocess.STDOUT,
                           env=dict(os.environ,WIDTH='1920',HEIGHT='1080'))
        text = log.read_text()
        assert f'OBORO FILM complete {n}/{n}' in text and 'OBORO READY live=1' in text
        assert 'GUARDIAN Sakuya ready' in text and 'Fatal error' not in text
prefix = folder / 'score'
offset = 0
with tempfile.TemporaryDirectory(dir=folder) as tmp:
    frames = Path(tmp)
    for code, start, end in cuts:
        take = Path(f"Saved/Film-{code}")
        rows = list(csv.reader((take / 'sound.csv').read_text().splitlines()))
        assert rows[-1][0] == 'end' and int(rows[-1][1]) >= end and int(rows[-1][2]) == rate
        for i in range(start, end):
            source = take / f'{i:05d}.jpg'
            if not source.stat().st_size:
                raise RuntimeError('Missing frame ' + str(source))
            (frames / f'{offset+i-start:05d}.jpg').symlink_to(source.resolve())
        for kind, index, name, *values in rows[:-1]:
            if not start <= int(index) < end:
                continue
            t = (offset+int(index)-start)/rate
            if kind == 'fx':
                data['clips'].append([t, name, *map(float, values)])
            elif kind == 'quiet':
                data['quiet'].append([t, int(name)])
            elif kind == 'dip':
                data['dips'].append(t)
            elif kind == 'song' and name == next_song:
                data['score'].append([t, name])
                next_song = next(program, None)
        offset += end-start
    assert next_song is None and offset == count
    prefix.with_suffix('.json').write_text(json.dumps(data, indent=1))
    subprocess.run([sys.executable, 'tools/score.py', str(prefix)], check=True)
    subprocess.run([
        ffmpeg, '-hide_banner', '-nostdin', '-loglevel', 'warning', '-y',
        '-framerate', str(rate), '-i', str(frames / '%05d.jpg'), '-i', str(prefix.with_suffix('.wav')),
        '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,'
               f'format=yuv420p,fade=t=out:start_frame={count-29}:nb_frames=28',
        '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-threads', '9', '-colorspace', 'bt709',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k',
        '-movflags', '+faststart', '-metadata', 'title=胧月 叁 · 百鬼夜行 | 修罗试炼',
        '-metadata', 'comment=Unreal Engine 5.9 gameplay, four fixed-step takes' if guardians
        else 'comment=Unreal Engine 5.9 gameplay, three fixed-step takes', str(out)
    ], check=True)
print(out, count, 'frames', len(data['clips']), 'sound events', data['score'])
