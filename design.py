"""Generate a new voice without enrolling a human or loading any old profile."""

import numpy as np

PROBE = "Sáng nay trời mát, mình đi bộ ra bờ sông chơi nha."
READ = 2389


def unit(x):
    x = np.asarray(x, dtype=np.float64)
    return x / max(float(np.linalg.norm(x)), 1e-10)


def initial(engine, seed):
    # Diversify directions in the space seen by the projection + LayerNorm.
    # Each block is reproducible in isolation. No enrolment vectors are used.
    block, index = divmod(int(seed), 16)
    gen = np.random.default_rng([block, 4907])
    w = engine.xvec_w.astype(np.float64)
    w -= w.mean(axis=0, keepdims=True)
    g = w.T @ w
    g *= g.shape[0] / np.trace(g)
    z = gen.normal(size=(128, g.shape[0]))
    a = gen.uniform(0.0, 0.55, size=(len(z), 1))
    z += a * (z @ g - z)
    z /= np.linalg.norm(z, axis=1, keepdims=True)
    h = z @ w.T
    h /= np.linalg.norm(h, axis=1, keepdims=True)
    selected = 0
    nearest = np.full(len(z), -2.0)
    for _ in range(index):
        nearest = np.maximum(nearest, h @ h[selected])
        selected = int(nearest.argmin())
    return (z[selected] * np.sqrt(z.shape[1])).astype(np.float32)


def probe(engine, seed):
    vec = initial(engine, seed)
    x, codes = engine.speak(PROBE, vec, READ, None, 0.705)
    emb = engine.extract_speaker_emb(x, 48000).reshape(-1)
    return x, vec, emb, codes


def refine(vec, emb, keep=0.25):
    # Pull the direction toward the output of the TTS + speaker encoder loop.
    mix = unit(emb) * (1 - keep) + unit(vec) * keep
    return (unit(mix) * np.linalg.norm(emb)).astype(np.float32)


def center(embeddings):
    """Find a robust direction from several utterances of just one generated voice."""
    h = np.stack([unit(x) for x in embeddings])
    mid = unit(h.sum(axis=0))
    for _ in range(4):
        d = np.linalg.norm(h - mid, axis=1)
        weight = np.minimum(1.0, np.median(d) / np.maximum(0.001, d))
        mid = unit(weight @ h)
    return mid.astype(np.float32)


def synthetic_profile(engine, seed):
    x, v, b, c = probe(engine, seed)
    # Use only self-produced codes. Fall back to embedding-only for a broken draft.
    if len(c) > 100 or not 1.65 <= len(x) / 48000 <= 4.8:
        c = None
    return refine(v, b), c, unit(b)


CALIBRATION = [
    "Chiều nay tan làm, mình ghé qua chợ mua đồ nấu cơm nha.",
    "Ủa, hồi nãy em để chìa khóa ở đâu vậy?",
    "Hôm bữa trời mưa lớn quá, anh phải đứng đợi tới tối mới về.",
]
BRIDGE = "Hồi đó, hai đứa mình gọi có một ly cà phê thôi."


def smooth_codes(engine, v, helper):
    """Use a fresh, entirely synthetic phrase as the rhythm reference."""
    mate, ref, _ = helper
    blend = unit(0.68 * unit(v) + 0.32 * unit(mate))
    blend = (13.5 * blend).astype(np.float32)
    x, c = engine.speak(BRIDGE, blend, 1623, ref, 0.705)
    if len(c) > 100 or not 1.65 <= len(x) / 48000 <= 4.8:
        raise ValueError("Mẫu nhịp ngoài khoảng ổn định. Hãy thử chế độ Tự tạo mẫu.")
    return c
