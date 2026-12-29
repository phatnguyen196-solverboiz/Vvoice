"""Seed-only voice creation for VieNeu 3.9.2. No preset loader or external voice is used here."""

import os

for k in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ[k] = "1"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
from pathlib import Path
import numpy as np
import soundfile as sf  # noqa: F401 - public import used by Vvoice Classic scripts
import onnxruntime as ort

ort.disable_telemetry_events()
from vieneu._v3_turbo_engine.onnx_runtime_lite import OnnxV3LiteEngine
from vieneu_utils.phonemize_text import phonemize_text_with_emotions

SR = 48000


def seed_vector(engine, seed, shaping=0.0):
    """Sample from an isotropic prior or emphasize directions used by the model projection."""
    z = np.random.default_rng(seed).standard_normal(engine.speaker_embedding_dim)
    if shaping:
        w = engine.xvec_w.astype("float64")
        cov = w.T @ w
        z += float(shaping) * (cov @ z / np.trace(cov) * len(z) - z)
    return (z * np.sqrt(len(z)) / np.linalg.norm(z)).astype(np.float32)


class Voices(OnnxV3LiteEngine):
    def __init__(self, root, fp32=False, threads=1):
        base = Path(root).resolve()
        vd = base / ("onnx_update" if fp32 else "onnx_int8")
        super().__init__(
            checkpoint_path=str(base),
            onnx_dir=str(vd),
            codec_dir=str(base / "codec"),
            threads=threads,
        )
        assert self.use_speaker_embedding and self.speaker_embedding_dim == 192
        self.babble_retries = 0

    def _decode_codes(self, codes):
        # Keep the model's own discrete output. It can serve as a reference for subsequent text.
        self.last_codes = np.array(codes, dtype=np.int64, copy=True)
        return super()._decode_codes(codes)

    def speak(self, text, vec, seed, ref=None, temp=0.72, penalty=1.14, *, phones=None):
        ph = phonemize_text_with_emotions(text.strip()) if phones is None else phones
        if not ph or len(ph) > 500:
            raise ValueError("Vui lòng nhập một câu tiếng Việt ngắn.")
        if vec.shape != (192,) or not np.isfinite(vec).all():
            raise ValueError("Vector không hợp lệ.")
        if ref is not None and (
            ref.ndim != 2
            or ref.shape[1] != 16
            or len(ref) > 100
            or ref.min() < 0
            or ref.max() >= 1024
        ):
            raise ValueError("Mã âm thanh không hợp lệ.")
        prev = np.random.get_state()
        try:
            np.random.seed(int(seed))
            x = self.infer(
                phonemes=ph,
                speaker_emb=vec,
                ref_codes=ref,
                use_ref_codes=ref is not None,
                temperature=temp,
                top_k=25,
                top_p=0.95,
                repetition_penalty=penalty,
            )
        finally:
            np.random.set_state(prev)
        if not np.isfinite(x).all() or not len(x) or abs(x).max() < 0.001:
            raise ValueError("Mẫu rỗng.")
        return x * min(1.0, 0.95 / np.max(abs(x))), self.last_codes.copy()
