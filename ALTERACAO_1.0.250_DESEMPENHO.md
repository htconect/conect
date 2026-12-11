# Conect 1.0.250 — otimização de desempenho
Base: 1.0.249, preservando estoque e operações em parceria.

## Diagnóstico (monitor de 11/12/2026)
- Painel: 23,96 s em média, 186,3 SQLs; pico 26,42 s.
- Operação: pico 13,52 s e 112 SQLs.
- Financeiro: 7,28 s, 46 SQLs em média.
- Cada SELECT simples demora aproximadamente 113 ms. O custo se multiplica pelas consultas por contrato.

## Ajustes
- A análise de estoque em lote agora busca reservas, ajustes, componentes e bloqueios de todas as empresas envolvidas em poucas consultas abrangendo as datas relevantes. A exclusão do próprio contrato, o limite autorizado, as reservas de outras empresas e os bloqueios são calculados em memória. Não há cache persistente nem redução de dados para ocultar conflitos.
- A mesma análise é usada pelos cards próprios e recebidos/enviados da operação, sem repetir o lote.
- Validação de aceite, bloqueios concorrentes e o modelo/schema de estoque compartilhado permanecem intactos.
- No Financeiro, reutiliza o mapa mensal de equipamentos, filtra pagamentos já carregados e identifica as cópias válidas de contratos em lote. Não muda filtros comerciais, valores ou contagem.
- API de estoque por produto reutiliza as reservas previamente carregadas.
- Painel carrega o cliente das pendências operacionais junto à agenda.
- Nenhuma alteração de dados ou migração adicional.

## Validação
Testes de equivalência com a rotina anterior em 100 cenários aleatórios, múltiplas empresas/datas, cotas, bloqueios, ausência de autorização e exclusão do próprio contrato; regressões de operação, roteirização e segurança. O teste de integração SQL (inclui limite de consultas do lote) foi acrescentado, mas requer SQLAlchemy, indisponível no ambiente de execução desta entrega.
Após publicar, comparar o monitor das mesmas rotas/períodos. Os tempos reais dependem do volume e latência do banco. Não são garantidos antes do deploy.
