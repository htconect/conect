# Conect 1.0.272 — edição de horário de contratos

- Na edição completa, a configuração da retirada fica visível.
- Retirada em cortesia (dia seguinte) não envia nem valida horário obrigatório oculto.
- Se a retirada no mesmo dia veio do término do evento, a hora fica automática e segue o início alterado, respeitando a duração contratada e o limite da empresa.
- Retiradas com hora específica continuam editáveis, sem confundir com horas adicionais; o limite e a proibição de retirada antes do término continuam valendo para retirada no mesmo dia.
- Retirada em outra data (combos/reservas por período) mantém a data e não recebe automaticamente um horário que antes não estava definido.
- Mantém a duração gravada quando item e tipo de evento não mudam, e os marcadores de origem da Vitrine nas observações.
- Sem migração de banco.

Testes locais: regressões da edição, validação da retirada obrigatória e conferência de recebimentos (24 testes); compilação Python/Jinja e simulação JavaScript dos campos. Não envolve acesso ao banco de produção nem deploy.
