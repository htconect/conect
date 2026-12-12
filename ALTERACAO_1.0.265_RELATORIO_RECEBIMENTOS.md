# Conect 1.0.265 — Contratos e recebimentos alinhados à Agenda

- A contagem do relatório simplificado usa a regra do calendário mensal e a data de início dos eventos no período. Repasses totais válidos entram na empresa executora (uma vez); origens já repassadas são excluídas. Parceria apenas operacional continua na origem.
- Reservas ativas ainda não confirmadas entram no total previsto, separadas dos contratos confirmados no resumo. Cancelados, rejeitados, em crédito e pré-reservas da vitrine não compõem os contratos ativos ou o saldo previsto.
- Os recebimentos continuam pela data do pagamento registrado e empresa recebedora. O valor efetivamente recebido de cancelados (incluindo sinal) aparece explicitamente como subtotal já incluído no recebido; não cria saldo remanescente. Não são criados pagamentos nem alterados os registros existentes.
- "Consultar contratos" leva as duas datas e abre a mesma seleção de contratos ativos, considerando a data de início para evitar duplicação em meses diferentes. Os filtros de cancelados e crédito continuam disponíveis. A volta ao relatório preserva o período.

Validação: compilação Python, testes de composição e renderização do relatório com 10 contratos, verificação do link e regressões anteriores. O teste de integração com SQLAlchemy foi ampliado para 10 contratos ativos, repasses válidos, pendências, cancelamentos, sinais e isolamento de empresas, mas não foi executado neste ambiente por falta de SQLAlchemy. Sem alteração de schema. Não aplicado à produção.
