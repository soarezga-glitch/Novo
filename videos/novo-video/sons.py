"""Monta a trilha de efeitos (partitura da skill sons-de-ambiente) a partir dos eventos do gerador e mixa com o vídeo.
uso: python3 -I sons.py pagina.eventos.json narracao.mp3 musica.wav video.mp4 saida.mp4 [--ate SEGUNDOS]
"""
import os, sys, json, subprocess, re
AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(AQUI, '..', '..', '.claude', 'skills', 'sons-de-ambiente')
BIB = [os.path.join(SKILL, 'biblioteca', p) for p in ('biblia', 'ui', 'coliseu', 'hoje', 'roma', 'apocalipse')]

AMB = {   # ambiente de cada cenário: [(som, dB)]
    'cidade_noite': [('amb_noite_cidade', -20)],
    'deserto_dia': [('amb_deserto', -21), ('amb_marcha', -22)],
    None: [('amb_papel', -34)],
}
OBJ = {   # som de cada objeto quando aparece
    'tamborim': ('sfx_tamborim', -13), 'filha': ('sfx_tamborim', -15), 'espada': ('sfx_clang', -18),
    'pergaminho': ('sfx_pergaminho', -12), 'altar': ('sfx_fogo_acende', -12), 'lamparina': ('sfx_fogo_acende', -17),
    'coroa': ('sparkle', -15), 'idolo': ('impact-bass-1', -13), 'jefte': ('whoosh-short', -20),
    'carneiro': ('sfx_balido', -12),
}
ACAO = {'cai': [('sfx_clang', -15, 0.2), ('sfx_queda', -12, 0.35), ('sfx_pano', -10, 0.15), ('sfx_coracao_lento', -16, 0.6)]}


def main():
    ev_f, voz, musica, video, saida = sys.argv[1:6]
    ate = float(sys.argv[sys.argv.index('--ate') + 1]) if '--ate' in sys.argv else None
    E = json.load(open(ev_f)); fim = ate or E['fim']
    tmp = os.path.join(os.path.dirname(os.path.abspath(saida)), '_sons'); os.makedirs(tmp, exist_ok=True)
    # 1) voz masterizada (calma, -14 LUFS) e cortada no fim do trecho
    CH = 'highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,equalizer=f=3000:t=q:w=1.2:g=2'
    vozm = os.path.join(tmp, 'voz.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', voz, '-t', str(fim), '-af', f'{CH},loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', vozm], check=True)
    musm = os.path.join(tmp, 'musica.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', musica, '-t', str(fim), '-af', 'volume=0.5', '-ar', '48000', musm], check=True)
    amb, fx = [], []
    sobrio = '--sobrio' in sys.argv   # só ambiente de cada cena + efeitos marcados à mão (sem pop/whoosh/clique)
    for c in E.get('sons_cena', []) if sobrio else []:
        for som, db in c['som']:
            amb.append({'som': som, 'de': c['a'], 'ate': min(c['b'], fim), 'db': db, 'fade': 0.8})
    for c in ([] if sobrio else E['cenas']):
        if c['a'] >= fim:
            continue
        for som, db in AMB.get(c['amb'], AMB[None]):
            amb.append({'som': som, 'de': c['a'], 'ate': min(c['b'], fim), 'db': db, 'fade': 0.5})
        if c['a'] > 0.5:
            fx.append({'som': 'whoosh-short', 'em': c['a'] - 0.1, 'db': -22})
    if not sobrio:
        amb.append({'som': 'musica', 'de': 0, 'ate': fim, 'db': -21, 'fade': 1.5})
    for o in ([] if sobrio else E['objetos']):
        if o['t'] >= fim:
            continue
        if o['nome'].startswith('traco:'):
            fx.append({'som': 'click-soft', 'em': o['t'], 'db': -26})
        elif o['nome'] in OBJ:
            som, db = OBJ[o['nome']]; fx.append({'som': som, 'em': o['t'] + 0.2, 'db': db})
        else:
            fx.append({'som': 'pop', 'em': o['t'] + 0.2, 'db': -22})
    for t in ([] if sobrio else E['tags']):
        if t < fim:
            fx.append({'som': 'pop', 'em': t, 'db': -24})
    for a in E['acoes']:
        for som, db, dt in ACAO.get(a['acao'], []):
            if a['t'] + dt < fim:
                fx.append({'som': som, 'em': a['t'] + dt, 'db': db})
    for s_ in E.get('sons', []):
        if s_['em'] < fim:
            fx.append(s_)
    os.symlink(musm, os.path.join(tmp, 'musica.wav')) if False else None
    P = {'duracao': fim, 'voz': vozm, 'biblioteca': BIB + [tmp], 'ambientes': amb, 'efeitos': fx,
         'ducking': {'db': 7}, 'volume_final_lufs': -14}
    pf = os.path.join(tmp, 'partitura.json'); json.dump(P, open(pf, 'w'), ensure_ascii=False, indent=1)
    subprocess.run([sys.executable, os.path.join(SKILL, 'scripts', 'misturar.py'), pf, '--saida', os.path.join(tmp, 'mix.wav'),
                    '--video', video, '--video-saida', saida], check=True)
    print('ok', saida, len(amb), 'ambientes,', len(fx), 'efeitos')


if __name__ == '__main__':
    main()
