# Conect 1.0.270 — Conferência dos cards e pagamento de repasses em lote

## Conferência
- Os olhos dos quatro cards semanais (e dos quatro indicadores mensais) abrem uma conferência exclusiva do financeiro. Não passam mais pela Agenda operacional, que exclui as origens com repasse total validado.
- Mesma empresa, data de início do evento, período, contratos aprovados, contagem de equipamentos e regra de saldo a receber usados no card.
- Equipamentos e contratos são contados separadamente. Filtros por tipo (contratos, a receber, repasses), datas, origem, empresa de destino e situação do repasse.
- Um repasse parcial ou quitado é descontado pelos vínculos bancários reais existentes. A seção de repasses mostra valor original, vinculado, saldo a pagar, situação, totais por empresa e link para cada contrato. O saldo dos cards mensal/semanal é líquido das baixas.
- Agenda operacional, estoque, titularidade dos contratos e integração InfinitePay permanecem sem mudanças; relatórios históricos de valor contratado continuam com valores originais de repasse.

## Registrar pagamento
- O ícone de dinheiro no card semanal de repasses abre a conferência dos pendentes, preservando a conta selecionada no Financeiro.
- Após revisão e confirmação, cria UMA saída (valor negativo do total líquido) no banco/conta selecionada, categoria **Repasse**, e vincula cada saldo via VinculoRepasseBanco. Ex.: cinco saldos de R$ 100,06 => uma saída de R$ 500,30, cinco vínculos de R$ 100,06. Somente registro interno; nenhum dinheiro é transferido.
- Data padrão = hoje no Brasil. Se há mais de uma empresa destinatária, selecione uma por operação. Uma saída inteira existente e não vinculada pode ser utilizada, mediante seleção explícita.
- Para o Banco Principal (importável), a criação exige documento bancário real ou saída já importada. Importações posteriores conciliam o lançamento de lote por documento + mesma conta/empresa/data/valor exatos, sem apagar os vínculos. Caso haja diferença de documento ou data, conferir antes de importar/pagar; não há pareamento cego por valor.
- Revalida acesso financeiro, empresa, banco ativo, saldos, ids e filtro na confirmação; utiliza bloqueios de linhas e transação única no PostgreSQL. POST repetido com saldos baixados não cria nova saída.
- Todos os ajustes usam as tabelas já existentes, sem migração. Não há mudanças no banco real nem chamadas à InfinitePay.

## Validação
Compilação Python, renderização Jinja, fixture 25 contratos/26 equipamentos, filtro por empresa/status, saldo parcial e centavos, execução da rota com sessão simulada (uma saída, cinco vínculos, segundo envio bloqueado). Ambiente sem SQLAlchemy instalado; a execução integral com banco de produção e conferência visual no Render devem ser verificadas após publicar.
