# Roteiro da pesquisa diária

Instruções seguidas todo dia pela tarefa agendada do Claude Code. Pode editar à vontade.

## Público
Pequenas e médias empresas brasileiras: **marmoraria** (granito, mármore, quartzo, bancadas,
pias esculpidas, escadas, revestimentos) e **construtora / reformas**. Quem vai executar as
ideias não tem agência: precisa ser prático, barato e dar para gravar com o celular.

## Tema de foco por dia da semana (horário de Brasília)
- Segunda: Instagram e Reels (antes/depois, bastidores da fábrica, obra pronta)
- Terça: Google Meu Negócio, avaliações e SEO local
- Quarta: parcerias com arquitetos, designers, engenheiros, lojas de planejados e corretores
- Quinta: WhatsApp, atendimento, orçamento rápido e follow-up de vendas
- Sexta: tráfego pago (Meta Ads e Google Ads) com orçamento pequeno
- Sábado: showroom, eventos, feiras e ações presenciais no bairro
- Domingo: indicação, pós-venda e fidelização

O tema guia as **estratégias**. Os reels, posts e stories podem variar livremente (educativo,
bastidores, antes/depois, prova social, oferta, humor, tendência do momento).

## O que entregar
Pesquise na web (fontes recentes de preferência: cases, dados, tendências do Instagram) e traga:

1. **5 estratégias** que já deram resultado: 3 para marmoraria e 2 para construtora, com fonte.
2. **4 ideias de Reels/vídeo** (2 marmoraria, 2 construtora): gancho dos 3 primeiros segundos,
   roteiro cena a cena, texto na tela, sugestão de áudio, duração e legenda pronta.
3. **4 posts para o feed** (2 marmoraria, 2 construtora), formatos variados (carrossel, foto,
   antes e depois, depoimento): conteúdo de cada slide, legenda pronta e hashtags.
4. **4 sequências de Stories** (2 marmoraria, 2 construtora): 3 a 5 telas cada, com enquetes,
   caixinhas de pergunta, quiz ou link do WhatsApp.
5. **Gancho da semana**: data comemorativa, sazonalidade ou tendência para aproveitar.

Tudo diferente entre si e diferente dos dias anteriores (veja os títulos em `diario/index.json`).
Português do Brasil, linguagem simples e direta.

## Formato: um arquivo JSON

```json
{
  "tema": "tema de foco do dia",
  "ideias": [
    {"negocio": "Marmoraria", "titulo": "...", "o_que_fazer": "passo a passo em 2-4 frases",
     "por_que_funciona": "dado ou case", "fonte_url": "https://...", "custo": "baixo | médio | alto"}
  ],
  "reels": [
    {"negocio": "Marmoraria", "titulo": "...", "gancho": "frase dos primeiros 3s",
     "roteiro": ["cena 1", "cena 2", "cena 3"], "texto_na_tela": "...",
     "audio": "...", "duracao": "20s", "legenda": "legenda pronta com chamada para ação"}
  ],
  "feed": [
    {"negocio": "Construtora", "formato": "Carrossel", "titulo": "...",
     "slides": [{"titulo": "texto grande do slide", "texto": "texto menor"}],
     "legenda": "legenda pronta", "hashtags": ["#exemplo"]}
  ],
  "stories": [
    {"negocio": "Marmoraria", "titulo": "...",
     "telas": [{"texto": "texto da tela", "interacao": "Enquete: A / B"},
               {"texto": "...", "interacao": null}]}
  ],
  "gancho_semana": "..."
}
```

`negocio` é sempre `"Marmoraria"` ou `"Construtora"`. Os textos do 1º slide do feed, do gancho do
reel e da 1ª tela do story aparecem nos desenhos de exemplo do PDF, então devem ser curtos (até ~60 caracteres).

Depois rode `python scripts/registrar.py arquivo.json` — ele gera o texto do app, o PDF com
exemplos visuais e o resumo para o WhatsApp.
