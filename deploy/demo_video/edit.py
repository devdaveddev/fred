"""Cut the recording into scenes, add captions, the Kokoro voice and generated music. Usage:
python3 edit.py VOICE_DIR REC_DIR OUT.mp4"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

from scenes import SCENES

VOICE, REC, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
WORK = REC / "edit"
WORK.mkdir(exist_ok=True)
FONT = "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf"
CAPTION = {sid: cap for sid, cap, _ in SCENES}
VDUR = json.loads((VOICE / "durations.json").read_text())
LEAD = 0.35  # voice starts this long after the cut
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]


def ff(*args: str) -> None:
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


def txt(name: str, s: str) -> str:
    p = WORK / f"{name}.txt"
    p.write_text(s)
    return str(p)


def caption_filters(sid: str, d: float) -> str:
    cap = txt(f"cap_{sid}", CAPTION[sid])
    note = txt("note", "Local build · fictional company data")
    a = f"if(lt(t,0.5),t/0.5,if(gt(t,{d - 0.5:.2f}),max(0,({d:.2f}-t)/0.5),1))"
    return (f"drawtext=fontfile={BOLD}:textfile={cap}:fontsize=34:fontcolor=white:box=1:boxcolor=0x0b0b10@0.78:"
            f"boxborderw=20:x=56:y=h-118:alpha='{a}',"
            f"drawtext=fontfile={FONT}:textfile={note}:fontsize=20:fontcolor=white@0.55:x=w-tw-36:y=28")


def card(name: str, title: str, sub: str, d: float, voice: Path | None) -> Path:
    out = WORK / f"{name}.mp4"
    t, s = txt(f"{name}_t", title), txt(f"{name}_s", sub)
    vf = (f"drawtext=fontfile={BOLD}:textfile={t}:fontsize=120:fontcolor=white:x=(w-tw)/2:y=h/2-130,"
          f"drawtext=fontfile={FONT}:textfile={s}:fontsize=36:fontcolor=0xa3a0ff:x=(w-tw)/2:y=h/2+40,"
          f"fade=in:st=0:d=0.6,fade=out:st={d - 0.6:.2f}:d=0.6")
    audio = ["-i", str(voice)] if voice else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    af = f"[1:a]aresample=48000,adelay={int(LEAD * 1000)}:all=1,apad,atrim=0:{d:.2f}[a]"
    ff("-f", "lavfi", "-i", f"color=c=0x050506:s=1920x1080:r=30:d={d:.2f}", *audio,
       "-filter_complex", f"[0:v]{vf}[v];{af}", "-map", "[v]", "-map", "[a]", "-t", f"{d:.2f}", *ENC, str(out))
    return out


def build_raw() -> Path:
    """Screencast frames (wall-clock timestamps) -> a constant 30 fps video whose t=0 is the recorder's T0."""
    out = REC / "raw.mp4"
    frames = json.loads((REC / "frames.json").read_text())
    lines = ["ffconcat version 1.0"]
    times = [0.0] + [t for t, _ in frames[1:]]  # the first frame stands in from t=0
    for (t, name), nxt in zip(frames, times[1:] + [times[-1] + 1.0]):
        lines += [f"file '{REC / 'frames' / name}'", f"duration {max(nxt - max(t, 0.0), 0.001):.3f}"]
    lines.append(f"file '{REC / 'frames' / frames[-1][1]}'")
    (WORK / "frames.ffconcat").write_text("\n".join(lines) + "\n")
    ff("-f", "concat", "-safe", "0", "-i", str(WORK / "frames.ffconcat"), "-vf", "fps=30,format=yuv420p",
       "-c:v", "libx264", "-preset", "fast", "-crf", "16", str(out))
    return out


