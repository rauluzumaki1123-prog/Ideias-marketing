# 💡 Ideias de Marketing — Marmoraria e Construtora

Tudo gratuito:

1. **App** (`index.html`): gerador de ideias com filtros (negócio, canal, custo), favoritas, botão "Enviar no WhatsApp" e a aba **Pesquisa diária**.
2. **Pesquisa diária**: uma tarefa agendada do Claude Code (incluída no seu plano do Claude, sem API paga) pesquisa na web todo dia às 07:17 seguindo o roteiro de `PESQUISA.md`, e salva o resultado em `diario/`.
3. **Envio** (`.github/workflows/pesquisa-diaria.yml`): quando uma pesquisa nova é salva, o GitHub Actions envia para sua namorada pelos canais configurados abaixo.

## Configuração (uma vez só)

Abra https://github.com/rauluzumaki1123-prog/ideias-marketing/settings/secrets/actions e toque em **New repository secret** para cada item.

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

## Testar o envio
Aba **Actions → Enviar ideias do dia → Run workflow** (reenvia a pesquisa mais recente).

## Personalizar
- Temas de cada dia, o que pesquisar e o formato: `PESQUISA.md`.
- Horário: na lista de tarefas agendadas do Claude Code.
- Ideias fixas do app: lista `IDEIAS` em `index.html`.

## Enviar pelo seu WhatsApp pessoal (iPhone, app Atalhos)
Todo dia a pesquisa gera `diario/ultimo.txt` (resumo formatado para o WhatsApp, com link do PDF) e `diario/ultimo.pdf` (estratégias, roteiros de Reels, posts do feed e Stories com exemplos visuais). Uma automação no iPhone baixa esse texto e envia pelo seu WhatsApp:

1. App **Atalhos** → aba **Automação** → **+** → **Hora do Dia** → 07:45, Diariamente → **Executar Imediatamente** (desligue "Notificar ao Executar").
2. Nova ação **Obter Conteúdo do URL**, com o endereço:
   `https://raw.githubusercontent.com/rauluzumaki1123-prog/ideias-marketing/claude/eager-curie-g5znf6/diario/ultimo.txt`
3. Ação **Enviar Mensagem via WhatsApp**: mensagem = "Conteúdo do URL", destinatário = ela.
