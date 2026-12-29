"""Rebuild Vvoice with no recordings or Vvoice Classic anchors. Never overwrite saved profiles."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from freevoice import Voices
from vvoice import weights_path
from design import probe, refine, center, smooth_codes, CALIBRATION
import numpy as np


def rebuild(engine, seed):
    _, z, b, c = probe(engine, seed)
    v = refine(z, b)
    vectors = [b]
    for text in CALIBRATION:
        x, _ = engine.speak(text, v, 1623, c, 0.705)
        vectors.append(engine.extract_speaker_emb(x, 48000))
    return v, c, center(vectors)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "new-profiles")
    out.mkdir(parents=True, exist_ok=False)
    engine = Voices(weights_path())
    profiles = {}
    for seed in [93559, 93535]:
        v, c, mid = profiles[seed] = rebuild(engine, seed)
        np.savez_compressed(out / f"{seed}.npz", v=v, c=c, center=mid)
        with np.load(ROOT / "profiles" / f"{seed}.npz", allow_pickle=False) as old:
            print(
                seed,
                "max vector difference",
                np.max(abs(old["v"] - v)),
                "matching codes",
                np.array_equal(old["c"], c),
            )
    codes = smooth_codes(engine, profiles[93559][0], profiles[93535])
    name = "93559-smooth.npy"
    np.save(out / name, codes)
    print(
        "An smooth, matching codes",
        np.array_equal(np.load(ROOT / "profiles" / name), codes),
    )


if __name__ == "__main__":
    main()
