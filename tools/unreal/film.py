"""Assemble the stills and recorded UE audio events. Run after -OboroReview -OboroFilm."""
from pathlib import Path
import csv, json, os, shutil, subprocess, sys

root = Path(__file__).resolve().parents[2]
os.chdir(root)
slot = int(os.environ.get("OBORO_FILM_SLOT",0))
frames = Path(f"Saved/Film-{slot}" if slot>0 else "Saved/Film")
prefix = frames / "score"
# An inspection reel can cut between synchronized viewpoints of the same run.
images = Path(os.environ.get("OBORO_FILM_SOURCE", frames))
width = int(os.environ.get("OBORO_FILM_WIDTH", "0"))
scale = (f"w={width}:h=-2:flags=lanczos:" if width else "") + "in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709"
quality = str(int(os.environ.get("OBORO_FILM_CRF", "16")))
limit = int(os.environ.get("OBORO_FILM_MBPS", "0"))
vbv = ["-maxrate", f"{limit}M", "-bufsize", f"{limit * 2}M"] if limit else []
title = os.environ.get("OBORO_FILM_TITLE", "胧月 叁 · 修罗试炼 | Unreal Engine 5.9")
ffmpeg = os.environ.get("FFMPEG", ".tools/ffmpeg" if Path(".tools/ffmpeg").exists() else shutil.which("ffmpeg"))
if not ffmpeg:
    raise RuntimeError("Install FFmpeg or set FFMPEG")
rows = list(csv.reader((frames / "sound.csv").read_text().splitlines()))
assert rows[-1][0] == "end"
count, rate = map(int, rows[-1][1:])
assert count > 0 and rate > 0
data = dict(seconds=count / rate, count=count, rate=rate, clips=[], quiet=[], dips=[], score=[])
for i in range(count):
    shot = images / f"{i:05d}.jpg"
    assert shot.exists() and shot.stat().st_size > 0, shot
for kind, index, name, *values in rows[:-1]:
    t = int(index) / rate
    if t >= data["seconds"]:
        continue
    if kind == "song":
        data["score"].append([t, name])
    elif kind == "quiet":
        data["quiet"].append([t, int(name)])
    elif kind == "dip":
        data["dips"].append(t)
    elif kind == "fx":
        data["clips"].append([t, name, *map(float, values)])
    else:
        raise ValueError(kind)
prefix.with_suffix(".json").write_text(json.dumps(data, indent=1))
print(data["score"], len(data["clips"]), "effects", count, "frames")
subprocess.run([sys.executable,"tools/score.py",str(prefix)], check=True)
out = Path(os.environ.get("OBORO_MOVIE", "Showcase/Oboro-UE.mp4"))
out.parent.mkdir(exist_ok=True, parents=True)
subprocess.run([ffmpeg, "-hide_banner", "-loglevel","warning","-nostdin", "-y",
    "-framerate", str(rate), "-i", str(images / "%05d.jpg"), "-i", str(prefix.with_suffix(".wav")),
    "-frames:v", str(count), "-vf",f"scale={scale},format=yuv420p",
    "-c:v", "libx264", "-preset","fast","-crf",quality,*vbv,"-threads","9",
    "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
    "-c:a","aac","-b:a","256k","-movflags","+faststart",
    "-metadata","title="+title,"-metadata","comment=Unreal Engine game viewport · fixed-step rehearsal", str(out)], check=True)
print(out.resolve())
