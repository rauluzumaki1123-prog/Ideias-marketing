"""Pesquisa diária de ideias de marketing para marmoraria e construtora.

Usa o Claude com busca na web para encontrar ideias atuais e comprovadas,
salva o resultado em diario/AAAA-MM-DD.md, atualiza diario/index.json e envia
o resumo pelos canais configurados (e-mail, Telegram, WhatsApp via CallMeBot).

Variáveis de ambiente:
  ANTHROPIC_API_KEY            (obrigatória)
  EMAIL_REMETENTE, EMAIL_SENHA_APP, EMAIL_DESTINO   (opcional - Gmail)
  TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID              (opcional)
  CALLMEBOT_PHONE, CALLMEBOT_APIKEY                 (opcional - WhatsApp)
  LINK_APP                     (opcional - link do app para incluir na mensagem)
"""

import json
import os
import re
import smtplib
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

import anthropic
import markdown

RAIZ = Path(__file__).resolve().parent.parent
DIARIO = RAIZ / "diario"
INDICE = DIARIO / "index.json"
FUSO_BR = timezone(timedelta(hours=-3))

TEMAS_DO_DIA = [
    "Instagram e Reels (antes/depois, bastidores da fábrica, obra pronta)",
    "Google Meu Negócio, avaliações e SEO local",
    "parcerias e relacionamento com arquitetos, designers e engenheiros",
    "WhatsApp, atendimento, orçamento rápido e follow-up de vendas",
    "tráfego pago (Meta Ads e Google Ads) com orçamento pequeno",
    "showroom, eventos, feiras e ações presenciais no bairro",
    "indicação, pós-venda e fidelização de clientes",
]

SYSTEM = """Você é uma consultora de marketing especializada em pequenas e médias \
empresas brasileiras do setor de construção: marmorarias (granito, mármore, quartzo, \
porcelanato, bancadas, pias, escadas, revestimentos) e construtoras/reformas.
Seu trabalho é pesquisar na web e entregar ideias práticas, baratas e que comprovadamente \
dão resultado (cases reais, dados, tendências atuais). Escreva em português do Brasil, \
de forma clara e direta, para alguém que vai executar as ideias sem agência."""


def carregar_indice() -> list:
    if INDICE.exists():
        return json.loads(INDICE.read_text(encoding="utf-8"))
    return []


def montar_pedido(hoje: datetime, indice: list) -> str:
    tema = TEMAS_DO_DIA[hoje.weekday()]
    anteriores = [t for item in indice[:14] for t in item.get("titulos", [])]
    evitar = "\n".join(f"- {t}" for t in anteriores) or "- (nenhuma ainda)"
    return f"""Hoje é {hoje.strftime('%d/%m/%Y')}. Tema de foco de hoje: {tema}.

Pesquise na web (fontes recentes de preferência) e traga:

1. **3 ideias para MARMORARIA** e **2 ideias para CONSTRUTORA**, todas que já deram \
resultado para outras empresas ou que têm dados mostrando que funcionam.
2. **1 ideia de post pronto** (legenda completa + sugestão de imagem/vídeo) para usar hoje.
3. **Data ou gancho do momento** (datas comemorativas, sazonalidade, tendências) que \
dê para aproveitar nesta semana, se houver.

Não repita estas ideias dos últimos dias:
{evitar}

Formato de resposta (Markdown, sem introdução e sem conclusão genérica):

## 🪨 Marmoraria
### <título curto da ideia>
- **O que fazer:** passo a passo prático em 2-4 frases
- **Por que funciona:** dado, case ou fonte (com link)
- **Custo / esforço:** baixo, médio ou alto

(repita para as 3 ideias)

## 🏗️ Construtora
(mesmo formato, 2 ideias)

## ✍️ Post pronto para hoje
...

## 📅 Gancho da semana
...
"""


