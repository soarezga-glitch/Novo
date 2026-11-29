# Noites Bíblicas: onde paramos (29/11/2026)

## Vídeo em produção: "Por que Jesus nunca cobrou o dízimo"
- Roteiro escrito pelo dono do canal; narração pronta em `videos/novo-video/audio/narracao.mp3` (8 min)
- Transcrição com tempo de cada palavra: `videos/novo-video/audio/transcricao.json` e `.txt`
- **Imagens: NÃO usar pinturas clássicas** (o dono do canal não gostou). Usar vídeos e fotos do **Pixabay**:
  - chave na variável de ambiente `PIXABAY_API_KEY` (API: `https://pixabay.com/api/videos/?key=...&q=...` e `/api/?key=...` para fotos)
  - hosts liberados: `pixabay.com`, `cdn.pixabay.com`
  - Pexels: a chave salva em Network secrets tem prefixo "Bearer" e dá 401; só dá para corrigir pela versão web do claude.ai
- Ideias de busca: campo de trigo, colheita, azeite, vinho, ovelhas/rebanho, moedas antigas, pergaminho, Bíblia aberta, vela, ruínas antigas/templo, chuva no campo, celeiro/armazém, hortelã, cominho/temperos, mãos ofertando, pão, deserto, Jerusalém, pastor
- Entregar: vídeo 16:9 1080p (≤ 400 MB para enviar no chat), thumbnail, texto de publicação e Reel vertical de até 1 min para o Facebook

## Ferramentas já prontas (em `videos/numeros-21/`)
- `render.py`: monta pinturas/imagens animadas + cartões + poeira/luz/granulado; configurável por módulo de cenas (`CENAS=...`), formato (`TAMANHO`) e legenda (`sobrepor`)
- `cartoes.py`: cartões de versículo/capítulo (fontes Cinzel/Cormorant em `fontes/`)
- `musica.py`: trilha calma gerada (sem direitos autorais)
- `cenas_curto.py`: Reel vertical com trechos da narração, gancho e legenda palavra por palavra (fonte Anton)
- `thumbnail.py`, `publicacao.md`: modelo de thumbnail e de texto de publicação
- Para vídeos do Pixabay será preciso aceitar clipes de vídeo (não só imagens) no `render.py`

## Também pronto
- Roteiro de Êxodo 12 (Páscoa) em `roteiros/se-voce-entender-exodo-12*.md/txt`, aguardando narração
- Análise do canal em `canal-noites-biblicas/estrategia.md`
- YouTube: postar pela API exige auditoria do Google (sem ela os vídeos ficam travados como privados); por enquanto o dono posta pelo app
