# Conect 1.0.273 — Fila de previsões por WhatsApp na Operação

- Novo botão **Avisar entregas** ao lado das ferramentas de Operação.
- Usa somente os cards de entregas pendentes, roteirizadas, com previsão salva e telefone válido do filtro atual, incluindo parcerias visíveis e roteirizadas.
- Abre a conversa com a mensagem de previsão já cadastrada pela empresa, acrescida da data e hora planejadas. O operador envia no WhatsApp e confirma **Enviei · Próximo** para chamar o próximo cliente.
- Oferece a alternativa de contato do responsável no local e a opção Pular. Exibe a contagem de envios confirmados manualmente, pulados e sem telefone válido.
- Não acessa a API do WhatsApp, não envia automaticamente e não altera o status operacional, o financeiro ou o banco. A fila é local à página; atualizar a tela reinicia as marcações.
- Não há alterações no envio por e-mail nem migração de banco.

Validação local: 29 testes Python de renderização e regressão de operação/parcerias; teste JavaScript da fila com abertura simulada do WhatsApp.
