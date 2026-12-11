# Conect 1.0.259 — horário da retirada obrigatória
Base 1.0.258, incluindo repasse automático do sinal.

Na Operação, o horário de retirada obrigatória pendente é editável com confirmação explícita, tanto para a equipe própria quanto para a empresa parceira executora. A data continua fixa; o contrato, cobrança e período de estoque não são alterados. O histórico registra quem fez a alteração e o horário anterior/novo. A sincronização preserva o horário autorizado enquanto data e hora originalmente contratadas permanecerem iguais; uma alteração contratual invalida o ajuste anterior. Operações concluídas não recebem novos horários.

Migração idempotente no startup: acrescenta agenda.retirada_hora_base (VARCHAR, nullable), sem reescrever contratos existentes.

Compilação Python e 59 testes locais aprovados, com validações e renderizações isoladas. Migração de produção ainda não executada.
