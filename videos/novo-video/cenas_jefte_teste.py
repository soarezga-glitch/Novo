"""Teste do estilo ilustrado (abertura de Jefté, 0 a ~90 s)."""
import cenas_jefte as J
from cenas_jefte import I, CORRIGE, CORRIGE_SEQ
from icones import R, N

ROTEIRO = [
    ('existe uma porta', None, {'amb': 'cidade_noite'}, ['porta']),
    ('um general volta', None, {'amb': 'deserto_dia', 'itens': [('jefte', 430, 900, 0.78, None)]}, ['vinte cidades', 'dezoito anos']),
    ('e quando ele chega', None, {'amb': 'cidade_noite', 'itens': [('filha', 1470, 1000, 0.68, 'correndo')]}, ['a porta se abre', 'única filha']),
    ('e naquele instante', None, [I('D:jefte', '', None, pose='triste', acao='cai', tacao='chão', esc=0.8), I('D:pergaminho', 'a promessa', 'promessa', esc=0.9)], ['promessa']),
    ('esse homem se chamava', None, [I('D:jefte', 'Jefté', None, esc=0.85)], ['~Jefté', 'mais triste']),
    ('ela levanta duas perguntas', None, [I('interrogacao'), I('D:altar', 'o altar', 'altar', esc=0.6), I('monte', 'Moriá', 'Moriá')], ['sacrificou', 'silêncio']),
    ('hoje a gente vai olhar', None, [I('D:pergaminho', 'o texto', None, esc=0.9), I('cruz', 'Jesus', 'Jesus')], ['honestidade', '~Jesus']),
    ('aqui no noites', None, [I('D:lamparina', '', None, esc=1.0)], ['~Noites Bíblicas']),
    ('a história de jefté não começa', None, [I('livro', '', None, cor=N)], []),
]
CENAS, FIM = J._resolve(ROTEIRO)
CENAS = CENAS[:-1]
SONS = [{'som': 'sfx_porta_range', 'em': round(J.tempo('porta', 16) - 0.3, 2), 'db': -12},
        {'som': 'sfx_corneta', 'em': 4.4, 'db': -20},
        {'som': 'impact-bass-2', 'em': round(J.tempo('sacrificou', 50), 2), 'db': -14},
        {'som': 'chime', 'em': round(J.tempo('noites', 80), 2), 'db': -18}]
FIM = CENAS[-1][1] + 0.4
