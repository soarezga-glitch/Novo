"""Teste realista: abertura de Jefté (0 a ~90 s) com imagens geradas (Segmind Vega) + câmera + luz + som sóbrio."""
import cenas_jefte as J
from cenas_jefte import CORRIGE, CORRIGE_SEQ

D = '../jefte/ia/abertura/'
ESC = {'porta': 'porta_a', 'filha': 'filha_a', 'filha2': 'filha_b', 'joelhos': 'joelhos_b', 'cruz': 'cruz_b', 'biblia': 'biblia_a', 'lamparina': 'lamparina_a'}   # escolhidas depois de ver as versões
F = lambda n: D + ESC.get(n, n) + '.jpg'
NOITE = [('amb_noite_cidade', -22)]

ROTEIRO = [
    ('existe uma porta', None, {'img': F('porta'), 'cam': 'in', 'som': NOITE,
                                'fx': [('brilho', 330, 520, '#ffc85a', 160), ('brilho', 1520, 560, '#ffc85a', 120)]}, ['porta']),
    ('um general volta', None, {'img': F('general'), 'cam': 'esq', 'trocas': [(F('exercito'), 'vinte')],
                                'som': [('amb_deserto', -23), ('amb_marcha', -25)]}, ['vinte cidades', 'dezoito anos']),
    ('e quando ele chega', None, {'img': F('porta'), 'cam': 'in', 'trocas': [(F('filha'), 'correndo')], 'som': NOITE,
                                  'fx': [('abre', 935, 575, 1150, 925, 'abre')]}, ['a porta se abre']),
    ('é a filha dele', None, {'img': F('filha2'), 'cam': 'out', 'som': NOITE}, ['única filha']),
    ('e naquele instante', None, {'img': F('joelhos'), 'cam': 'in', 'som': [('amb_tensao_biblia', -24), ('amb_noite_cidade', -28)]}, ['cai no chão', 'grita']),
    ('porque antes da guerra', None, {'img': F('voto'), 'cam': 'cima', 'som': [('amb_deserto', -27), ('amb_tensao_biblia', -27)]}, ['promessa']),
    ('esse homem se chamava', None, {'img': F('retrato'), 'cam': 'in', 'som': [('amb_tensao_biblia', -25)]}, ['~Jefté', 'mais triste']),
    ('ela levanta duas perguntas', None, {'img': F('altar'), 'cam': 'in', 'trocas': [(F('moria'), 'Abraão')],
                                          'fx': [('brilho', 1450, 560, '#ff9a3c', 420), ('faiscas', 1450, 520)],
                                          'som': [('amb_fogueira', -22)]}, ['sacrificou', 'silêncio']),
    ('hoje a gente vai olhar', None, {'img': F('biblia'), 'cam': 'in', 'trocas': [(F('cruz'), 'Jesus')], 'fx': [('brilho', 1640, 260, '#ffb347', 300), ('brilho', 1180, 330, '#ffb347', 180)], 'som': [('amb_papel', -30)]}, ['honestidade', '~Jesus']),
    ('aqui no noites', None, {'img': F('lamparina'), 'cam': 'out', 'fx': [('brilho', 930, 820, '#ffb347', 320)], 'som': NOITE}, ['~Noites Bíblicas']),
    ('a história de jefté não começa', None, {'img': F('lamparina')}, []),
]
CENAS, FIM = J._resolve(ROTEIRO)
CENAS = CENAS[:-1]
FIM = CENAS[-1][1] + 0.4
SONS = [{'som': 'sfx_porta_range', 'em': round(J.tempo('abre', 16) - 0.4, 2), 'db': -14},
        {'som': 'sfx_queda', 'em': round(J.tempo('chão', 30), 2), 'db': -13},
        {'som': 'sfx_pano', 'em': round(J.tempo('rasga', 30), 2), 'db': -11}]
