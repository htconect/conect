# Conect 1.0.275 — Aviso de previsão de entrega

Base 1.0.274 (avaliação e caixinha).

A previsão é enviada pelo WhatsApp após a roteirização, antes de sair para as entregas. Usa a data e a hora salvas na rota, com janela de uma hora antes a uma hora depois. Não informa que a equipe já saiu ou que está se preparando para sair. Explica que a janela é uma estimativa sujeita a alterações, solicita que o cliente informe indisponibilidade com antecedência e orienta o contato em caso de dúvida.

- Uma única função monta o texto da fila e da ação individual de previsão de entrega, incluindo parcerias e empresa remetente.
- Mensagem antiga cadastrada não é concatenada à previsão de entrega, mesmo que contenha texto duplicado ou formatação inválida.
- Em caso de janela que cruza a meia-noite, mostra as datas correspondentes.
- Não envia aviso individual de entrega com data ou previsão inválida; solicita salvar a previsão antes.
- Mantém fluxo de envio manual do WhatsApp, próximo cliente, opção de pular, e mensagem separada de A caminho. O aviso de retirada continua usando o texto configurável anterior.

Validação: testes de JavaScript (mensagem duplicada, janela, data, envio manual, sequência, popup, seleção de contato, fim da fila), 23 testes Python de regressão (fila, parcerias, caixinha), sintaxe dos templates. Nenhum envio real foi efetuado.
