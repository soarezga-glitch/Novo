# Trilha de piano calmo, sintetizada (original, sem direitos autorais): python3 piano.py saida.wav segundos
import sys, numpy as np, wave
SR = 44100
OUT, DUR = sys.argv[1], float(sys.argv[2])
rng = np.random.default_rng(5)
def nota(midi, dur, vel):
    f = 440 * 2 ** ((midi - 69) / 12)
    t = np.arange(int(SR * dur)) / SR
    s = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)          # leve inarmonicidade de corda
        if fk > 9000: break
        amp = (0.6 ** (k - 1)) * (1.0 if k == 1 else 0.8)
        dec = 0.9 + 0.35 * k + f / 600                     # harmônicos altos somem mais rápido
        s += amp * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * np.exp(-dec * t)
    env = np.minimum(1, t / 0.006) * (0.75 * np.exp(-1.2 * t) + 0.25 * np.exp(-0.35 * t))
    rel = np.ones_like(t); r = int(0.25 * SR); rel[-r:] = np.linspace(1, 0, r)
    return vel * s * env * rel
# C – G/B – Am – F  (60 bpm, 4 tempos por acorde)
ACORDES = [(48, [60, 64, 67, 72]), (47, [59, 62, 67, 71]), (45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]),
           (48, [60, 64, 67, 72]), (43, [59, 62, 67, 74]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72])]
MELO = [76, None, 74, None, 72, None, 71, None, 72, None, 74, None, 76, 74, 72, None]
beat = 1.0
mix = np.zeros(int(SR * (DUR + 6)))
def put(x, t0):
    i = int(t0 * SR); j = min(len(mix), i + len(x)); mix[i:j] += x[:j - i]
t, n = 0.0, 0
while t < DUR:
    baixo, ac = ACORDES[n % len(ACORDES)]
    put(nota(baixo, 4.5, 0.32), t); put(nota(baixo + 12, 4.0, 0.12), t + 0.02)
    for b, m in enumerate([ac[0], ac[1], ac[2], ac[1]]):      # arpejo lento
        put(nota(m, 2.5, 0.16 + 0.03 * (b == 0)), t + b * beat + rng.uniform(0, 0.015))
    if n >= 2:                                                 # melodia suave a partir do 3º acorde
        for h in range(2):
            m = MELO[(2 * n + h) % len(MELO)]
            if m: put(nota(m, 3.0, 0.14), t + h * 2 * beat + 0.01)
    t += 4 * beat; n += 1
# reverberação simples (resposta ao impulso sintética)
ir_t = np.arange(int(SR * 2.2)) / SR
ir = rng.standard_normal(len(ir_t)) * np.exp(-3.2 * ir_t) * 0.05; ir[0] = 1
from numpy.fft import rfft, irfft
N = 1 << int(np.ceil(np.log2(len(mix) + len(ir))))
wet = irfft(rfft(mix, N) * rfft(ir, N), N)[:len(mix)]
out = 0.65 * mix + 0.35 * wet / (np.abs(wet).max() + 1e-9) * np.abs(mix).max()
out = out[:int(SR * DUR)]
fi, fo = int(2 * SR), int(4 * SR)
out[:fi] *= np.linspace(0, 1, fi); out[-fo:] *= np.linspace(1, 0, fo)
out = out / np.abs(out).max() * 0.8
st = np.stack([out, np.roll(out, 300)], 1)                    # leve abertura estéreo
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