def segment(i: int, m: dict) -> Path:
    sid, d = m["id"], m["end"] - m["start"]
    out = WORK / f"seg{i:02d}_{sid}.mp4"
    vf = (f"scale=1920:1080:flags=lanczos,fps=30,{caption_filters(sid, d)},"
          f"fade=in:st=0:d=0.3,fade=out:st={d - 0.3:.2f}:d=0.3")
    af = f"[1:a]aresample=48000,adelay={int(LEAD * 1000)}:all=1,apad,atrim=0:{d:.2f}[a]"
    ff("-ss", f"{m['start']:.2f}", "-t", f"{d:.2f}", "-i", str(REC / "raw.mp4"), "-i", str(VOICE / f"{sid}.wav"),
       "-filter_complex", f"[0:v]{vf}[v];{af}", "-map", "[v]", "-map", "[a]", "-t", f"{d:.2f}", *ENC, str(out))
    return out


def music(seconds: float, path: Path, sr: int = 48000) -> None:
    """A calm generated bed: a slow four-chord pad, a soft bass and a sparse plucked arpeggio, with echoes."""
    n = int(seconds * sr)
    t = np.arange(n) / sr
    hz = lambda midi: 440 * 2 ** ((midi - 69) / 12)  # noqa: E731
    chords = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 67]]  # Cmaj7 Am7 Fmaj7 G
    bar = 8.0
    out = np.zeros(n)
    for k in range(int(seconds / bar) + 1):
        ch = chords[k % 4]
        s0, s1 = int(k * bar * sr), min(n, int((k * bar + bar + 2) * sr))
        if s0 >= n:
            break
        tt = t[s0:s1] - k * bar
        env = np.minimum(1, tt / 2.0) * np.clip((bar + 2 - tt) / 2.5, 0, 1)
        for note in ch:
            f = hz(note)
            out[s0:s1] += env * 0.05 * (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * (f + 0.7) * tt))
        fb = hz(ch[0] - 24)
        out[s0:s1] += env * 0.07 * np.sin(2 * np.pi * fb * tt)
        for j in range(8):  # one pluck per beat, rising through the chord
            p0 = int((k * bar + j * 1.0 + 0.5) * sr)
            if p0 >= n:
                break
            pl = np.arange(min(int(1.6 * sr), n - p0)) / sr
            f = hz(ch[[0, 1, 2, 3, 2, 1, 3, 2][j]] + 12)
            out[p0:p0 + len(pl)] += 0.035 * np.exp(-pl * 3.2) * (np.sin(2 * np.pi * f * pl)
                                                                + 0.25 * np.sin(4 * np.pi * f * pl))
    for delay, g in ((0.29, 0.35), (0.53, 0.2), (0.91, 0.1)):  # cheap room
        dsm = int(delay * sr)
        out[dsm:] += g * out[:-dsm]
    fade = int(3 * sr)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    out = out / np.abs(out).max() * 0.5
    right = np.concatenate([np.zeros(int(0.012 * sr)), out])[:n]
    sf.write(path, np.stack([out, right], 1), sr)


def main() -> None:
    marks = [m for m in json.loads((REC / "marks.json").read_text()) if not m["id"].startswith("_")]
    build_raw()
    parts = [card("open", "fred.", "An analyst team in software · 5-minute demo", 3.5, None)]
    parts += [segment(i, m) for i, m in enumerate(marks)]
    parts.append(card("close", "fred.", "fred-ejps.onrender.com", VDUR["outro"]["dur"] + 2.2, VOICE / "outro.wav"))
    lst = WORK / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    joined = WORK / "joined.mp4"
    ff("-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined))
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  str(joined)], capture_output=True, text=True).stdout)
    bed = WORK / "music.wav"
    music(total, bed)
    # music sits under the voice and ducks while it speaks; whole mix normalised for online video
    fc = ("[0:a]asplit=2[vo][sc];[1:a]volume=0.1[m];"
          "[m][sc]sidechaincompress=threshold=0.015:ratio=4:attack=40:release=700[duck];"
          "[vo][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    ff("-i", str(joined), "-i", str(bed), "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
       "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT))
    print(f"{OUT}  {total / 60:.0f}:{total % 60:04.1f}")


if __name__ == "__main__":
    main()
