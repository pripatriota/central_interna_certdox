# Novidades automáticas (canal gmud)

Quando o time de TI avisa um deploy no canal **gmud** do Discord, a Central Interna atualiza sozinha a área **Novidades**
e avisa o time por e-mail e/ou Discord. Não há etapa de conferência: o que foi lido do aviso é publicado.

## Como funciona

1. **Todo dia às 17h** (horário de Brasília) uma rotina do GitHub (`.github/workflows/novidades-gmud.yml`) lê os avisos do canal.
   A novidade é publicada **no dia seguinte ao comunicado**: às 17h só entram avisos postados até o dia anterior; os de hoje esperam a rotina de amanhã.
2. Só avisos no modelo **[ATUALIZAÇÃO DE SISTEMA]** são aproveitados. Dele saem: sistema(s), tipo de atualização, data, cards (SW-xxxx / PDR-xxxx) e impacto/ação.
3. A novidade é gravada em `novidades.js` e publicada direto na Central.
4. Em seguida é enviado o aviso da atualização (e-mail e/ou comunicado no Discord), listando o que entrou.
5. Se não houve aviso novo no dia, nada é publicado e nenhum aviso é enviado.

Para rodar na hora: *Actions > Novidades do canal gmud > Run workflow*.

## Link do formulário de homologação

Como não há mais revisão, a novidade é publicada **sem** o link do formulário. Para incluir depois, cole o link do Drive no card correspondente em `formularios.js`
(ex.: `"SW-1071": "https://drive.google.com/file/d/..."`). O link aparece na novidade assim que o arquivo é salvo.

## O que o aviso precisa ter (padrão atual do canal)

```
[ATUALIZAÇÃO DE SISTEMA] - <sistema>
Data e Hora: 14/12/2026 as 18h
Sistema Impactado: <sistema> (pode ter mais de um: "Portal de Registros e Portal de Certidões")
Tipo de Atualização: Melhoria
Tempo Estimado: 1 hora
Descrição:
SW-1071 - [Épico] - Título do card
(um card por linha, no formato CHAVE - título)
Impacto no Usuário: ...
Ação Necessária: ...
```

Se faltar a data ou nenhuma linha de card (SW-1234 - ...), o aviso é ignorado.
Exemplo: um aviso postado na segunda-feira, 14/12, vira novidade na terça-feira, 15/12, às 17h.

## Passo a passo para a TI (uma vez)

1. **Bot do Discord:** em https://discord.com/developers/applications criar uma aplicação "Central Interna", aba *Bot*, e ativar **Message Content Intent**. Copiar o *token* do bot.
2. **Permissão:** convidar o bot ao servidor e dar a ele, **somente no canal gmud**, as permissões *Ver canal* e *Ler histórico de mensagens*. Nenhuma permissão de escrita.
3. **ID do canal:** no Discord, ativar o modo desenvolvedor, clicar com o botão direito no canal gmud e *Copiar ID do canal*.
4. **No GitHub** (repositório > Settings > Secrets and variables > Actions):
   - *Secrets*: `DISCORD_BOT_TOKEN` (token do bot). Opcional: `ANTHROPIC_API_KEY` (título e resumo escritos com IA; sem ela, o resumo usa o texto do aviso).
   - *Variables*: `DISCORD_CHANNEL_ID` (ID do canal), `GMUD_ATIVO` = `true` e, opcional, `CENTRAL_URL` (endereço da Central, citado no aviso).
   - *Settings > Actions > General > Workflow permissions*: marcar *Read and write permissions*.
   - Se a branch `main` tiver proteção, permitir que o GitHub Actions faça push nela.

## Aviso da atualização (escolher um ou os dois)

**E-mail**
- *Secrets*: `SMTP_HOST`, `SMTP_PORT` (587), `SMTP_USER`, `SMTP_PASSWORD` (dados do servidor de e-mail da CertDox; no Google Workspace, use uma senha de app).
- *Variables*: `EMAIL_ORIGEM` (remetente) e `EMAIL_DESTINO` (destinatários, separados por vírgula; pode ser uma lista do time).

**Comunicado no Discord**
- Criar um *Webhook* no canal onde o comunicado deve sair (Editar canal > Integrações > Webhooks) e guardar a URL no *Secret* `DISCORD_WEBHOOK_URL`.

Sem nenhum dos dois, a Central é atualizada normalmente e o texto do aviso fica apenas no registro da execução.

Observação: a primeira execução lê só as 20 últimas mensagens do canal. Depois guarda o último aviso lido em `data/discord-ultimo-id.txt`.

## Testar sem o Discord

```
python scripts/gmud_novidades.py --arquivo aviso.txt
```
(`aviso.txt` com o texto de um aviso). Depois desfaça com `git checkout novidades.js formularios.js`.
