# Conect 1.0.283 — locações e repasses de contrato
Base: 1.0.282.

- Evolução de aluguéis: a partir de julho de 2026, usa a mesma contagem por equipamento e data inicial da Agenda, inclusive contratos em confirmação; exclui repasses integrais enviados.
- Repasses enviados: gráfico e tabela à parte com quantidade de equipamentos, valor integral contratado e valor financeiro do repasse. Parcerias apenas operacionais não são repasses integrais.
- Financeiro: mantém o volume total de contratos aprovados por mês e semana, discriminando locações da empresa e contratos repassados, em quantidade de equipamentos e valor. Cada subtotal abre a conferência do mesmo período já filtrada.
- Agenda mensal: separa do cabeçalho os repasses antigos/externos que permanecem no calendário físico, sem alterar a operação, estoque nem os registros.
- Histórico importado até junho de 2026 permanece inalterado, sem separação por repasses pois não há dados para isso.
- Não modifica pagamentos, saldos, transferência de contratos nem exige migração de banco.

Validação: regressões automatizadas, sintaxe Python, templates Jinja e script do gráfico. A integração com SQLAlchemy requer dependências do projeto e banco de teste; não foi executada no ambiente de empacotamento.
