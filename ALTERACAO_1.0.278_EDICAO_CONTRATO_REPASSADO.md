# Conect 1.0.278 — Edição do contrato recebido por repasse total

- Corrige HTTP 409: a cópia vigente e validada é o contrato da empresa de destino. Ela pode editar normalmente os dados, datas, itens, opcionais, horários e status.
- A origem permanece protegida, com vínculo ao repasse e sinal original. Cópias históricas/legadas inválidas não passam a ser editáveis.
- Cancelamento pela destinatária não faz a reserva original voltar ao estoque ou à agenda. O vínculo e o valor do sinal permanecem.
- Salvar novamente o mesmo repasse não sobrescreve o contrato do destino ou reinicia o roteiro.
- Mudanças físicas em reservas recebidas passam pela validação de estoque do destino, inclusive recursos compartilhados; preserva o fluxo normal de aceite.
- O crédito do sinal recebido na origem continua considerado nas verificações de alteração de opcionais, horas e desfazer aceite manual.
- Sem migração de dados ou alteração de esquema. Não registra novos pagamentos.
- Validação local: compilação Python, parsing Jinja e testes de regressão. O ambiente local não dispõe de SQLAlchemy, portanto os testes de integração com o banco devem ser executados no ambiente da aplicação.

Arquivos: app.py, config.py, templates/admin/solicitacao_detalhe.html, test_edicao_repasse_278.py.
