# Recuperação da conta Ultralytics — plano (ADENDO 2 B1)

**Data:** 13/12/2026 · **Prazo da escada:** 2 dias úteis · **Responsável pelas
ações de conta:** Marcos (contratante). Nenhuma senha ou chave por chat — só
pelo cofre seguro.

## Situação conhecida

- A Ultralytics HUB foi desligada em 31/07/2026. Links antigos da HUB e a
  chave antiga estão mortos — não usar, não compartilhar.
- O trabalho foi migrado para **platform.ultralytics.com**.
- Login com `braziltradesp@gmail.com` e com GitHub caiu em onboarding (conta
  nova/vazia). Conclusão: a conta original, com os projetos migrados, está sob
  **outra identidade** (outro e-mail ou outro provedor de login).
- Identificadores do projeto antigo, para o suporte localizar:
  projeto HUB `AYrfqgzZtOYJJKvXnyPD`, modelo `7FhyzOWeyIkmCm3elOwn`.
- **Recuperação é desejável, não bloqueante.** Sem ela, o projeto reconstrói
  os datasets e treina do zero em Colab/Kaggle gratuitos. O app final não
  depende de conexão com a Ultralytics: o modelo é exportado e embutido.

## Escada de recuperação — passo a passo para o contratante

Execute na ordem; pare no primeiro passo que revelar a conta original.
Anote o resultado de cada passo (data, e-mail usado, o que apareceu).

1. **Buscar nos e-mails.** Em cada caixa que você usa (incluindo
   `braziltradesp@gmail.com`), busque por "Ultralytics". Procure e-mails de
   boas-vindas, verificação, treino concluído ou migração da HUB. O endereço
   que recebeu esses e-mails é, provavelmente, a identidade da conta original.
2. **Testar login com Google, um Gmail por vez.** Em platform.ultralytics.com,
   use "Continue with Google" com cada conta Google sua, uma de cada vez.
   Sinal de conta original: aparece workspace com projetos/datasets existentes.
   Sinal de conta nova: cai em onboarding pedindo para criar workspace.
   Não crie workspace nessas contas de teste — só observe e saia.
3. **Testar login com GitHub** (se ainda não testado com a conta certa):
   mesmo critério — projetos existentes = conta original; onboarding = não é.
4. **Se encontrar a conta original:** confirme que o projeto
   `AYrfqgzZtOYJJKvXnyPD` / modelo `7FhyzOWeyIkmCm3elOwn` (ou os datasets
   migrados) estão visíveis. Não apague nada. Avise qual identidade é (só o
   e-mail, sem senha) para registrarmos no inventário.
5. **Se não encontrar em 2 dias úteis:** envie o chamado de suporte abaixo
   (minuta pronta, aguardando sua aprovação) e siga para o workspace novo —
   sem esperar a resposta para o projeto andar.

## Em paralelo: workspace novo (não esperar a recuperação)

1. Em platform.ultralytics.com, crie a conta/workspace com o Gmail dedicado
   do projeto: **braziltech.mapeamentos@gmail.com**.
2. Dentro do workspace, gere a chave nova em **Settings > API Keys**.
3. Entregue a chave **pelo cofre seguro** (nunca por chat/e-mail). Ela será
   usada só para treino/organização na plataforma; o app não depende dela.
4. Não reutilize a chave antiga da HUB em lugar nenhum: está morta e deve ser
   tratada como comprometida.

## Minuta do chamado de suporte (em inglês — aguardando aprovação do contratante)

> **Subject:** Locating migrated HUB project/workspace after HUB shutdown
>
> Hello Ultralytics Support,
>
> I had a project on Ultralytics HUB before it was shut down on July 31, 2026,
> and I understand HUB work was migrated to platform.ultralytics.com. I cannot
> find my migrated workspace: signing in with my Google account
> (braziltradesp@gmail.com) and with GitHub both land on a new-user onboarding
> flow with no projects, which suggests my original account is under a
> different identity.
>
> Could you please help me locate the migrated workspace/project? The
> identifiers from my old HUB project are:
>
> - HUB project ID: AYrfqgzZtOYJJKvXnyPD
> - Model ID: 7FhyzOWeyIkmCm3elOwn
>
> I can provide proof of identity/ownership as needed. Please let me know
> which email/identity the migrated workspace is associated with, or how I can
> regain access to it.
>
> Thank you,
> Marcos Lourenço

Observações sobre a minuta: não inclui chave antiga nem senha; pede apenas a
localização da conta migrada. Enviar somente após aprovação expressa do
contratante, pelo canal oficial de suporte da Platform.

## Se a recuperação falhar

- Reconstruir datasets do zero (fontes públicas com licença compatível +
  captura própria em Jaú-SP) e treinar em Colab/Kaggle gratuitos.
- O cronograma do MVP não depende desta recuperação; ela só economizaria o
  retrabalho de dataset/treino já feito na HUB.
