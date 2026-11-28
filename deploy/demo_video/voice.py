"""Kokoro (local) voiceover, synthesised sentence by sentence so the recorder can cue actions to each sentence.
Writes one wav per scene to OUT and durations.json: {scene: {"dur": seconds, "cues": [sentence start, ...]}}."""
import json
import os
import re
import sys

os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
from kokoro import KPipeline  # noqa: E402

from scenes import SCENES  # noqa: E402

SR, GAP = 24000, 0.32  # pause between sentences


def sentences(text: str) -> list[str]:
    return re.split(r"(?<=[.!?])\s+", text.strip())


if __name__ == "__main__":
    OUT = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    p = KPipeline(lang_code="a")
    meta = {}
    for sid, _, text in SCENES:
        parts, cues, t = [], [], 0.0
        for s in sentences(text):
            a = np.concatenate([np.asarray(x) for _, _, x in p(s, voice="af_heart", speed=1.0)])
            cues.append(round(t, 3))
            parts += [a, np.zeros(int(GAP * SR), dtype=a.dtype)]
            t += len(a) / SR + GAP
        audio = np.concatenate(parts[:-1])
        sf.write(f"{OUT}/{sid}.wav", audio, SR)
        meta[sid] = {"dur": round(len(audio) / SR, 2), "cues": cues}
        print(sid, meta[sid]["dur"], cues, flush=True)
    json.dump(meta, open(f"{OUT}/durations.json", "w"), indent=1)
    print("total", round(sum(m["dur"] for m in meta.values()), 1))
