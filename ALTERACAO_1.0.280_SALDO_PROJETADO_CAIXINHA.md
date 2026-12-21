# Conect 1.0.280 — saldo projetado e caixinha arredondada

- Restabelece a visibilidade do indicador saldo projetado (saldo livre de todos os bancos, mais a receber, menos a pagar do período selecionado). A caixinha reservada passa para o botão no cabeçalho; continua separada do patrimônio disponível da empresa.
- O resumo financeiro mantém oito indicadores e usa colunas responsivas para evitar cortes.
- Após avaliação ou ao pular a avaliação, oferece três totais arredondados quando possível. Para o saldo de R$ 320,11, as opções são R$ 321,00, R$ 323,00 e R$ 325,00 (caixinhas de R$ 0,89, R$ 2,89 e R$ 4,89). O cliente também pode escolher outro valor ou pagar somente o saldo. Nenhum adicional é pré-selecionado.
- A contribuição é registrada separadamente; o saldo original do contrato não muda. Para contrato quitado, mantém as opções de R$ 5, R$ 10 e R$ 20.
- Não sugere novo adicional quando já houve contribuição registrada. Caso exista cobrança ativa, preserva a cobrança e, se o saldo mudou antes do checkout, pede nova conferência.
- Não exige migração nova; usa os campos e regras já existentes na versão 1.0.279.
- Validação local: 66 testes de regressão, compilação de Python e renderização de template Jinja com dados de teste. Ainda não validado visualmente em navegador nem publicado.
