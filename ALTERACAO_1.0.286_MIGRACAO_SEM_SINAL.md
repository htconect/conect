# Conect 1.0.286 — correção da migração da autorização sem sinal

O Render está em startup leve (CONNECT_RUN_STARTUP_MAINTENANCE desativado).
A versão 1.0.285 adicionou dois campos ao modelo Solicitacao, mas a migração
estava somente na manutenção ampla e podia não executar. Consequência:
UndefinedColumn: solicitacoes.sinal_dispensado_em.

A migração obrigatória agora ocorre no início do startup, antes de qualquer
tarefa de background ou requisição. Adiciona somente os campos opcionais
sinal_dispensado_em (TIMESTAMP) e sinal_dispensado_por (VARCHAR(120)),
de forma transacional e idempotente. No PostgreSQL usa lock de migração e
reaproveita as tentativas do startup em caso de conflitos transitórios.
Não é necessário habilitar a manutenção geral nem alterar o banco manualmente.
Dados financeiros, estoque e contratos antigos não são modificados.

Testes locais cobrem a execução em SQLite com registros legados, idempotência,
SQL PostgreSQL simulado, startup leve, falha e nova tentativa por lock.
