"""Regressão de privacidade do DTO real e renderização de telas da parceria."""
import ast
from datetime import date, time
import re
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from urllib.parse import quote
from jinja2 import Environment, FileSystemLoader, select_autoescape
from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest


def dados_teste(valor=987654, valor_pago=555555):
    dia = date(2026, 12, 11)
    sol = NS(id=101, cliente=NS(nome="Ana", telefone="21999998888", cpf="CPF_SECRETO"),
             itens=[NS(nome="Equipamento exclusivo KRJ", quantidade=2, valor_total=987654)],
             opcionais_contrato=[NS(nome="Pedestal", quantidade=3, valor_total=987654)],
             analise_estoque_view={"recursos":[{"nome":"Microfone","necessario":2,"disponivel":999999}]},
             valor=valor, valor_pago=valor_pago, pagamentos=["PAGAMENTO_SECRETO"],
             public_token="TOKEN_SECRETO", observacoes="OBSERVACAO_FINANCEIRA_SECRETA",
             data_evento=dia, hora_inicio=time(18), hora_fim=time(23), retirada_obrigatoria=True,
             retirada_data=dia, retirada_hora=time(23), local_nome="Salão",
             acesso_local="Elevador", local_responsavel_nome="Bia", local_responsavel_telefone="21988887777",
             retirada_responsavel_nome="Caio", retirada_responsavel_telefone="21977776666")
    agenda = NS(id=123, solicitacao=sol, data=dia, hora_inicio=time(15), tipo_evento="entrega",
                status_operacional="pendente", instrucoes_parceira="Levar pela portaria lateral.")
    endereco = {"endereco":"Rua teste","numero":"123","complemento":"Bloco 2","bairro":"Centro",
                "cidade":"Rio de Janeiro","estado":"RJ","cep":"20000000"}
    source = ast.parse(Path(__file__).with_name("app.py").read_text())
    func = next(x for x in source.body if isinstance(x, ast.FunctionDef) and x.name == "_dados_operacao_parceira")
    ns = dict(globals(), Agenda=object, dados_endereco_solicitacao=lambda s:endereco,
              endereco_rota_solicitacao=lambda s:"Rua teste, 123, Centro")
    exec(compile(ast.Module(body=[func], type_ignores=[]), "app.py", "exec"), ns)
    return ns["_dados_operacao_parceira"](agenda,"Karaoke RJ","Viviokê")


class ParceriaVisualTest(unittest.TestCase):
    def setUp(self):
        self.base = AgendaOperacaoVisualTest()
        self.base.setUp()
        self.base.env.autoescape = select_autoescape(["html"])
        self.dados = dados_teste()

    def test_dto_apenas_saldo_sem_outros_dados_financeiros(self):
        dados = repr(self.dados)
        for sigilo in ("987654","555555","999999","CPF_SECRETO","PAGAMENTO_SECRETO","TOKEN_SECRETO","OBSERVACAO_FINANCEIRA_SECRETA"):
            self.assertNotIn(sigilo,dados)
        self.assertEqual(self.dados["saldo_restante"],432099.0)
        self.assertTrue(self.dados["saldo_pendente"])
        self.assertEqual(self.dados["opcionais"],[{"nome":"Pedestal","quantidade":3}])
        self.assertEqual(self.dados["recursos"],[{"nome":"Microfone","quantidade":2}])

    def test_operacao_recebida_com_solicitacao_sem_financeiro(self):
        html=self.base.render("preparar", itens=[], itens_timeline=[{"tipo_linha":"parceria","dados":self.dados,"enviado":False}])
        for esperado in ("Recebida de Karaoke RJ","3x Pedestal","2x Microfone","Bloco 2","21999998888","21988887777",
                         "21977776666","Equipamento exclusivo KRJ","/parceria/123/contrato","/parceria/123/concluir","/parceria/123/a-caminho","/parceria/123/solicitar-saldo","Solicitar saldo + caixinha opcional",'data-parceria-acao="a-caminho"'):
            self.assertIn(esperado,html)
        for proibido in ("987654","555555","CPF_SECRETO","TOKEN_SECRETO","/painel/solicitacao/101","Registrar pagamento"):
            self.assertNotIn(proibido,html)
        self.assertIn("/parceria/123/concluir",html)
        self.assertIn("Falta receber: R$ 432099.0",html)
        self.assertIn('saldo-operacao-detalhe saldo-pendente',html)

    def test_operacao_enviada(self):
        html=self.base.render("preparar", itens=[], itens_timeline=[{"tipo_linha":"parceria","dados":self.dados,"enviado":True}])
        self.assertIn("Enviada para Viviokê",html)
        self.assertIn("/parceria/123/recolher",html)
        self.assertNotIn("/parceria/123/concluir",html)
        self.assertIn("/parceria/123/solicitar-saldo",html)
        self.assertIn('data-parceria-acao="a-caminho"',html)
        self.assertIn('data-parceria-enviada="1"',html)

    def test_saldo_quitado_em_ambas_as_direcoes(self):
        for pago in (750,800):
            d=dados_teste(valor=750,valor_pago=pago)
            self.assertFalse(d["saldo_pendente"])
            self.assertEqual(d["saldo_restante"],0.0)
            for enviado in (True,False):
                html=self.base.render("preparar",itens=[],itens_timeline=[{"tipo_linha":"parceria","dados":d,"enviado":enviado}])
                self.assertIn("Quitado",html)
                self.assertIn("saldo-operacao-detalhe saldo-quitado",html)
                self.assertNotIn('data-parceria-saldo-url="/painel/reservas/parceria/123/solicitar-saldo"',html)
                self.assertNotIn("Falta receber: R$",html)
                if not enviado:
                    self.assertIn("/parceria/123/concluir",html)

    def test_resumo_contrato_operacional(self):
        html=self.base.render("contrato_operacional_parceira",dados=self.dados)
        for esperado in ("Contrato operacional #101","Somente leitura","3x Pedestal","Bloco 2","Levar pela portaria lateral"):
            self.assertIn(esperado,html)
        self.assertNotIn("987654",html)
        self.assertNotIn("TOKEN_SECRETO",html)

    def test_seletor_responsavel(self):
        html=self.base.render("preparar", itens=[self.base.agenda],
             itens_timeline=[{"tipo_linha":"agenda","agenda":self.base.agenda}],
             parceiros_operacionais=[NS(id=2,nome="Viviokê")])
        self.assertIn('value="empresa:2"',html)
        self.assertIn('Empresas parceiras',html)
        self.assertIn('instrucoes_parceira',html)


if __name__ == "__main__":
    unittest.main()
