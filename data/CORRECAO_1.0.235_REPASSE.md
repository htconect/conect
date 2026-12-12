# Conect 1.0.235
- Aplica sobre a versão 1.0.234 (arquivos app.py e template completos, cumulativos).
- Valida a reserva física na origem e no destino antes do commit; falha reverte tudo. A disponibilidade é calculada por reserva, não pela alteração da quantidade física cadastrada.
- Contratos antigos: abrir original, selecionar mesma empresa e salvar novamente. Não há migração automática; repasses já iniciados operacionalmente continuam bloqueados para alteração.
- Sinal/valor já recebido permanece no financeiro de origem e gera repasse a pagar por meio do mecanismo existente de conciliação; destino tem crédito no contrato sem duplicar pagamento bancário e recebe o saldo do cliente. O saldo não aparece mais a receber na origem. Repasses internos entram na posição pela data do repasse, inclusive quando o evento é futuro.
- Links públicos de contrato/checkout da origem redirecionam ao destino; cobranças pendentes são encerradas localmente. Links externos já emitidos pela InfinitePay não podem ser revogados por esta alteração; pagamento tardio atualiza o repasse, sujeito à conciliação e revisão em caso de pagamento excedente.
- Não permite mudar/remover o destino após pagamentos no destino ou conciliação bancária de repasse sem desfazê-los.
- 10 testes passaram em SQLite, inclusive autoflush=False (configuração real), vitrine, financeiro, saldo após pagamento e revalidação. Não testado no PostgreSQL de produção, no Render ou em APIs externas. A causa específica da indisponibilidade reportada em produção não pôde ser reproduzida com os dados fornecidos.
