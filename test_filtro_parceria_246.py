"""Filtro por responsabilidade e independência das etapas: teste sem banco real."""
import ast
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from datetime import date, time
from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest


def extrair(nome, **globais):
    source=ast.parse(Path(__file__).with_name("app.py").read_text())
    node=next(x for x in source.body if isinstance(x,ast.FunctionDef) and x.name==nome)
    ns=dict(globals(),**globais)
    exec(compile(ast.Module(body=[node],type_ignores=[]),"app.py","exec"),ns)
    return ns[nome]


class Agenda:
    def __init__(self,**kw):
        self.__dict__.update(kw)


class DB:
    def __init__(self,retirada=None):
        self.retirada=retirada
        self.adds=[]
    def query(self,*args):
        return self
    def filter_by(self,**kwargs):
        if "tipo_evento" in kwargs:
            assert kwargs["tipo_evento"]=="retirada"
        assert kwargs["empresa_id"]==1
        return self
    def with_for_update(self):
        return self
    def first(self):
        return self.retirada
    def add(self,obj):
        self.adds.append(obj)
    def flush(self):
        pass


class FiltroParceriaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modo=staticmethod(extrair("_mostrar_parcerias_operacao"))
        cls.criar=staticmethod(extrair("_criar_ou_obter_retirada_prevista",
            Session=DB,Solicitacao=NS(id=object()),_previsao_retirada_operacional=lambda s,a:(date(2026,12,12),time(8)),
            nome_item_reserva=lambda sol:"Portátil"))

    def test_filtro_marcado_por_padrao_sem_alterar_permissoes(self):
        self.assertTrue(self.modo({},True))
        self.assertTrue(self.modo({"data_inicial":"2026-12-11"},True))
        self.assertTrue(self.modo({"filtro_parcerias_aplicado":"1","mostrar_parcerias":"1"},True))
        self.assertFalse(self.modo({"filtro_parcerias_aplicado":"1"},True))
        self.assertFalse(self.modo({"mostrar_parcerias":"0"},True))
        self.assertFalse(self.modo({"mostrar_parcerias":"1"},False))

    def test_retirada_nao_herda_parceira(self):
        db=DB();sol=NS(id=5,empresa_id=1,bairro="Centro")
        entrega=Agenda(empresa_parceira_id=2,titulo="Portátil",bairro="Centro")
        retirada=self.criar(db,sol,entrega)
        self.assertIsNone(retirada.empresa_parceira_id)
        self.assertEqual(retirada.empresa_id,1)
        self.assertEqual(retirada.tipo_evento,"retirada")
        self.assertEqual(entrega.empresa_parceira_id,2)
        self.assertEqual(len(db.adds),1)

    def test_retirada_ja_encaminhada_explicitamente_preservada(self):
        retirada=Agenda(empresa_parceira_id=3,empresa_id=1,tipo_evento="retirada")
        db=DB(retirada)
        obtida=self.criar(db,NS(id=5,empresa_id=1),Agenda(empresa_parceira_id=2))
        self.assertIs(obtida,retirada)
        self.assertEqual(obtida.empresa_parceira_id,3)
        self.assertFalse(db.adds)

    def test_checkbox_ao_lado_dos_filtros_existentes(self):
        base=AgendaOperacaoVisualTest();base.setUp()
        html=base.render("preparar",itens=[],itens_timeline=[],pode_ver_parcerias=True,mostrar_parcerias=True)
        for label in ("Entregar","Retirar","Encerrado","Parcerias"):
            self.assertIn(label,html)
        self.assertIn('name="mostrar_parcerias" value="1" checked',html)
        self.assertIn('name="filtro_parcerias_aplicado"',html)
        html=base.render("preparar",itens=[],itens_timeline=[],pode_ver_parcerias=True,mostrar_parcerias=False)
        self.assertNotIn('name="mostrar_parcerias" value="1" checked',html)
        html=base.render("preparar",itens=[],itens_timeline=[],pode_ver_parcerias=False)
        self.assertNotIn('name="mostrar_parcerias"',html)

    def test_cor_parceria_independente_do_status(self):
        from test_parceria_operacional_visual_245 import dados_teste
        base=AgendaOperacaoVisualTest();base.setUp()
        for status in ("pendente","a_caminho","concluido"):
            dados=dados_teste();dados["status"]=status
            for enviado in (True,False):
                html=base.render("preparar",itens=[],itens_timeline=[{"tipo_linha":"parceria","dados":dados,"enviado":enviado}])
                self.assertIn('linha-preparo linha-operacao operacao-parceria',html)
                self.assertIn('border-left:6px solid #0891b2!important',html)


if __name__ == "__main__":
    unittest.main()
