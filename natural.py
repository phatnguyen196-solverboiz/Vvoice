"""Stable voice selection and speech preparation, offline. No learned MOS/ASR dependencies."""

from pathlib import Path
import numpy as np
from design import unit, synthetic_profile, smooth_codes
from phrasing import levels, assemble
from vieneu_utils.core_utils import babble_suspect, max_expected_frames

ROOT = Path(__file__).resolve().parent


def profile(engine, seed, family):
    if family == "classic":
        from random_voice import draw

        v, c, _ = draw(engine, seed)
        return v, c, unit(v)
    if family == "smooth":
        v, _, mid = profile(engine, seed, "new")
        saved = ROOT / "profiles" / f"{seed}-smooth.npy"
        if saved.is_file():
            codes = np.load(saved, allow_pickle=False)
        else:
            helper = profile(engine, 93535 if seed != 93535 else 93559, "new")
            codes = smooth_codes(engine, v, helper)
        return v, codes, mid
    if family != "new":
        raise ValueError("Chọn chế độ tạo giọng.")
    path = ROOT / "profiles" / f"{int(seed)}.npz"
    if path.exists():
        with np.load(path, allow_pickle=False) as f:
            return f["v"], f["c"], unit(f["center"])
    return synthetic_profile(engine, seed)


def diagnostics(x, part):
    energy, level, a, b = levels(x)
    env = energy[a // 240 : (b + 239) // 240]
    # Check for long pauses inside a short clause. One frame = 5 ms.
    edges = np.diff(np.r_[0, (env < level * 0.055).astype(int), 0])
    gaps = (np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1)) * 0.005
    longest = float(np.max(gaps, initial=0.0))
    seconds = len(x) / 48000
    bad = bool(
        babble_suspect(
            x, 48000, part.phones, min(300, max_expected_frames(part.phones))
        )[0]
    )
    cue = "<|emotion_" in part.phones
    rate = part.count / seconds
    # Short utterances are slower per syllable. Only penalize extreme values.
    expected = 0.21 + part.count / 4.22
    err = 0.0 if cue else abs(np.log(max(0.01, seconds / expected)))
    spread = max(0.0, err - (0.33 if part.count <= 4 else 0.21))
    long_gap = max(0.0, longest - (0.65 if cue else 0.48 if "," in part.text else 0.32))
    penalty = 1.7 * bad + 0.84 * spread + 1.1 * long_gap
    return dict(
        rate=round(rate, 2),
        gap_ms=round(1000 * longest),
        suspect=bad,
        penalty=float(penalty),
    )


def evaluate(engine, x, part, center_vector, verify):
    d = diagnostics(x, part)
    similarity = None
    if verify and len(x) >= 48000 * 0.65 and part.count >= 3:
        b = engine.extract_speaker_emb(x, 48000)
        similarity = float(unit(b) @ center_vector)
    d.update(similarity=similarity, score=float((similarity or 0) - d["penalty"]))
    return d


def synthesize(engine, voice, parts, reading, temp=0.705, takes=2):
    v, c, target = voice
    clips = []
    report = []
    for part in parts:
        candidates = []
        # Reproducible per line. Adding a preceding sentence does not change a take.
        for k in range(takes):
            seed = (reading + k * 173) % 2**32
            try:
                wav, _ = engine.speak(
                    part.text, v, seed, c, temp, 1.14, phones=part.phones
                )
                d = evaluate(engine, wav, part, target, takes > 1)
                candidates.append((wav, dict(d, seed=seed)))
            except ValueError:
                if k + 1 >= takes and not candidates:
                    raise
        x, d = max(candidates, key=lambda item: item[1]["score"])
        clips.append(x)
        report.append(
            dict(
                selected=d["seed"],
                text=part.text,
                pause=part.pause,
                candidates=[meta for _, meta in candidates],
            )
        )
    report[-1]["pause"] = 0
    return assemble(clips, parts), report
