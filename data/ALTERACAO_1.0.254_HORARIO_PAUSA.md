# Conect 1.0.254 — edição do horário da parada na loja

Base: 1.0.253 (inclui as otimizações anteriores).

Na tela Operação, expanda uma Parada na loja pendente, altere a hora e clique em Salvar horário. O mesmo registro é atualizado; equipe, data, status e contratos permanecem intactos. A lista se reorganiza cronologicamente pelo novo horário. Os filtros atuais são preservados.

A rota POST verifica empresa e equipe autorizada, bloqueia edição de pausas encerradas e valida o formato HH:MM. Não há alteração no banco de dados nem nos formulários de entrega e retirada.

Compilação e 34 testes locais aprovados; a versão não foi publicada em produção nesta sessão.
