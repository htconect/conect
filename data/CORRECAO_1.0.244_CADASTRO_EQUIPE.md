# Conect 1.0.244 — Cadastro de equipes

Corrige campos opcionais enviados vazios pelo formulário de criação de equipe, uma causa provável do HTTP 422 observado antes de qualquer SQL. A rota aceita ID e ordem como texto e os converte explicitamente; ID vazio ou zero indica criação, ordem vazia assume zero. O formulário inicia e limpa o ID com zero. A edição valida a empresa proprietária e mantém a opção de desativar uma equipe.

Arquivos alterados: app.py, config.py, templates/admin/empresas.html.

Não há alteração no banco de dados, no repasse de contratos, na operação nem no financeiro. O cadastro de equipe interno serve também para nomear uma equipe parceira; acesso operacional entre empresas e estoque de terceiros exigem definição das regras antes de implementar.

Validação: 5 testes HTTP isolados da rota real com banco simulado, 5 testes de renderização da versão anterior e compilação Python. Não executado no banco real nem no Render.

Commit sugerido: Conect 1.0.244 - Corrige cadastro de equipes
