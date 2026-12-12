# Conect 1.0.248 — Roteirização manual da empresa parceira

- A operação recebida (card turquesa) apresenta os campos Equipe, Data, Hora e Salvar roteiro. A empresa executora escolhe suas equipes, não as da origem.
- A entrega não pode ser marcada após o início do evento (data e hora). Entrega antecipada tem confirmação na interface. Retirada obrigatória conserva data/hora contratual; a comum não pode ser antes do término do evento. Somente etapas pendentes podem ser roteirizadas.
- Ao salvar, ambos os painéis mostram data/hora e equipe da executora, com o mesmo status. O card informa o horário operacional e o início do evento. Não altera horários do evento, contrato, estoque, opcionais, pagamentos ou propriedade.
- O filtro de equipes da executora passa a separar operações recebidas por equipe; gestores veem também as ainda não roteirizadas. Usuários restritos só operam as atribuídas às suas equipes autorizadas.
- O botão Calcular tempo já existente inclui as operações recebidas salvas junto com as próprias da equipe e exclui as enviadas. Usa localização existente da origem ou estimativa, sem gravar geocodificação na empresa alheia.
- Mantém a delegação independente por entrega/retirada. Recolher a operação remove os dados de equipe da parceira.
- Não modifica a geração automática de rotas da Inteligência Logística, nem a integração Google Agenda.
- Migração idempotente de duas colunas no startup normal; registros antigos continuam compartilhados e pendentes de roteirização pela empresa executora.
- Inclui financeiro simplificado da 1.0.247.

Validação: 41 testes locais aprovados (29 executados no Python do sistema, com 1 ignorado por SQLAlchemy ausente; 13 no Python principal). Testes SQL reais atualizados, ainda não executados neste ambiente. Não publicado no Render.

Commit: 1.0.248 - Roteirizacao independente da empresa parceira
