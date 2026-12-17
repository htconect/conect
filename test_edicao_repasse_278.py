"""Regressões da titularidade após repasse total (sem dependência de banco)."""
import ast
import unittest
from types import SimpleNamespace as NS
from test_recursos_parceria_249 import TREE, extrair

class HTTPException(Exception):
    def __init__(self, status_code, detail):
        self.status_code = status_code
        self.detail = detail

class TestEdicaoRepasse(unittest.TestCase):
    def setUp(self):
        self.origem = NS(id=10, empresa_id=1, transferencia_copia_id=20,
                         transferencia_origem_id=None, empresa_transferida_id=2,
                         valor_repasse=100.0, cancelado_em=None)
        self.destino = NS(id=20, empresa_id=2, transferencia_copia_id=None,
                          transferencia_origem_id=10, empresa_transferida_id=None,
                          humiat_status="transferencia_estoque_validado", cancelado_em=None)
        self.db = NS(get=lambda model, id: {10:self.origem, 20:self.destino}.get(id))
        ns = dict(Solicitacao=object, object_session=lambda item:self.db, HTTPException=HTTPException)
        self.copia = extrair("_copia_repasse_validada",ns)
        self.reserva = extrair("_reserva_fisica_local",ns)
        self.proteger = extrair("_proteger_edicao_repasse",ns)
        self.credito = extrair("_credito_sinal_repasse",ns)
        self.agenda = extrair("_agenda_empresa_executora",ns)

    def test_contrato_recebido_editavel_origem_protegida(self):
        self.proteger(self.destino)
        with self.assertRaises(HTTPException) as erro:
            self.proteger(self.origem)
        self.assertEqual(erro.exception.status_code,409)
        self.assertTrue(self.agenda(self.destino))
        self.assertFalse(self.agenda(self.origem))

    def test_cancelamento_destino_nao_devolve_reserva_ou_sinal(self):
        self.destino.cancelado_em = object()
        self.assertIs(self.copia(self.db,self.origem),self.destino)
        self.assertFalse(self.reserva(self.origem))
        self.assertFalse(self.reserva(self.destino))
        self.assertEqual(self.credito(self.db,self.destino),100.0)
        self.proteger(self.destino)

    def test_copia_legada_ou_desvinculada_nao_editavel(self):
        self.destino.humiat_status = "transferencia_interna"
        with self.assertRaises(HTTPException):
            self.proteger(self.destino)
        self.assertTrue(self.reserva(self.origem))
        self.destino.humiat_status = "transferencia_estoque_validado"
        self.origem.transferencia_copia_id = None
        with self.assertRaises(HTTPException):
            self.proteger(self.destino)
        self.assertEqual(self.credito(self.db,self.destino),0.0)

    def test_copia_empresa_errada_bloqueada(self):
        self.destino.empresa_id = 3
        with self.assertRaises(HTTPException):
            self.proteger(self.destino)

    def test_contrato_normal_editavel(self):
        self.origem.transferencia_copia_id = None
        self.proteger(self.origem)

    def test_sql_nao_reabre_origem_cancelada_no_destino(self):
        fonte = ast.unparse(next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="_filtro_reserva_fisica"))
        self.assertNotIn("copia.cancelado_em",fonte)
        self.assertIn("Solicitacao.cancelado_em.is_(None)",fonte)

    def test_mesmo_repasse_nao_sobrescreve_destino(self):
        fonte = ast.unparse(next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="transferir_solicitacao_empresa"))
        no_reenvio = fonte.index("if empresa_destino_id == item.empresa_transferida_id and _copia_repasse_validada")
        self.assertIn("return RedirectResponse",fonte[no_reenvio:fonte.index("ids_contratos",no_reenvio)])
        self.assertLess(no_reenvio,fonte.index("_sincronizar_copia_transferencia"))

    def test_edicao_completa_revalida_estoque_se_mudou(self):
        fonte = ast.unparse(next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="salvar_solicitacao_completa"))
        self.assertIn("assinatura_anterior != _assinatura_estoque_edicao(db, item)",fonte)
        self.assertIn("_validar_estoque_antes_de_confirmar(db, empresa, item)",fonte)

if __name__ == "__main__":
    unittest.main()
