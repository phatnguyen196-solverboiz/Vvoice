"""Vietnamese break planning. Acoustic pauses include silence already in the clips."""

import re
import unicodedata
from dataclasses import dataclass
import numpy as np
from vieneu_utils.phonemize_text import phonemize_text_with_emotions
from vieneu_utils.core_utils import syllable_count


@dataclass(frozen=True)
class Part:
    text: str
    phones: str
    count: int
    pause: int
    kind: str


def phonemes(text):
    ph = phonemize_text_with_emotions(text)
    # Short questions/exclamations get a full stop in sea-g2p's default mode.
    tail = text.rstrip(" ”»\"')")
    if tail.endswith(("?", "!", ",")):
        ph = ph.rstrip(" .,!?") + tail[-1]
    return ph


def sentences(text):
    # Do not cut decimal numbers, times, web addresses or frequent abbreviations.
    text = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")
    start = 0
    for m in re.finditer(r"""[.!?…]+[”’»"')\]]*(?=\s|$)|\n+""", text):
        s = text[start : m.end()].strip()
        if not s:
            start = m.end()
            continue
        if m.group().strip() == "." and re.search(
            r"(?i)(?:^|\s)(?:tp|ths|ts|bs|pgs|gs|mr|ms|dr|q|p|đ/c)\.$", s
        ):
            continue
        if re.search(r"\w", s):
            yield (
                s,
                (
                    "line"
                    if "\n" in m.group() or re.match(r"[ \t]*\n", text[m.end() :])
                    else "end"
                ),
            )
        start = m.end()
    if text[start:].strip():
        yield text[start:].strip(), "end"


LINKS = (
    "nhưng ",
    "bởi vì ",
    "thế nên ",
    "vì vậy ",
    "rồi sau đó ",
    "vậy mà ",
    "cho nên ",
    "thành ra ",
    "vậy nên ",
    "xong rồi ",
    "sau đó ",
    "trong khi ",
    "tại vì ",
    "còn nếu ",
    "đến khi ",
    "nếu mà ",
    "để rồi ",
    "thì ",
    "rồi ",
)
BIND = set(
    "là thì ở của cho tại về cái một hai những các đang sẽ đã từ cùng với và mà cũng phải đừng".split()
)


def split_long(text):
    tokens = re.findall(r"\[[^\]]+\][^\s]*|\S+", text)
    n = len(tokens)
    if n <= 21 and len(text) <= 155:
        return [text]
    # Least-cost segmentation. Breaking through a phrase costs more than at a comma.
    cost = [float("inf")] * (n + 1)
    pred = [None] * (n + 1)
    cost[0] = 0.0
    for j in range(1, n + 1):
        left = tokens[j - 1].lower()
        right = " ".join(tokens[j : j + 4]).lower() + " "
        boundary = (
            0
            if j == n
            else 0.3
            if left.endswith((",", ":", ";", "—", "–"))
            else 1.4
            if right.startswith(LINKS)
            else 12
            if left in BIND
            else 6
        )
        for i in range(max(0, j - 21), j):
            if len(" ".join(tokens[i:j])) > 155:
                continue
            k = j - i
            c = cost[i] + 2.3 + boundary + ((k - 14) / 6) ** 2 + max(0, 6 - k) ** 2
            if c < cost[j]:
                cost[j], pred[j] = c, i
    seq = []
    while n:
        i = pred[n]
        if i is None:
            raise ValueError("Có một từ quá dài. Hãy tách nhỏ phần này.")
        seq.append(" ".join(tokens[i:n]))
        n = i
    return seq[::-1]


def plan(text):
    if not text.strip() or not re.search(r"\w", text):
        raise ValueError("Nhập nội dung có chữ hoặc số.")
    if len(text) > 1200 or len(text.split()) > 220:
        raise ValueError("Mỗi lần tối đa 220 tiếng và 1.200 ký tự.")
    parts = []
    for sentence, end in sentences(text):
        chunks = split_long(sentence)
        for i, s in enumerate(chunks):
            if not re.search(r"\w", s):
                continue
            last = i == len(chunks) - 1
            kind = end if last else "join"
            tail = s.rstrip(" ”»\"')")
            spoken = s if last else s.rstrip(",;:—–") + ","
            ph = phonemes(spoken)
            size = max(1, syllable_count(ph))
            if not ph or len(ph) > 470 or size > 50:
                raise ValueError(
                    "Phần này quá dài sau khi đổi thành âm tiết. Hãy tách nhỏ dãy số hoặc chữ viết tắt."
                )
            if not last:
                delay = 178 if tail.endswith((",", ":", ";")) else 118
            elif kind == "line":
                delay = 480
            elif tail.endswith(("…", "...")):
                delay = 545
            elif tail.endswith("?"):
                delay = 240
            else:
                delay = 285 + 5 * min(size, 18)
            parts.append(Part(s, ph, size, delay, kind))
    if not parts or len(parts) > 24 or sum(t.count for t in parts) > 300:
        raise ValueError(
            "Mỗi lần cần từ 1 đến 24 cụm, tối đa 300 âm tiết sau chuẩn hóa."
        )
    return parts


def levels(x, sr=48000):
    hop = sr // 200
    x = np.asarray(x, dtype=np.float32)
    y = np.pad(x, (0, (-len(x)) % hop)).reshape(-1, hop)
    rms = np.sqrt(np.mean(y * y, axis=1) + 1.0e-12)
    body = float(np.percentile(rms, 85))
    if body < 0.0001:
        audible = rms[rms > 0.00014]
        if len(audible) >= 3:
            body = float(np.percentile(audible, 65))
    on = np.flatnonzero(rms > max(0.00014, body * 0.025))
    if not len(on) or body < 0.0001:
        raise ValueError("Bản đọc quá nhỏ hoặc rỗng.")
    return rms, body, int(on[0]) * hop, min(len(x), int(on[-1] + 1) * hop)


def assemble(clips, parts, sr=48000):
    # Keep a margin around quiet final consonants. Use only silence for transitions.
    if len(clips) != len(parts) or not clips:
        raise ValueError("Thiếu cụm âm thanh.")
    output = []
    last = 0
    prev = 0
    levels_db = []
    for i, wave in enumerate(clips):
        x = np.asarray(wave, dtype=np.float32)
        _, r, a, b = levels(x, sr)
        pre = min(a, int(0.045 * sr))
        post = min(len(x) - b, int(0.065 * sr))
        y = x[a - pre : b + post].copy()
        levels_db.append(20 * np.log10(r))
        if i:
            output.append(np.zeros(max(0, prev - last - pre), np.float32))
        else:
            output.append(np.zeros(max(0, int(0.08 * sr) - pre), np.float32))
        # Feather boundaries only. The raw model supplies pitch, rhythm and timbre.
        n = min(int(0.003 * sr), len(y) // 2)
        if n:
            fade = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
            y[:n] *= fade
            y[-n:] *= fade[::-1]
        output.append(y)
        last, prev = post, round(parts[i].pause * sr / 1000)
    median = np.median(levels_db)
    for i, db in enumerate(levels_db):
        # Partial gain matching retains dynamics between dialogue lines.
        output[2 * i + 1] *= 10 ** (np.clip(0.67 * (median - db), -3.0, 3.0) / 20)
    output.append(np.zeros(max(0, int(0.16 * sr) - last), np.float32))
    y = np.concatenate(output)
    gain = min(
        0.87 / float(np.max(np.abs(y))), 10 ** (np.clip(-16.5 - median, -6.0, 9.0) / 20)
    )
    return (y * gain).astype(np.float32)
