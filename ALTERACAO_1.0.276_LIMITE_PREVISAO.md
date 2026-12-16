# Conect 1.0.276 — Limite de previsão de chegada

Base 1.0.275 (mensagem única de previsão de entrega pelo WhatsApp).

- Aviso após roteirização usa 30 minutos de antecedência e 30 minutos depois da hora de entrega prevista.
- O final da previsão é sempre limitado pela data e hora de início do evento contratado.
- Exemplo: rota 08h30, evento 08h45 → aviso de 08h00 a 08h45. Rota 08h30, evento 10h00 → aviso de 08h00 a 09h00.
- O limite considera data e hora completas, inclusive se a entrega foi programada para a véspera.
- Se a previsão salva já estiver após o início do evento ou se o limite estiver ausente/inválido, não abre o WhatsApp; orienta a correção. Na fila, esses casos são sinalizados e não enviados.
- O botão individual e a fila usam o mesmo cálculo para operações próprias e parcerias. Preserva mensagem de chegada estimada, aviso de indisponibilidade, dúvidas e empresa remetente. Não altera o status para A caminho.
- A previsão em tempo real no botão A caminho permanece inalterada.
- Testes locais: JavaScript da fila e dos limites, 23 testes Python de regressão e sintaxe de templates. Nenhuma mensagem real foi disparada.
