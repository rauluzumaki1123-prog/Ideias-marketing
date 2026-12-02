# 💡 Ideias de Marketing — Marmoraria e Construtora

Duas partes:

1. **App** (`index.html`): gerador de ideias com filtros (negócio, canal, custo), favoritas, botão "Enviar no WhatsApp" e a aba **Pesquisa diária**.
2. **Pesquisa diária automática** (`.github/workflows/pesquisa-diaria.yml`): todo dia às 07:17 (Brasília) o Claude pesquisa na web ideias atuais que deram resultado, salva em `diario/` e envia para sua namorada.

## Configuração (uma vez só)

No GitHub: **Settings → Secrets and variables → Actions → New repository secret**.

### Obrigatório
| Secret | O que é |
|---|---|
| `ANTHROPIC_API_KEY` | Chave da API do Claude — crie em https://console.anthropic.com (cada pesquisa custa alguns centavos de dólar) |

### Escolha um ou mais canais de envio

**E-mail (Gmail)**
| Secret | Valor |
|---|---|
| `EMAIL_REMETENTE` | seu Gmail que vai enviar |
| `EMAIL_SENHA_APP` | "senha de app" do Google (Conta Google → Segurança → Verificação em 2 etapas → Senhas de app) |
| `EMAIL_DESTINO` | e-mail da sua namorada (pode pôr vários separados por vírgula) |

**WhatsApp (grátis via CallMeBot)** — ela precisa ativar uma vez:
1. Salvar o número do CallMeBot nos contatos (veja o número atual em https://www.callmebot.com/blog/free-api-whatsapp-messages/).
2. Mandar para ele a mensagem: `I allow callmebot to send me messages`
3. Ela recebe uma *apikey*.

| Secret | Valor |
|---|---|
| `CALLMEBOT_PHONE` | número dela com DDI, ex.: `+5511999998888` |
| `CALLMEBOT_APIKEY` | a apikey recebida |

O WhatsApp recebe um resumo com os títulos; o texto completo vai por e-mail/Telegram ou fica no app.

**Telegram**
1. No Telegram, fale com `@BotFather` → `/newbot` → copie o token.
2. Ela manda qualquer mensagem para o bot; abra `https://api.telegram.org/bot<TOKEN>/getUpdates` e copie o `chat.id`.

| Secret | Valor |
|---|---|
| `TELEGRAM_BOT_TOKEN` | token do bot |
| `TELEGRAM_CHAT_ID` | chat id dela |

### Publicar o app (opcional)
**Settings → Pages → Deploy from a branch** → escolha o branch e a pasta `/ (root)`.
Depois, em **Settings → Secrets and variables → Actions → Variables**, crie `LINK_APP` com o endereço do site — ele vai junto na mensagem do WhatsApp.

## Testar agora
Aba **Actions → Pesquisa diária de marketing → Run workflow**.

## Rodar no computador
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...
python scripts/pesquisa_diaria.py
```

## Personalizar
- Temas de cada dia da semana e o pedido feito ao Claude: `scripts/pesquisa_diaria.py` (`TEMAS_DO_DIA` e `montar_pedido`).
- Horário: linha `cron` no workflow (está em UTC; 10:17 UTC = 07:17 em Brasília).
- Ideias fixas do app: lista `IDEIAS` em `index.html`.
