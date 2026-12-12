"""Regressões do cálculo automático do repasse interno e formulário."""
import ast
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from jinja2 import Environment
from test_recursos_parceria_249 import TREE,extrair

class TestRepasseAutomatico(unittest.TestCase):
    def setUp(self):
        self.valor=extrair("_valor_repasse_recebido",{})
        self.interno=extrair("_empresa_repasse_interno",{})
    def test_valor_recebido_e_nao_sinal_previsto(self):
        for bruto,esperado in [(None,0),(0,0),(100,100),(50,50),(750,750),(-10,0),(100.00000001,100)]:
            self.assertEqual(self.valor(bruto),esperado)
    def test_destino_interno_ou_externo(self):
        for nome in ("Viviokê","Karaoke RJ"):
            self.assertTrue(self.interno(NS(nome=nome)))
        for nome in ("Outros"," OUTRO ","externo","Empresa Externa"):
            self.assertFalse(self.interno(NS(nome=nome)))
    def test_calculo_servidor_reconsulta_pagamentos(self):
        fun=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="transferir_solicitacao_empresa")
        fonte=ast.unparse(fun)
        interno=fonte.split("if destino_e_interno:",1)[1].split("else:",1)[0]
        self.assertIn("func.sum(Pagamento.valor)",interno)
        self.assertIn("empresa_id=empresa.id, solicitacao_id=item.id",interno)
        self.assertIn("repasse = _valor_repasse_recebido(total_recebido)",interno)
        self.assertNotIn("valor_repasse or",interno)
        self.assertNotIn("item.sinal",interno)
        self.assertIn("_aplicar_total_pagamento_solicitacao(item, repasse)",interno)
    def render(self,destino):
        fonte=Path(__file__).with_name("templates").joinpath("admin/solicitacao_detalhe.html").read_text()
        bloco=fonte.split("{% set externos = ids_repasse_externo",1)[1].split("<small>Para repasses anteriores",1)[0]
        env=Environment(autoescape=True)
        env.filters["moeda_br"]=lambda v:f"{v:.2f}".replace(".",",")
        return env.from_string("{% set externos = ids_repasse_externo"+bloco).render(
            item=NS(empresa_transferida_id=destino,valor_repasse=120),
            empresas_transferencia=[NS(id=2,nome="Viviokê"),NS(id=3,nome="Outros")],
            ids_repasse_externo={3},repasse_automatico=75,pago=75)
    def test_formulario_interno_sem_edicao(self):
        html=self.render(2)
        self.assertIn("R$ 75,00",html)
        self.assertIn('id="repasse-externo-manual" hidden',html)
        self.assertIn('placeholder="Ex.: 1.500,00" disabled',html)
        self.assertIn('value="2" data-repasse-externo="0" selected',html)
    def test_formulario_externo_preserva_valor(self):
        html=self.render(3)
        self.assertIn('id="repasse-automatico" hidden',html)
        self.assertIn('value="120,00"',html)
        self.assertIn('value="3" data-repasse-externo="1" selected',html)
        self.assertNotIn('placeholder="Ex.: 1.500,00" disabled',html)

if __name__=="__main__":unittest.main()
