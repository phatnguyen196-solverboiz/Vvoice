"""Small offline tests. Use python Lab/test_vvoice.py in the app directory."""

import sys
import unittest
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from freevoice import np
from design import initial, center, unit, refine, BRIDGE
from phrasing import plan, assemble
from natural import profile, synthesize


class Engine:
    xvec_w = np.random.default_rng(4).standard_normal((768, 192))

    def speak(self, text, vec, seed, ref, temp, penalty=1.14, phones=None):
        self.args = (text, seed, ref, temp)
        wave = np.sin(np.arange(48000) * 0.02).astype("float32") * 0.23
        return np.tile(wave, 2), np.zeros((25, 16), dtype=np.int64)

    def extract_speaker_emb(self, x, sr):
        return np.ones(192)


class Checks(unittest.TestCase):
    def test_seed(self):
        e = Engine()
        h = initial(e, 93559)
        self.assertTrue(np.array_equal(h, initial(e, 93559)))
        self.assertAlmostEqual(float(np.linalg.norm(h)), 192**0.5, 5)
        self.assertLess(float(unit(h) @ unit(initial(e, 93558))), 0.9)
        self.assertTrue(np.isfinite(center([h, h, h])).all())
        self.assertAlmostEqual(float(np.linalg.norm(refine(h, h))), 192**0.5, 5)

    def test_card(self):
        for n in [93559, 93535]:
            v, c, m = profile(Engine(), n, "new")
            self.assertEqual(v.shape, (192,))
            self.assertAlmostEqual(float(m @ m), 1, 6)
            self.assertEqual(c.shape[1], 16)
            self.assertTrue(0 <= c.min() <= c.max() < 1024)
        v, c, m = profile(Engine(), 93559, "smooth")
        v0, c0, _ = profile(Engine(), 93559, "new")
        self.assertTrue(np.array_equal(v, v0))
        self.assertFalse(np.array_equal(c, c0))

    def test_custom(self):
        e = Engine()
        v, c, m = profile(e, 830221, "smooth")
        self.assertEqual(e.args[0], BRIDGE)
        self.assertEqual(c.shape, (25, 16))

    def test_question(self):
        q = plan("Má về chưa? Anh về rồi!")[0]
        self.assertTrue(q.phones.endswith("?"))
        self.assertEqual(q.count, 3)
        self.assertEqual(q, plan(unicodedata.normalize("NFD", "Má về chưa?"))[0])

    def test_numbers_and_markers(self):
        s = plan("Lúc 17:30 anh tới. Giá 50.000 đồng. [thở dài] Mệt quá!")
        self.assertEqual(len(s), 3)
        self.assertIn("<|emotion_2|>", s[-1].phones)
        self.assertTrue(s[-1].phones.endswith("!"))

    def test_long(self):
        text = " ".join(
            ["sáng nay em với anh ghé ngang quán cũ, rồi mình đi bộ ra bờ sông"] * 5
        )
        chunks = plan(text)
        self.assertTrue(all(4 <= t.count <= 21 for t in chunks))
        self.assertEqual(" ".join(t.text for t in chunks), text)
        self.assertGreater(
            plan("Anh về.\nEm về.")[0].pause, plan("Anh về. Em về.")[0].pause
        )

    def test_validation(self):
        for text in ["", "...", "tôi " * 221, "x" * 1201, "Về. " * 25]:
            with self.assertRaises(ValueError):
                plan(text)

    def test_audio(self):
        e = Engine()
        p = plan("Hồi đó, mình hay ngồi chỗ này. Hôm nay em tới sớm vậy?")
        x, report = synthesize(e, profile(e, 93559, "smooth"), p, 2**32 - 1, takes=2)
        self.assertLessEqual(np.max(abs(x)), 0.871)
        self.assertTrue(np.isfinite(x).all())
        self.assertEqual(len(report), 2)
        self.assertEqual(report[0]["candidates"][1]["seed"], 172)
        with self.assertRaises(ValueError):
            assemble([np.zeros(48000)], p[:1])

    def test_gap(self):
        p = plan("Má về chưa? Chưa về.")
        tone = np.r_[np.zeros(19200), np.ones(4800) * 0.2, np.zeros(19200)]
        x = assemble([tone, tone], p)
        nz = np.flatnonzero(x)
        self.assertEqual(np.max(np.diff(nz)) - 1, round(p[0].pause * 48))


if __name__ == "__main__":
    unittest.main(verbosity=2)
