"""Trilha calma "de época" (Israel antigo), gerada do zero: bordão grave, lira (kinnor)
dedilhada devagar, flauta de cana (ney) de vez em quando e reverberação de sala de pedra.

usage: python3 -I musica_antiga.py SAIDA.wav SEGUNDOS
"""
import sys, numpy as np, subprocess
from scipy.signal import oaconvolve, butter, sosfilt

SR = 44100
DUR = float(sys.argv[2]); N = int((DUR + 8) * SR)
rng = np.random.default_rng(1100)
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
t_all = np.arange(N) / SR

# escala: Ré menor com o 2º grau abaixado de vez em quando (cor frígia, oriental)
ESC = [62, 63, 65, 67, 69, 70, 72, 74, 77]
ESC_CALMA = [62, 65, 67, 69, 72, 74, 77]

L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
def add(sig, t0, pan, g):
    i0 = int(t0 * SR); n = min(len(sig), N - i0)
    if n <= 0: return
    L[i0:i0 + n] += sig[:n] * g * (1 - pan) ** 0.5
    R[i0:i0 + n] += sig[:n] * g * (1 + pan) ** 0.5

# 1. bordão: Ré e Lá graves, respirando bem devagar
dr = np.zeros(N, np.float32)
for m, a in [(38, 1.0), (45, 0.6), (50, 0.35)]:
    for det in (-0.06, 0.06):
        f = hz(m + det)
        dr += a * (np.sin(2 * np.pi * f * t_all) + 0.3 * np.sin(4 * np.pi * f * t_all) + 0.12 * np.sin(6 * np.pi * f * t_all))
dr *= (0.75 + 0.25 * np.sin(2 * np.pi * t_all / 23.0)) * np.minimum(1, t_all / 6)
dr = sosfilt(butter(2, 700, 'low', fs=SR, output='sos'), dr).astype(np.float32)
L += dr * 0.030; R += dr * 0.030

# 2. lira: notas dedilhadas, frases curtas com pausas
def lira(f, dur=4.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n, np.float32)
    for h in range(1, 9):
        amp = (1.0 / h ** 1.1) * (1 + 0.3 * np.sin(h * 1.7))
        s += amp * np.sin(2 * np.pi * f * h * (1 + 0.0004 * h * h) * t) * np.exp(-t * (0.9 + 0.55 * h))
    att = np.minimum(1, t / 0.004)
    return (s * att).astype(np.float32)

t = 3.0; idx = 3
while t < DUR:
    frase = rng.integers(3, 7)
    for _ in range(frase):
        idx = int(np.clip(idx + rng.choice([-2, -1, -1, 1, 1, 2, 0]), 0, len(ESC_CALMA) - 1))
        m = ESC_CALMA[idx]
        if rng.random() < 0.08 and m == 62: m = 63  # toque oriental
        add(lira(hz(m)), t, rng.uniform(-0.4, 0.4), rng.uniform(0.05, 0.08))
        if rng.random() < 0.25: add(lira(hz(m - 12)), t, 0, 0.04)
        t += rng.choice([0.9, 1.2, 1.2, 1.6, 2.0])
    t += rng.uniform(3.0, 7.0)

# 3. flauta de cana: notas longas com vibrato e sopro, a cada ~40 s
def ney(f, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.0 * tt) * np.minimum(1, tt / 1.0)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    s = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    br = sosfilt(butter(2, [f * 0.8, f * 3], 'band', fs=SR, output='sos'), rng.normal(0, 1, n)) * 0.35
    env = np.minimum(1, tt / 0.8) * np.minimum(1, (dur - tt) / 1.5)
    return ((s + br) * env).astype(np.float32)

t = 25.0
while t < DUR - 10:
    nn = rng.integers(2, 5); idx = rng.integers(2, 6)
    for _ in range(nn):
        idx = int(np.clip(idx + rng.choice([-1, 1, 0, -2]), 0, len(ESC) - 1))
        d = rng.uniform(2.5, 4.5)
        add(ney(hz(ESC[idx]), d), t, 0.15, 0.030)
        t += d * 0.85
    t += rng.uniform(30, 55)

# 4. reverberação (sala de pedra)
ir_n = int(3.2 * SR); ti = np.arange(ir_n) / SR
irL = (rng.normal(0, 1, ir_n) * np.exp(-ti / 0.9)).astype(np.float32)
irR = (rng.normal(0, 1, ir_n) * np.exp(-ti / 0.9)).astype(np.float32)
lp = butter(1, 4000, 'low', fs=SR, output='sos')
irL = sosfilt(lp, irL).astype(np.float32); irR = sosfilt(lp, irR).astype(np.float32)
irL /= np.abs(irL).sum() ** 0.5 * 6; irR /= np.abs(irR).sum() ** 0.5 * 6
wL = oaconvolve(L, irL)[:N]; wR = oaconvolve(R, irR)[:N]
outL = L * 0.65 + wL * 0.9; outR = R * 0.65 + wR * 0.9
fade = np.minimum(1, (DUR + 6 - t_all) / 6).clip(0, 1)
st = np.stack([outL * fade, outR * fade], 1)
st /= np.abs(st).max() / 0.8
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                '-t', str(DUR + 4), sys.argv[1]], input=st.astype(np.float32).tobytes(), check=True)
print('ok', sys.argv[1])
