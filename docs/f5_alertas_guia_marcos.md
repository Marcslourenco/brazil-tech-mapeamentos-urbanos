# F5 Alertas — guia passo a passo para o Marcos (criação das contas)

Estado: código pronto e testado com mock (`src/brazil_tech_mapeamentos/alertas.py`).
**Nenhuma mensagem real foi enviada.** Falta só você criar o bot/app e colar os
tokens no cofre seguro — nunca no chat, nunca em arquivo.

## 1. Telegram (canal imediato, gratuito)

1. No Telegram do seu celular, abra a conversa com **@BotFather** (verificado).
2. Envie `/newbot`. Ele pede um nome (ex.: `Brazil Tech Alertas`) e um
   username terminado em `bot` (ex.: `braziltech_alertas_bot`).
3. O BotFather responde com o **token** (formato `123456789:AA...`). Não cole no chat.
4. Abra a conversa com o bot recém-criado e envie `/start` (sem isso o bot
   não pode te mandar mensagem).
5. Para descobrir seu **chat_id**: envie qualquer mensagem ao bot e peça ao
   Muse para ler `getUpdates` depois que o token estiver no cofre — ou use o
   bot @userinfobot, que responde com seu id numérico.
6. Cole no cofre seguro (cartão que o Muse abrir): `TELEGRAM_BOT_TOKEN` e
   `TELEGRAM_CHAT_ID`.

## 2. WhatsApp Cloud API — número de teste da Meta (gratuito)

1. Acesse **developers.facebook.com** com sua conta Facebook e crie um app
   tipo **Business** (ex.: `Brazil Tech Mapeamentos`). Sem custo.
2. No painel do app, adicione o produto **WhatsApp** → **API Setup**.
3. A Meta já fornece um **número de teste** e um **Phone Number ID**
   (anote o ID; o número de teste só entrega para até 5 destinatários
   cadastrados na lista "To" da própria tela — cadastre seu celular lá;
   a Meta envia um código de confirmação para esse celular).
4. Na mesma tela, copie o **token temporário** (vale 24 h) para o primeiro
   teste. Para uso contínuo, depois criamos um token permanente de
   System User no Business Manager — passo separado, com você presente.
5. Cole no cofre seguro: `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID` e
   `WHATSAPP_DESTINO` (seu celular com DDI+DDD, só dígitos, ex. 5514...).
6. Regra do desenho gratuito: mensagem de serviço só dentro da janela de
   24 h aberta quando você manda mensagem para o número (check-in diário).
   Fora da janela, só template pago — que não usamos. Na fase municipal,
   WABA da prefeitura.

## 3. Onde colar os tokens

Peça ao Muse: **"abra o formulário seguro para os tokens de alerta"**.
Ele abre o cartão do cofre; você cola cada valor no campo indicado.
Os valores não passam pelo chat nem ficam em arquivo do repositório;
o código lê só de variáveis de ambiente injetadas na execução.

## 4. Primeiro envio real (depois dos tokens)

Com os tokens no cofre, o Muse envia UMA mensagem de teste crítica
(foto sintética rotulada + confiança + "detecção automática não confirmada")
para o seu celular nos dois canais, confere o recebimento com você e
registra no log auditável. Duplicata do mesmo evento é suprimida.