def pesquisar(pedido: str) -> str:
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": pedido}]
    tools = [{"type": "web_search_20260209", "name": "web_search", "max_uses": 8,
              "user_location": {"type": "approximate", "country": "BR"}}]

    # A busca na web pode pausar o turno (pause_turn); nesse caso continuamos.
    for _ in range(5):
        with client.beta.messages.stream(
            model="claude-opus-5-5",
            max_tokens=32000,
            system=SYSTEM,
            thinking={"type": "adaptive"},
            output_config={"effort": "high"},
            tools=tools,
            messages=messages,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        ) as stream:
            resposta = stream.get_final_message()

        if resposta.stop_reason == "pause_turn":
            messages.append({"role": "assistant", "content": resposta.content})
            continue
        if resposta.stop_reason == "refusal":
            raise RuntimeError("O modelo recusou o pedido.")
        break

    texto = "".join(b.text for b in resposta.content if b.type == "text").strip()
    if not texto:
        raise RuntimeError("Resposta vazia do modelo.")
    return texto


def extrair_titulos(texto: str) -> list:
    return [m.strip() for m in re.findall(r"^###\s+(.+)$", texto, flags=re.M)]


def salvar(hoje: datetime, texto: str, indice: list) -> list:
    data = hoje.strftime("%Y-%m-%d")
    arquivo = DIARIO / f"{data}.md"
    arquivo.write_text(f"# Ideias de marketing — {hoje.strftime('%d/%m/%Y')}\n\n{texto}\n",
                       encoding="utf-8")
    indice = [i for i in indice if i["data"] != data]
    indice.insert(0, {"data": data, "arquivo": f"diario/{data}.md",
                      "titulos": extrair_titulos(texto)})
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=2), encoding="utf-8")
    return indice


def enviar_email(assunto: str, texto: str) -> None:
    rem, senha, dest = (os.getenv(k) for k in ("EMAIL_REMETENTE", "EMAIL_SENHA_APP", "EMAIL_DESTINO"))
    if not (rem and senha and dest):
        return
    msg = MIMEMultipart("alternative")
    msg["Subject"], msg["From"], msg["To"] = assunto, rem, dest
    msg.attach(MIMEText(texto, "plain", "utf-8"))
    html = markdown.markdown(texto)
    msg.attach(MIMEText(f"<div style='font-family:sans-serif;max-width:640px'>{html}</div>",
                        "html", "utf-8"))
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(rem, senha)
        s.sendmail(rem, [d.strip() for d in dest.split(",")], msg.as_string())
    print("E-mail enviado.")


def enviar_telegram(texto: str) -> None:
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not (token and chat):
        return
    for i in range(0, len(texto), 4000):  # limite do Telegram: 4096 caracteres
        dados = urllib.parse.urlencode({"chat_id": chat, "text": texto[i:i + 4000],
                                        "disable_web_page_preview": "true"}).encode()
        urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", dados, timeout=30)
    print("Telegram enviado.")


def enviar_whatsapp(hoje: datetime, titulos: list) -> None:
    fone, chave = os.getenv("CALLMEBOT_PHONE"), os.getenv("CALLMEBOT_APIKEY")
    if not (fone and chave):
        return
    linhas = [f"💡 Ideias de marketing de hoje ({hoje.strftime('%d/%m')}):", ""]
    linhas += [f"• {t}" for t in titulos]
    if os.getenv("LINK_APP"):
        linhas += ["", f"Detalhes: {os.getenv('LINK_APP')}"]
    elif os.getenv("EMAIL_DESTINO"):
        linhas += ["", "Detalhes completos no seu e-mail 💌"]
    q = urllib.parse.urlencode({"phone": fone, "text": "\n".join(linhas), "apikey": chave})
    urllib.request.urlopen(f"https://api.callmebot.com/whatsapp.php?{q}", timeout=60)
    print("WhatsApp enviado.")


def main() -> int:
    hoje = datetime.now(FUSO_BR)
    indice = carregar_indice()
    texto = pesquisar(montar_pedido(hoje, indice))
    indice = salvar(hoje, texto, indice)
    titulos = indice[0]["titulos"]
    print(texto)

    assunto = f"💡 Ideias de marketing do dia — {hoje.strftime('%d/%m')}"
    erros = []
    for nome, envio in (("e-mail", lambda: enviar_email(assunto, texto)),
                        ("telegram", lambda: enviar_telegram(f"{assunto}\n\n{texto}")),
                        ("whatsapp", lambda: enviar_whatsapp(hoje, titulos))):
        try:
            envio()
        except Exception as e:  # um canal com problema não impede os outros
            erros.append(f"{nome}: {e}")
            print(f"Falha ao enviar por {nome}: {e}", file=sys.stderr)
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
