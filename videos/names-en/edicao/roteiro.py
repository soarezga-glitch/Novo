# Versão em inglês: mesma linha do tempo do vídeo em português, com os tempos
# convertidos por pontos de sincronia (segundo PT -> segundo EN) tirados das duas transcrições.
import importlib.util, os, numpy as np
_spec = importlib.util.spec_from_file_location('pt', os.path.join(os.path.dirname(__file__), '..', '..', 'nomes', 'edicao', 'roteiro.py'))
_pt = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_pt)
SYNC = [(0,0),(12,10),(41,36),(57,49),(73,64),(90,79),(94.9,82.5),(106,94),(112,98),(137,121),(143,127),(147,130),
 (149.5,132),(159,141),(190,168),(202,180),(240,212),(257,229),(270,240),(284,255),(307,276),(331,298),(351,317),
 (361,328),(373,338),(380,345),(393,355),(436,393),(450,404),(461,413),(480,433),(484,436),(490,440),(498,448),
 (511,460),(513,462),(519,468),(526,474),(534,482),(542,488),(557,500),(579,520),(596,535),(632,569),(651,585),
 (671,603),(692,622),(729,653),(749,672),(771,694),(785,707),(787.9,709),(789.1,710),(795,714.5),(798,718),
 (828,742),(874,784),(896,802),(929,834),(971,873),(991,889),(1005,900),(1024,917),(1037,928),(1047,941),
 (1059,952),(1075,968),(1109,998),(1137,1023),(1143.5,1028),(1182.5,1062),(1206,1084),(1235,1108),(1243,1116),
 (1268,1138),(1290,1157),(1317,1183),(1336,1201),(1368,1231),(1386,1249),(1392,1252),(1399,1259),(1406,1266),
 (1412,1272),(1417,1276),(1430,1289),(1435,1293),(1469,1320),(1478,1328),(1479.3,1329.2),(1480.2,1330.2),
 (1482.7,1331.3),(1485.9,1334.3),(1490,1338),(1501.5,1341.5)]
_a = np.array(SYNC, float)
def tm(t): return float(np.interp(t, _a[:, 0], _a[:, 1]))
FIM = 1341.5
CORTES = {}
def _conv(op):
    if isinstance(op, list):
        return [(x, y, tm(t)) if isinstance(x, (int, float)) and isinstance(op[0], tuple) else tm(x)
                for x, y, t in op] if op and isinstance(op[0], tuple) else [tm(t) for t in op]
    return op
SHOTS = [(tm(t), n, tipo, _conv(op)) for t, n, tipo, op in _pt.SHOTS]
