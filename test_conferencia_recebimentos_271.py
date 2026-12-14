"""Regressões da conciliação por contrato e por data de pagamento."""
import ast
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from test_financeiro_simplificado_247 import TREE, extrair, FinanceiroSimplificadoVisualTest


class ConferenciaRecebimentosTest(unittest.TestCase):
    def setUp(self):
        self.compor = extrair("_compor_conferencia_recebimentos")

    def test_cenario_da_imagem_se_o_sinal_de_800_estiver_pendente(self):
        dados = dict(valor_contratado=2752.69, a_receber=197.91, total_recebido=1754.78)
        linhas = [(1754.78,1754.78,10,1,800)]
        r = self.compor(dados,linhas,{})
        self.assertEqual(r["pago_cliente_contratos"],2554.78)
        self.assertEqual(r["recebido_contratos_no_periodo"],1754.78)
        self.assertEqual(r["credito_repasses_contratos"],800)
        self.assertEqual(r["repasse_a_receber_contratos"],800)
        self.assertEqual(r["total_a_receber_cliente_repasse"],997.91)
        self.assertEqual(r["diferenca_registros_contratos"],0)

        # A baixa não duplica o pagamento do cliente nem o caixa local.
        baixado = self.compor(dados,linhas,{(10,1):800})
        self.assertEqual(baixado["pago_cliente_contratos"],2554.78)
        self.assertEqual(baixado["repasse_baixado_contratos"],800)
        self.assertEqual(baixado["repasse_a_receber_contratos"],0)
        self.assertEqual(baixado["total_a_receber_cliente_repasse"],197.91)
        self.assertEqual(baixado["recebido_contratos_no_periodo"],1754.78)

    def test_fora_do_periodo_outros_contratos_e_repasse_parcial(self):
        dados = dict(valor_contratado=1100, a_receber=100, total_recebido=700)
        # R$ 300 em pagamentos no período destes contratos, R$ 400 em
        # outro mês, R$ 300 na origem, R$ 400 de outros contratos no caixa.
        linhas=[(200,100,None,None,None),(500,200,10,1,300)]
        r=self.compor(dados,linhas,{(10,1):100,(10,99):999})
        self.assertEqual(r["pago_cliente_contratos"],1000)
        self.assertEqual(r["recebido_contratos_no_periodo"],300)
        self.assertEqual(r["recebido_contratos_fora_periodo"],400)
        self.assertEqual(r["recebido_outros_contratos"],400)
        self.assertEqual(r["repasse_baixado_contratos"],100)
        self.assertEqual(r["repasse_a_receber_contratos"],200)
        self.assertEqual(r["total_a_receber_cliente_repasse"],300)
        self.assertEqual(r["diferenca_registros_contratos"],0)

    def test_registro_que_nao_fecha_e_explicito(self):
        dados=dict(valor_contratado=1000,a_receber=200,total_recebido=500)
        r=self.compor(dados,[(500,500,None,None,None)],{})
        self.assertEqual(r["pago_cliente_contratos"],800)
        self.assertEqual(r["diferenca_registros_contratos"],300)
        # Zero e frações de centavos não criam pendência fictícia.
        d=dict(valor_contratado=0,a_receber=0,total_recebido=0)
        self.assertEqual(set(self.compor(d,[],{}).values()),{0})

    def test_limita_ao_contrato_empresa_e_origem_validada(self):
        f = next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="_conferencia_recebimentos_contratos")
        code=ast.unparse(f)
        for expressao in ("Pagamento.empresa_id == empresa_id",
                "Solicitacao.empresa_id == empresa_id",
                "_filtro_contratos_ativos_agenda()",
                "Solicitacao.data_evento.between(inicio, fim)",
                "Pagamento.data_pagamento.between(inicio, fim)",
                "origem.transferencia_copia_id == Solicitacao.id",
                "origem.empresa_transferida_id == empresa_id",
                "if (sid, eid) in origens"):
            self.assertIn(expressao,code)
        self.assertNotIn("db.commit",code)
        self.assertNotIn("db.add",code)

    def test_renderizacao_com_o_exemplo(self):
        b=FinanceiroSimplificadoVisualTest()
        b.setUp()
        dados=dict(valor_contratado=2752.69,a_receber=197.91,total_recebido=1754.78)
        r=self.compor(dados,[(1754.78,1754.78,11,1,800)],{})
        html=b.env.get_template("admin/recebimentos_contratos.html").render(
            **b.ctx(True), inicio=date(2026,12,1),fim=date(2026,12,31),
            total_contratos=8,total_confirmados=8,total_pendentes=0,
            recebido_cancelados=0,formas=[{"forma":"PIX","quantidade":4,"valor":1754.78}],
            **dados,**r)
        for texto in ("Pago pelos clientes","R$ 2.554,78","R$ 197,91",
                "R$ 800,00","R$ 997,91","Recebido no período","R$ 1.754,78",
                "Sinais pagos à empresa de origem","Repasse ainda a receber"):
            self.assertIn(texto,html)
        self.assertNotIn("Diferença nos registros a conferir",html)


if __name__=="__main__":
    unittest.main()
