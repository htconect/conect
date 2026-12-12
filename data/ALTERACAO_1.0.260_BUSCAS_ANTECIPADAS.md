# Conect 1.0.260 — buscas antecipadas
Base 1.0.259.

Toda nova reserva aprovada com itens cria a entrega e a retirada simultaneamente, respeitando o prazo do produto, a cortesia ou a retirada obrigatória contratada. Entrega antecipada não reduz o prazo do aluguel. A busca pode ser roteirizada ou atribuída a parceiro antes da entrega; encerrá-la continua condicionado à entrega concluída e à regra de pagamento existente. O encerramento da entrega garante a busca sem duplicar nem sobrescrever horários/equipe/parceria da busca normal já roteirizada.

Corrigidas rotinas que excluíam buscas normais antes da entrega ou ao atualizar o contrato. Recuperação idempotente em segundo plano no startup, em lotes, para contratos confirmados válidos da empresa executora, com entrega e sem qualquer retirada existente. Não altera buscas concluídas, nem pagamentos, e não faz escritas no GET da Operação. Sem nova coluna ou migração de esquema. A recuperação será executada depois da publicação; registros históricos com entrega e sem retirada serão criados como pendentes, para conferência.

Compilação Python e 78 testes locais aprovados com funções isoladas e renderização Jinja. Testes com FastAPI/SQLAlchemy e banco de produção não executados por indisponibilidade das dependências no ambiente local.
