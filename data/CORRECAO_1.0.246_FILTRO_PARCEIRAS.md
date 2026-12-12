# Conect 1.0.246 — Filtro e identificação de parcerias

- Na Operação, acrescentado um único checkbox **Parcerias** aos filtros Entregar, Retirar e Encerrado. É marcado por padrão, inclusive ao abrir a Operação pela Agenda. Marcado, inclui operações compartilhadas (enviadas e recebidas) junto às próprias; desmarcado, oculta somente as compartilhadas. Não altera os dados nem a atribuição.
- A operação enviada permanece na Operação da empresa de origem, com o mesmo vínculo de contrato e o mesmo status sincronizado. O card recebido/enviado tem fundo turquesa, borda destacada e identificação da parceria, inclusive quando encerrado; o estado operacional continua independente.
- A delegação é por etapa e explícita. Uma entrega enviada não encaminha automaticamente a retirada. Quando criada conforme o fluxo normal, a retirada começa na origem sem parceiro. Se uma retirada já foi explicitamente enviada, permanece atribuída ao parceiro escolhido. Para compartilhar as duas etapas, a origem atribui ambas separadamente.
- Sem alteração de estoque, repasses totais, financeiro, permissões ou banco em relação à 1.0.245. A migração automática da 1.0.245 continua no pacote para quem ainda não a instalou.

Commit: Conect 1.0.246 - Filtro e destaque visual de parcerias por operacao

Validação: 27 testes locais passaram (renderização, permissões simuladas, filtro, independência das etapas e destaque visual). O teste de integração SQLAlchemy/SQLite foi atualizado, mas não executado neste ambiente por falta de SQLAlchemy; validar fluxo no Render antes do uso real.
