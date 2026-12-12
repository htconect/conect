# Conect 1.0.243 — Agenda e Operação

- Corrige a exceção Jinja `'a' is undefined` ao abrir a Operação com uma parada na loja. Uma pausa não é uma solicitação e não exibe quantidade de equipamentos.
- Agenda detalhada, lista de Agenda aberta pelo calendário (`locacao=1`) e Operação exibem apenas o total de equipamentos e contratos do período selecionado. Retirado o resumo diário e a contagem redundante por card; os nomes dos itens e suas quantidades reais permanecem.
- Agenda Principal (calendário), histórico geral de contratos, regras de contagem, estoque, financeiro, banco de dados, criação/encerramento/exclusão de pausas e filtros continuam inalterados.

## Instalação
ZIP completo, com a mesma estrutura do arquivo enviado. Para atualizar o projeto existente, basta substituir:
- config.py
- templates/admin/agenda.html
- templates/admin/preparar.html
- templates/admin/solicitacoes.html

Também foram adicionados este documento e um teste de regressão. Não requer migração SQL.

Commit: `Conect 1.0.243 - Corrige parada na loja e simplifica contagens da agenda e operacao`

## Validação
`python -m unittest -v test_agenda_operacao_visual_243` — cinco testes de renderização Jinja, incluindo pausa sozinha, pausa antes/depois de um contrato, entrega e retirada, lista de Agenda aberta pelo calendário e histórico geral preservado. Os testes usam dados simulados; a aplicação completa e o banco do Render não foram executados.
