"""Regressões da lista de conferência da Operação."""
import unittest
from datetime import date
from types import SimpleNamespace as NS
from test_recursos_parceria_249 import extrair
from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest

class TestListaOpcionais(unittest.TestCase):
    def setUp(self):
        self.lista=extrair("_lista_opcionais_operacao",{})
        self.dia=date(2026,12,11)
        self.op=lambda nome,qtd,empresa=1:NS(nome=nome,quantidade=qtd,empresa_id=empresa,valor_total=99999)
    def agenda(self,sid,cliente,opcionais,tipo="entrega",status="pendente"):
        sol=NS(id=sid,empresa_id=1,cliente=NS(nome=cliente),opcionais_contrato=opcionais)
        return {"tipo_linha":"agenda","agenda":NS(solicitacao=sol,tipo_evento=tipo,data=self.dia,status_operacional=status)}
    def parceria(self,sid,nome,opcionais,tipo="retirada",enviado=False):
        return {"tipo_linha":"parceria","enviado":enviado,"dados":{
            "contrato_id":sid,"contatos":[{"nome":nome}],"opcionais":opcionais,
            "tipo":tipo,"data":self.dia,"status":"pendente","origem":"Karaoke RJ","parceira":"Viviokê"}}
    def test_total_por_opcional_sem_duplicar_entrega_retirada(self):
        ops=[self.op("Pedestal",2),self.op("pedestal",1),self.op("Mesa de apoio",1), self.op("Invasor",10,empresa=88)]
        a=self.agenda(1,"Ana",ops)
        b=self.agenda(1,"Ana",ops,"retirada")
        c=self.agenda(2,"Bia",[self.op("Pedestal",1)])
        r=self.lista([a,b,c,{"tipo_linha":"pausa"}])
        self.assertEqual(r["total"],5)
        self.assertEqual(r["contratos"],2)
        grupos={g["nome"]:g for g in r["grupos"]}
        self.assertEqual(grupos["Pedestal"]["quantidade"],4)
        self.assertEqual(len(grupos["Pedestal"]["contratos"][0]["etapas"]),2)
        self.assertNotIn("Invasor",repr(r))
        self.assertNotIn("99999",repr(r))
    def test_parceria_propria_e_recebida_no_mesmo_filtro(self):
        r=self.lista([self.agenda(1,"Ana",[self.op("Mesa",1)]),
                      self.parceria(1,"Ana",[{"nome":"Mesa","quantidade":1}],enviado=True),
                      self.parceria(2,"Bia",[{"nome":"Mesa","quantidade":2}])])
        self.assertEqual(r["total"],3)
        self.assertIn("Enviada para Viviokê",repr(r))
        self.assertIn("Recebida de Karaoke RJ",repr(r))
    def test_sem_opcionais(self):
        self.assertEqual(self.lista([self.agenda(1,"Ana",[]),{"tipo_linha":"pausa"}]),{"grupos":[],"total":0,"contratos":0})
    def test_encerrado_identificado_e_zero_ignorado(self):
        r=self.lista([self.agenda(1,"Ana",[self.op("TV",1),self.op("Mesa",0)],status="concluido")])
        self.assertEqual(r["total"],1)
        self.assertIn("Encerrado",repr(r))
    def test_render_checklist(self):
        ctx=AgendaOperacaoVisualTest();ctx.setUp()
        r=self.lista([self.agenda(1,"Ana",[self.op("Pedestal",2)])])
        html=ctx.render("preparar",itens=[],itens_timeline=[],lista_opcionais=r)
        self.assertIn("Lista de opcionais · 2",html)
        self.assertIn("2x · Ana",html)
        self.assertIn('aria-label="Conferir Pedestal para Ana"',html)
        self.assertIn("Entregar 11/12/2026",html)
        self.assertNotIn("99999",html.split('<details class="lista-opcionais-operacao">',1)[1].split("</details>",1)[0])
        empty=ctx.render("preparar",itens=[],itens_timeline=[],lista_opcionais=self.lista([]))
        self.assertIn("Nenhum opcional nos contratos deste filtro.",empty)

if __name__=="__main__":unittest.main()
