#!/usr/bin/env python3
"""Conjunto "biblia" (Israel antigo): ambientes e efeitos sintetizados. Usa as utilidades de sintetizar.py.
uso: python3 sons_biblia.py --saida ../biblioteca/biblia --seed 5
"""
import argparse, os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sintetizar import (SR, rng_for, ruido, filtro, env, reverb, loop_suave, estereo, normaliza, salvar,
                        passaros, grilos, vento, passo, batida_coracao, fogo)


def mp3(caminho_wav):
    mp = caminho_wav[:-4] + '.mp3'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', caminho_wav, '-b:a', '160k', mp], check=True)
    os.remove(caminho_wav)


def tamborim(r, golpes=6):
    """sacudidas de tamborim: platinelas (metal agudo inarmônico) + batida no couro"""
    dur = 0.18 * golpes + 0.8; n = int(dur * SR); out = np.zeros(n)
    for k in range(golpes):
        at = int((k * 0.18 + r.uniform(-0.02, 0.02)) * SR)
        L = int(0.5 * SR); t = np.arange(L) / SR
        jing = np.zeros(L)
        for _ in range(8):
            f = r.uniform(5200, 9800); d = r.uniform(0.0, 0.025)
            sh = int(d * SR); e = np.exp(-np.maximum(t - d, 0) * r.uniform(14, 24)) * (t >= d)
            jing += np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * e * r.uniform(0.3, 1)
        jing += filtro(r.standard_normal(L), 'alta', 6000) * np.exp(-t * 30) * 0.5
        if k % 2 == 0:   # batida no couro
            jing += np.sin(2 * np.pi * 180 * t) * np.exp(-t * 28) * 0.9 + filtro(r.standard_normal(L), 'banda', (200, 900)) * np.exp(-t * 40) * 0.4
        if at + L < n:
            out[at:at + L] += jing
    return normaliza(reverb(out, 0.4, 0.2), -3)


def pergaminho(r, dur=1.4):
    n = int(dur * SR); t = np.arange(n) / SR
    x = filtro(r.standard_normal(n), 'banda', (900, 7000))
    crackle = (r.random(n) < 0.004).astype(float) * r.uniform(0.5, 1, n)
    x = x * 0.25 + filtro(crackle, 'alta', 1500) * 1.2
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.7
    return normaliza(x * e, -4)


def marcha(dur, r, bpm=110):
    """exército marchando: passos na terra em várias camadas + tilintar de metal + vozes graves ao longe"""
    n = int(dur * SR); out = np.zeros(n)
    for camada in range(6):
        ritmo = 60 / (bpm * r.uniform(0.92, 1.08)); fase = r.uniform(0, ritmo)
        tt = fase
        while tt < dur - 0.2:
            p = passo(r, 'terra') * r.uniform(0.3, 0.8)
            at = int(tt * SR)
            out[at:at + len(p)] += p[:max(0, n - at)]
            if r.random() < 0.35:   # metal (escudo, lança)
                L = int(0.25 * SR); t = np.arange(L) / SR
                m = sum(np.sin(2 * np.pi * r.uniform(2400, 5200) * t) for _ in range(3)) * np.exp(-t * 18) * 0.15
                out[at:at + L] += m[:max(0, n - at)]
            tt += ritmo
    out = filtro(out, 'baixa', 5000)
    return normaliza(reverb(out, 0.8, 0.35), -6)


def balido(r, dur=1.1):
    n = int(dur * SR); t = np.arange(n) / SR
    f0 = 520 * (1 + 0.06 * np.sin(2 * np.pi * 7 * t))      # vibrato que dá o "béé"
    ph = 2 * np.pi * np.cumsum(f0) / SR
    x = sum(np.sin(ph * h) / h for h in range(1, 9))
    form = filtro(x, 'banda', (500, 3200))
    e = np.minimum(1, t / 0.06) * np.exp(-np.maximum(t - 0.6, 0) * 6)
    return normaliza(reverb(form * e, 0.5, 0.2), -4)


def tensao_grave(dur, r):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 55 * t) * 0.5 + np.sin(2 * np.pi * 82.4 * t) * 0.3
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * t / 6)
    x += filtro(ruido(n, 'marrom', r), 'baixa', 200) * 0.4
    return normaliza(x, -8)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--saida', required=True); ap.add_argument('--seed', type=int, default=5)
    a = ap.parse_args(); os.makedirs(a.saida, exist_ok=True); r = rng_for(a.seed)
    S = lambda nome, x: (salvar(os.path.join(a.saida, nome + '.wav'), x), mp3(os.path.join(a.saida, nome + '.wav')))
    D = 40
    S('amb_deserto', estereo(loop_suave(normaliza(vento(D + 1, r, 1.0) * 0.8 + passaros(D + 1, r, 4) * 0.25, -6)), r))
    S('amb_noite_cidade', estereo(loop_suave(normaliza(grilos(D + 1, r) * 0.7 + vento(D + 1, r, 0.4) * 0.5, -6)), r))
    S('amb_marcha', estereo(loop_suave(normaliza(marcha(D + 1, r) + vento(D + 1, r, 0.6) * 0.4, -6)), r))
    S('amb_fogueira', estereo(loop_suave(normaliza(fogo(D + 1, r, 1.0), -6)), r))
    S('amb_tensao_biblia', estereo(loop_suave(tensao_grave(D + 1, r)), r))
    S('amb_papel', estereo(loop_suave(normaliza(filtro(ruido(int((D + 1) * SR), 'rosa', r), 'banda', (200, 1200)) * 0.15, -20)), r))
    S('sfx_tamborim', estereo(tamborim(r), r))
    S('sfx_pergaminho', estereo(pergaminho(r), r))
    S('sfx_balido', estereo(balido(r), r))
    S('sfx_coracao_lento', estereo(normaliza(batida_coracao(6, r, 64), -4), r))
    print('ok', sorted(os.listdir(a.saida)))


if __name__ == '__main__':
    main()
