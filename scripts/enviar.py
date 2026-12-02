"""Envia a pesquisa mais recente (diario/index.json) pelos canais configurados.

Canais (todos gratuitos, configure só os que quiser):
  E-mail (Gmail):  EMAIL_REMETENTE, EMAIL_SENHA_APP, EMAIL_DESTINO
  Telegram:        TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
  WhatsApp:        CALLMEBOT_PHONE, CALLMEBOT_APIKEY   (via CallMeBot)
  LINK_APP         (opcional) link do app, incluído no WhatsApp
"""

import json
import os
import smtplib
import sys
import urllib.parse
import urllib.request
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

import markdown

RAIZ = Path(__file__).resolve().parent.parent


def enviar_email(assunto: str, texto: str) -> bool:
    rem, senha, dest = (os.getenv(k) for k in ("EMAIL_REMETENTE", "EMAIL_SENHA_APP", "EMAIL_DESTINO"))
    if not (rem and senha and dest):
        return False
    msg = MIMEMultipart("alternative")
    msg["Subject"], msg["From"], msg["To"] = assunto, rem, dest
    msg.attach(MIMEText(texto, "plain", "utf-8"))
    html = markdown.markdown(texto)
    msg.attach(MIMEText(f"<div style='font-family:sans-serif;max-width:640px'>{html}</div>", "html", "utf-8"))
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(rem, senha)
        s.sendmail(rem, [d.strip() for d in dest.split(",")], msg.as_string())
    return True


def enviar_telegram(texto: str) -> bool:
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not (token and chat):
        return False
    for i in range(0, len(texto), 4000):  # limite do Telegram: 4096 caracteres
        dados = urllib.parse.urlencode({"chat_id": chat, "text": texto[i:i + 4000],
                                        "disable_web_page_preview": "true"}).encode()
        urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", dados, timeout=30)
    return True


def enviar_whatsapp(data_br: str, titulos: list) -> bool:
    fone, chave = os.getenv("CALLMEBOT_PHONE"), os.getenv("CALLMEBOT_APIKEY")
    if not (fone and chave):
        return False
    linhas = [f"💡 Ideias de marketing de hoje ({data_br}):", ""] + [f"• {t}" for t in titulos]
    if os.getenv("LINK_APP"):
        linhas += ["", f"Detalhes: {os.getenv('LINK_APP')}"]
    q = urllib.parse.urlencode({"phone": fone, "text": "\n".join(linhas), "apikey": chave})
    urllib.request.urlopen(f"https://api.callmebot.com/whatsapp.php?{q}", timeout=60)
    return True


def main() -> int:
    indice = json.loads((RAIZ / "diario" / "index.json").read_text(encoding="utf-8"))
    if not indice:
        print("Nenhuma pesquisa registrada ainda.")
        return 0
    ultimo = indice[0]
    texto = (RAIZ / ultimo["arquivo"]).read_text(encoding="utf-8")
    a, m, d = ultimo["data"].split("-")
    assunto = f"💡 Ideias de marketing do dia — {d}/{m}"

    erros, enviados = [], []
    for nome, envio in (("e-mail", lambda: enviar_email(assunto, texto)),
                        ("telegram", lambda: enviar_telegram(texto)),
                        ("whatsapp", lambda: enviar_whatsapp(f"{d}/{m}", ultimo["titulos"]))):
        try:
            if envio():
                enviados.append(nome)
        except Exception as e:  # um canal com problema não impede os outros
            erros.append(nome)
            print(f"Falha ao enviar por {nome}: {e}", file=sys.stderr)

    print("Enviado por: " + (", ".join(enviados) or "nenhum canal configurado"))
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
