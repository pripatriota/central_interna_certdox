# Novidades automáticas (canal gmud)

Quando o time de TI avisa um deploy no canal **gmud** do Discord, o sistema cria um rascunho de novidade na Central.
Ninguém publica sozinho: Produtos revisa e aprova.

## Como funciona

1. A cada 30 minutos (seg a sex, 9h às 20h) uma rotina do GitHub (`.github/workflows/novidades-gmud.yml`) lê os avisos novos do canal.
2. Só avisos no modelo **[ATUALIZAÇÃO DE SISTEMA]** são aproveitados. Dele saem: sistema, tipo de atualização, data, cards (SW-xxxx) e impacto/ação.
3. A rotina escreve a novidade em `novidades.js` e cria o campo do card em `formularios.js`, e abre uma proposta (pull request).
4. Quem revisa: confere o texto, cola o link do formulário de homologação do card em `formularios.js` e aprova (Merge). A novidade aparece na Central.

## O que o aviso precisa ter (padrão atual do canal)

```
[ATUALIZAÇÃO DE SISTEMA] - <sistema>
Data e Hora: 14/12/2026 as 18h
Sistema Impactado: <sistema>
Tipo de Atualização: Melhoria
Tempo Estimado: 1 hora
Descrição:
SW-1071 - [Épico] - Título do card
(um card por linha, no formato CHAVE - título)
Impacto no Usuário: ...
Ação Necessária: ...
```

Se faltar a data ou nenhuma linha de card (SW-1234 - ...), o aviso é ignorado.
O aviso é publicado antes do deploy: aprove a proposta só depois que a liberação acontecer.

## Passo a passo para a TI (uma vez)

1. **Bot do Discord:** em https://discord.com/developers/applications criar uma aplicação "Central Interna", aba *Bot*, e ativar **Message Content Intent**. Copiar o *token* do bot.
2. **Permissão:** convidar o bot ao servidor e dar a ele, **somente no canal gmud**, as permissões *Ver canal* e *Ler histórico de mensagens*. Nenhuma permissão de escrita.
3. **ID do canal:** no Discord, ativar o modo desenvolvedor, clicar com o botão direito no canal gmud e *Copiar ID do canal*.
4. **No GitHub** (repositório > Settings):
   - *Secrets and variables > Actions > Secrets*: criar `DISCORD_BOT_TOKEN` com o token. Opcional: `ANTHROPIC_API_KEY` (título e resumo escritos com IA; sem ela, o resumo usa o texto do aviso).
   - *Variables*: criar `DISCORD_CHANNEL_ID` com o ID do canal e `GMUD_ATIVO` = `true`.
   - *Actions > General > Workflow permissions*: marcar *Read and write* e *Allow GitHub Actions to create and approve pull requests*.
5. Para testar na hora: *Actions > Novidades do canal gmud > Run workflow*.

Observação: a primeira execução lê só as 20 últimas mensagens do canal. Depois guarda o último aviso lido em `data/discord-ultimo-id.txt`.

## Testar sem o Discord

```
python scripts/gmud_novidades.py --arquivo aviso.txt
```
(`aviso.txt` com o texto de um aviso). Depois desfaça com `git checkout novidades.js formularios.js`.
