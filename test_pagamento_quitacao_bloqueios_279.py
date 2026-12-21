"""Regressões da liquidação manual e dos bloqueios históricos."""
import ast
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace as NS
from test_recursos_parceria_249 import TREE, extrair

class HTTPException(Exception):
    def __init__(self, status_code, detail):
        self.status_code = status_code
        self.detail = detail

class TestQuitacao(unittest.TestCase):
    def setUp(self):
        ns = {"Decimal":Decimal,"HTTPException":HTTPException}
        self.centavos = extrair("_centavos_pagamento",ns)
        self.separar = extrair("_separar_pagamento_manual",ns)
        self.ajustar = extrair("_atualizar_desconto_quitacao",ns)
        self.recebido = extrair("_valor_recebido_pagamento",ns)

    def test_desconto_centavos_e_limite_inclusivo(self):
        self.assertEqual(self.separar(29950,30000,"pix"),(29950,50,0))
        self.assertEqual(self.separar(29500,30000,"dinheiro"),(29500,500,0))
        self.assertEqual(self.separar(29499,30000,"pix"),(29499,0,0))
        self.assertEqual(self.separar(10000,30000,"pix"),(10000,0,0))

    def test_caixinha_apenas_excedente(self):
        for forma in ["pix","dinheiro"]:
            self.assertEqual(self.separar(32000,30000,forma),(30000,0,2000))
        self.assertEqual(self.separar(30000,30000,"pix"),(30000,0,0))
        self.assertEqual(self.recebido(NS(valor=300,caixinha_centavos=2000)),320)

    def test_cartao_preserva_regra_e_nao_gera_ajuste(self):
        self.assertEqual(self.separar(29950,30000,"cartao"),(29950,0,0))
        with self.assertRaises(HTTPException):
            self.separar(32000,30000,"cartao")

    def test_saldo_zerado_nao_cria_segunda_caixinha(self):
        with self.assertRaises(HTTPException):
            self.separar(32000,0,"pix")

    def test_desconto_reversivel_sem_recebimento_ficticio(self):
        item=NS(valor=300,valor_desconto_quitacao=0)
        self.ajustar(item,0,50)
        self.assertEqual(item.valor,299.50)
        self.assertEqual(item.valor_desconto_quitacao,.50)
        self.ajustar(item,50,500)
        self.assertEqual(item.valor,295)
        self.ajustar(item,500,0)
        self.assertEqual((item.valor,item.valor_desconto_quitacao),(300,0))

    def test_centavos_exatos(self):
        self.assertEqual(self.centavos(299.99),29999)
        self.assertEqual(self.centavos(.1+.2),30)

    def test_saldo_inclui_sinal_e_so_principal_e_pagamento(self):
        fonte=ast.unparse(next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="confirmar_pagamento"))
        self.assertIn("_total_pagamentos_com_repasse",fonte)
        self.assertIn("valor=principal / 100",fonte)
        self.assertIn("caixinha_centavos=caixinha",fonte)
        self.assertIn("with_for_update",fonte)

    def test_contabilidade_e_repasse_incluem_caixinha_manual(self):
        for nome in ("financeiro_caixinha","financeiro_caixinha_repasse"):
            f=ast.unparse(next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name==nome))
            self.assertIn("_consulta_caixinhas_manuais",f)
        f=ast.unparse(next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="financeiro_lancar_pagamento_sistema"))
        self.assertIn("valor=_valor_recebido_pagamento(pagamento)",f)

class TestBloqueios(unittest.TestCase):
    def test_default_todos_e_busca_inclusiva(self):
        f=ast.unparse(next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="painel_bloqueios"))
        self.assertIn("get('periodo', 'todos')",f)
        self.assertIn("modelo.data_inicio <= dia",f)
        self.assertIn("modelo.data_fim >= dia",f)
        self.assertIn("modelo.data_fim < hoje",f)
        self.assertNotIn("BloqueioProduto.data_fim >= hoje",f)
        self.assertIn("BloqueioProduto.empresa_id == empresa.id",f)
        html=Path(__file__).with_name("templates").joinpath("admin/bloqueios.html").read_text()
        self.assertIn("Todos, inclusive passados",html)
        self.assertIn('name="data"',html)
        self.assertIn("Data passada",html)

if __name__=="__main__":
    unittest.main()
