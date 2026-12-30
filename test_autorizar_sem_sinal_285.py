"""Regressões locais: exceção comercial não é baixa financeira."""
import ast
import unittest
from datetime import datetime, date, timedelta
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock

ROOT = Path(__file__).parent
TREE = ast.parse((ROOT / "app.py").read_text())
FUNCS = {n.name: n for n in TREE.body if isinstance(n, ast.FunctionDef)}
AGORA = datetime(2026, 12, 30, 14)

class HTTPError(Exception):
    def __init__(self, status_code, detail=None):
        self.status_code, self.detail = status_code, detail

class TestSemSinal(unittest.TestCase):
    def setUp(self):
        self.item = NS(id=21, empresa_id=1, contrato_id=8, status="reserva_confirmada",
                       cancelado_em=None, empresa_transferida_id=None, valor=320.11,
                       sinal=100, valor_pago=0, sinal_recebido=False,
                       pagamento_confirmado_em=None, sinal_dispensado_em=None,
                       sinal_dispensado_por=None, itens=[NS(quantidade=1)])
        self.empresa = NS(id=1, exige_sinal=True, infinitepay_valor_sinal=100)
        self.request = NS(session={"acessos": {"agenda": True}, "usuario_nome": "Atendente"})
        self.db = Mock()
        self.db.query.return_value.filter_by.return_value.with_for_update.return_value.first.return_value = self.item
        self.ns = dict(Request=object, Empresa=NS, Session=object, Solicitacao=NS,
                       Form=lambda x:x, Depends=lambda x:None, get_db=None, empresa_logada=None,
                       HTTPException=HTTPError, RedirectResponse=lambda url, status_code: NS(url=url, status_code=status_code),
                       agora_utc=lambda: AGORA, _proteger_edicao_repasse=Mock(),
                       _validar_estoque_antes_de_confirmar=Mock(),
                       _aprovar_contrato_apos_pagamento=Mock(side_effect=lambda db,empresa,item:setattr(item,"status","reserva_confirmada")),
                       _infinitepay_habilitada=lambda emp: True)
        for constante in TREE.body:
            if isinstance(constante, ast.Assign) and any(isinstance(t,ast.Name) and t.id in
                {"STATUS_CONTRATO_ACEITO","STATUS_CONTRATO_PENDENTE_ACEITE"} for t in constante.targets):
                exec(compile(ast.Module(body=[constante],type_ignores=[]),"app.py","exec"),self.ns)
        for nome in ("status_contrato_aceito", "pode_autorizar_sinal", "pode_autorizar_sem_sinal",
                     "reserva_tem_itens", "_quantidade_equipamentos_contrato",
                     "_sinal_infinitepay_contrato", "_valor_pagamento_manual_sugerido",
                     "_valor_minimo_confirmacao_contrato", "_saldo_contrato", "autorizar_sem_sinal"):
            func = ast.parse(ast.unparse(FUNCS[nome])).body[0]
            func.decorator_list=[]
            exec(compile(ast.Module(body=[func],type_ignores=[]),"app.py","exec"),self.ns)

    def autorizar(self, origem=""):
        return self.ns["autorizar_sem_sinal"](21,self.request,origem,self.db,self.empresa)

    def test_autorizacao_nao_altera_valor_recebido_nem_sinal(self):
        resposta = self.autorizar("painel")
        self.assertEqual(resposta.url,"/painel")
        self.assertEqual(self.item.sinal_dispensado_em, AGORA)
        self.assertEqual(self.item.sinal_dispensado_por,"Atendente")
        self.assertEqual((self.item.valor,self.item.sinal,self.item.valor_pago,
                          self.item.sinal_recebido,self.item.pagamento_confirmado_em),
                         (320.11,100,0,False,None))
        self.assertEqual(self.ns["_saldo_contrato"](self.item),320.11)
        self.db.add.assert_not_called()
        self.db.commit.assert_called_once()
        self.ns["_aprovar_contrato_apos_pagamento"].assert_not_called()

    def test_sugestao_e_cobranca_apenas_saldo(self):
        self.assertEqual(self.ns["_sinal_infinitepay_contrato"](self.empresa,self.item),100)
        self.assertEqual(self.ns["_valor_pagamento_manual_sugerido"](self.empresa,self.item),100)
        self.autorizar()
        self.assertEqual(self.ns["_sinal_infinitepay_contrato"](self.empresa,self.item),0)
        self.assertEqual(self.ns["_valor_minimo_confirmacao_contrato"](self.item,self.empresa),0)
        self.assertEqual(self.ns["_valor_pagamento_manual_sugerido"](self.empresa,self.item),320.11)
        self.item.valor_pago=100
        self.assertEqual(self.ns["_valor_pagamento_manual_sugerido"](self.empresa,self.item),220.11)

    def test_periodo_tambem_dispensa(self):
        self.item.data_evento=date(2026,12,31)
        self.item.retirada_data=self.item.data_evento+timedelta(days=2)
        self.item.retirada_obrigatoria=True
        self.item.status="aguardando_aceite"
        self.assertEqual(self.ns["_sinal_infinitepay_contrato"](self.empresa,self.item),200)
        self.autorizar()
        self.assertEqual(self.ns["_sinal_infinitepay_contrato"](self.empresa,self.item),0)
        self.assertEqual(self.item.status,"aguardando_aceite")

    def test_legado_confirma_reserva_com_estoque(self):
        self.item.status="aceite_pagamento_pendente"
        self.autorizar()
        self.ns["_validar_estoque_antes_de_confirmar"].assert_called_once_with(self.db,self.empresa,self.item)
        self.ns["_aprovar_contrato_apos_pagamento"].assert_called_once()
        self.assertEqual(self.item.status,"reserva_confirmada")
        self.assertEqual(self.item.valor_pago,0)

    def test_aceito_antigo_habilita_checkout_integral(self):
        self.item.status="aceito"
        self.autorizar()
        self.assertEqual(self.item.status,"reserva_confirmada")
        self.ns["_aprovar_contrato_apos_pagamento"].assert_not_called()

    def test_idempotente(self):
        self.autorizar()
        self.autorizar()
        self.db.commit.assert_called_once()

    def test_sem_permissao(self):
        self.request.session={"acessos":{"operacao":True}}
        with self.assertRaises(HTTPError) as e:
            self.autorizar()
        self.assertEqual(e.exception.status_code,403)
        self.db.query.assert_not_called()

    def test_empresa_diferente(self):
        self.db.query.return_value.filter_by.return_value.with_for_update.return_value.first.return_value=None
        with self.assertRaises(HTTPError) as e:
            self.autorizar()
        self.assertEqual(e.exception.status_code,404)
        self.db.query.return_value.filter_by.assert_called_once_with(id=21,empresa_id=1)

    def test_bloqueia_cancelada_repasse_ou_ja_pago(self):
        for campo,valor in [("status","cancelada"),("cancelado_em",AGORA),
                             ("empresa_transferida_id",9),("valor_pago",100),("itens",[])]:
            anterior=getattr(self.item,campo)
            setattr(self.item,campo,valor)
            with self.assertRaises(HTTPError) as e:
                self.autorizar()
            self.assertEqual(e.exception.status_code,409)
            setattr(self.item,campo,anterior)
        self.db.commit.assert_not_called()

    def test_pendencias_e_envio(self):
        app=(ROOT/"app.py").read_text()
        self.assertIn("Solicitacao.sinal_dispensado_em.is_(None)",app)
        self.assertIn("or_(Solicitacao.valor_pago > 0.009, Solicitacao.sinal_dispensado_em.isnot(None))",app)
        for nome in ("compartilhar_contrato_whatsapp","confirmar_envio_contrato_manual","_agenda_resumo_mensal"):
            self.assertIn("sinal_dispensado_em",ast.unparse(FUNCS[nome]))
        for arq in ("admin/painel.html","admin/solicitacao_detalhe.html"):
            self.assertIn("Autorizar sem sinal",(ROOT/"templates"/arq).read_text())

if __name__ == "__main__":
    unittest.main()
