"""Summarize the fixed 8-text test, or render its 32 WAVs for a new listening session."""

import csv
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent))
from freevoice import Voices, np, sf
from vvoice import weights_path
from design import initial
from natural import profile


def read_rows():
    with (LAB / "audit.csv").open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def report():
    table = read_rows()
    data = np.load(LAB / "audit_vectors.npz", allow_pickle=False)
    summary = json.loads((LAB / "audit_summary.json").read_text())
    groups = ["ZO", "ZR", "ZS", "ZA"]
    ref = [r["txt"] for r in table if r["mode"] == "O"]
    assert len(set(ref)) == 8
    for key in groups:
        rows = [r for r in table if r["mode"] == key[1]]
        assert [r["txt"] for r in rows] == ref
        assert all(int(r["reading"]) == 1623 for r in rows)
        vec = data[key]
        assert vec.shape == (8, 256)
        mean = float((vec @ vec.T)[np.triu_indices(8, 1)].mean())
        check = summary[key]
        for metric in ["mos", "f0", "rate", "st", "south", "hnr"]:
            assert (
                abs(np.mean([float(r[metric]) for r in rows]) - check[metric]) < 0.00006
            )
        assert abs(mean - check["pair_cos"]) < 0.00006
        assert sum(int(r["wrong"]) for r in rows) == check["errors"]
        assert sum(len(r["txt"].split()) for r in rows) == check["syllables"]
        print(
            key,
            "UTMOS",
            check["mos"],
            "cosine",
            check["pair_cos"],
            "ASR",
            check["errors"],
            "/",
            check["syllables"],
        )


def render(folder):
    root = Path(folder)
    root.mkdir(exist_ok=False, parents=True)
    e = Voices(weights_path())
    profiles = {
        "O": profile(e, 7149, "classic")[:2],
        "R": (initial(e, 93559), None),
        "S": profile(e, 93559, "new")[:2],
        "A": profile(e, 93559, "smooth")[:2],
    }
    for row in read_rows():
        v, c = profiles[row["mode"]]
        x, _ = e.speak(row["txt"], v, 1623, c, 0.705)
        sf.write(root / (row["id"] + ".wav"), x, 48000, subtype="FLOAT")
        print(row["id"], len(x) / 48000)


if __name__ == "__main__":
    report()
    if len(sys.argv) == 3 and sys.argv[1] == "--render":
        render(sys.argv[2])
