import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
import onnxruntime as rt
import soundfile as sf
import soxr
from pathlib import Path
import re
import kaldi_native_fbank as knf
import sherpa_onnx as so

p = Path("scores")


def session(path):
    s = rt.SessionOptions()
    s.intra_op_num_threads = s.inter_op_num_threads = 1
    return rt.InferenceSession(path, s, providers=["CPUExecutionProvider"])


def edit(a, b):
    d = list(range(len(a) + 1))
    for j, w in enumerate(b, 1):
        q = [j]
        for i, v in enumerate(a, 1):
            q.append(min(q[-1] + 1, d[i] + 1, d[i - 1] + (v != w)))
        d = q
    return d[-1]


def words(t):
    return re.findall(r"\w+", t.lower())


def asr_voice():
    rec = so.OfflineRecognizer.from_transducer(
        encoder="asr/encoder-epoch-20-avg-10.int8.onnx",
        decoder="asr/decoder-epoch-20-avg-10.int8.onnx",
        joiner="asr/joiner-epoch-20-avg-10.int8.onnx",
        tokens="asr/config.json",
        num_threads=1,
    )
    ve = session("verify/voxceleb_resnet34_LM.onnx")

    def calc(id, y, row):
        s = rec.create_stream()
        s.accept_waveform(16000, y)
        rec.decode_stream(s)
        r = s.result.text.lower().strip()
        opt = knf.FbankOptions()
        opt.frame_opts.dither = 0.0
        opt.mel_opts.num_bins = 80
        f = knf.OnlineFbank(opt)
        f.accept_waveform(16000, (y * 32768).tolist())
        f.input_finished()
        a = np.array([f.get_frame(i) for i in range(f.num_frames_ready)], np.float32)
        a -= a.mean(axis=0)
        z = ve.run(None, {"feats": a[None]})[0].ravel()
        np.save(p / (id + ".npy"), z / np.linalg.norm(z))
        return dict(asr=r, wrong=edit(words(row["txt"]), words(r)))

    return calc


def quality():
    mos = session("quality/utmos22_strong.onnx")

    def calc(id, y, row):
        return dict(mos=round(float(mos.run(None, {"wave": y[None]})[0].item()), 3))

    return calc


def accent():
    import acc

    return lambda id, y, row: dict(south=round(acc.predict(y), 4))


def main():
    import csv
    import argparse

    parser = argparse.ArgumentParser(
        description="Measure the 32 raw WAVs from Lab/audit.py --render."
    )
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--metrics",
        nargs="+",
        default=["asr", "mos", "accent"],
        choices=["asr", "mos", "accent"],
    )
    args = parser.parse_args()
    with Path(__file__).with_name("audit.csv").open(encoding="utf-8-sig") as handle:
        data = [{k: r[k] for k in ("id", "txt")} for r in csv.DictReader(handle)]
    p.mkdir(exist_ok=False)
    for m in args.metrics:
        calc = {"asr": asr_voice, "mos": quality, "accent": accent}[m]()
        for row in data:
            name = row["id"]
            x, sr = sf.read(args.folder / (name + ".wav"), dtype="float32")
            assert sr == 48000 and x.ndim == 1
            y = soxr.resample(x, 48000, 16000)
            row.update(calc(name, y, row))
        del calc
    with (p / "results.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        out = csv.DictWriter(handle, fieldnames=list(data[0]))
        out.writeheader()
        out.writerows(data)


if __name__ == "__main__":
    main()
