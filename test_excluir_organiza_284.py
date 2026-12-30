"""Regressões da exclusão de saldos importados, sem tocar no banco real."""
import ast
import re
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parent
TREE = ast.parse((ROOT / "app.py").read_text())
ROUTE = next(n for n in TREE.body if isinstance(n, ast.FunctionDef)
             and n.name == "financeiro_excluir_organiza")
TEMPLATE = (ROOT / "templates/admin/financeiro.html").read_text()


class HTTPError(Exception):
    def __init__(self, status, detail=None):
        self.status_code = status
        self.detail = detail


class Conflict(Exception):
    pass


def rota():
    f = ast.parse(ast.unparse(ROUTE)).body[0]
    f.decorator_list = []
    modelos = [NS(id=object(), organiza_lancamento_id=object()) for _ in range(4)]
    ns = dict(Request=object, Session=object, Empresa=object, Form=lambda x: x,
              Depends=lambda x: None, get_db=None, empresa_logada=None,
              HTTPException=HTTPError, IntegrityError=Conflict, Decimal=Decimal,
              usuario_pode_financeiro=Mock(return_value=True),
              redirect_preservando_filtros=Mock(return_value="redirecionado"),
              logger=Mock())
    for nome, modelo in zip(("LancamentoOrganiza", "VinculoOrganizaFinanceiro",
                             "LancamentoBanco", "LancamentoManualFinanceiro"), modelos):
        ns[nome] = modelo
    exec(compile(ast.Module(body=[f], type_ignores=[]), "app.py", "exec"), ns)
    return ns, modelos


class ExcluirOrganizaTest(unittest.TestCase):
    def setUp(self):
        self.ns, self.modelos = rota()
        self.func = self.ns["financeiro_excluir_organiza"]
        self.db = Mock()
        self.registro = NS(id=18, empresa_id=1, falta_receber=Decimal("730.00"))
        self.empresa = NS(id=1, financeiro_simplificado=False)
        self.req = NS()
        self.consulta_item = Mock()
        self.consulta_item.filter_by.return_value.with_for_update.return_value.first.return_value = self.registro
        self.consultas = [Mock() for _ in range(3)]
        for q in self.consultas:
            q.filter.return_value.first.return_value = None
        def query(modelo):
            if modelo is self.modelos[0]:
                return self.consulta_item
            return next(q for m, q in zip(self.modelos[1:], self.consultas) if modelo is m.id)
        self.db.query.side_effect = query

    def executar(self, centavos=73000):
        return self.func(self.req, 18, centavos, self.db, self.empresa)

    def negar(self, status, centavos=73000):
        with self.assertRaises(HTTPError) as ctx:
            self.executar(centavos)
        self.assertEqual(ctx.exception.status_code, status)
        self.db.delete.assert_not_called()
        self.db.commit.assert_not_called()

    def test_exclui_apenas_item_importado_correto(self):
        self.assertEqual(self.executar(), "redirecionado")
        self.consulta_item.filter_by.assert_called_once_with(id=18, empresa_id=1)
        self.consulta_item.filter_by.return_value.with_for_update.assert_called_once()
        self.db.delete.assert_called_once_with(self.registro)
        self.db.commit.assert_called_once()
        self.ns["redirect_preservando_filtros"].assert_called_once_with(self.req)

    def test_nao_exclui_outra_empresa_ou_id_inexistente(self):
        self.consulta_item.filter_by.return_value.with_for_update.return_value.first.return_value = None
        self.negar(404)

    def test_permissao(self):
        self.ns["usuario_pode_financeiro"].return_value = False
        self.negar(403)
        self.db.query.assert_not_called()

    def test_financeiro_simplificado(self):
        self.empresa.financeiro_simplificado = True
        self.negar(403)

    def test_saldo_atualizado(self):
        self.registro.falta_receber = Decimal("750.00")
        self.negar(409)

    def test_saldo_quitado(self):
        self.registro.falta_receber = Decimal("0.00")
        self.negar(409, 0)

    def test_todos_tipos_de_vinculo_protegidos(self):
        for q in self.consultas:
            with self.subTest(q=q):
                q.filter.return_value.first.return_value = (42,)
                self.negar(409)
                q.filter.return_value.first.return_value = None

    def test_conflito_no_commit_preserva_dados(self):
        self.db.commit.side_effect = Conflict()
        with self.assertRaises(HTTPError) as ctx:
            self.executar()
        self.assertEqual(ctx.exception.status_code, 409)
        self.db.rollback.assert_called_once()

    def test_uma_acao_nas_tres_abas(self):
        self.assertEqual(TEMPLATE.count("{{ excluir_espelho_organiza(item) }}"), 3)
        self.assertIn("method=\"post\" action=\"/painel/financeiro/organiza/", TEMPLATE)
        self.assertIn("ids_organiza_com_vinculo", TEMPLATE)
        self.assertIn("Se for enviado novamente, poderá reaparecer", TEMPLATE)

    def test_render_lixeira_e_valor(self):
        try:
            from jinja2 import Environment
        except ModuleNotFoundError:
            self.skipTest("Requer Jinja2")
        env = Environment()
        trecho = re.search(r"{% macro excluir_espelho_organiza.*?{%- endmacro %}", TEMPLATE, re.S).group()
        tpl = env.from_string(trecho + "{{ excluir_espelho_organiza(item) }}")
        html = tpl.render(item=self.registro, ids_organiza_com_vinculo=set())
        self.assertIn('/painel/financeiro/organiza/18/excluir', html)
        self.assertIn('value="73000"', html)
        self.assertEqual(tpl.render(item=self.registro, ids_organiza_com_vinculo={18}).strip(), "")
        self.registro.falta_receber = Decimal("0.00")
        self.assertEqual(tpl.render(item=self.registro, ids_organiza_com_vinculo=set()).strip(), "")


if __name__ == "__main__":
    unittest.main()
