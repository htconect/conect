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
        cls.modo=staticmethod(extrair("_filtros_parcerias_operacao"))
        cls.criar=staticmethod(extrair("_criar_ou_obter_retirada_prevista",
            Session=DB,Solicitacao=NS(id=object()),_previsao_retirada_operacional=lambda s,a:(date(2026,12,12),time(8)),
            nome_item_reserva=lambda sol:"Portátil"))

    def test_filtro_marcado_por_padrao_sem_alterar_permissoes(self):
        sessao={}
        self.assertEqual(self.modo({},True,True,sessao,1),(True,False))
        self.assertEqual(self.modo({"data_inicial":"2026-12-11"},True,True,sessao,1),(True,False))
        self.assertEqual(self.modo({"filtro_parcerias_aplicado":"1","mostrar_parcerias":"1"},True,True,sessao,1),(True,False))
        self.assertEqual(self.modo({"filtro_parcerias_aplicado":"1"},True,True,sessao,1),(False,False))
        self.assertEqual(self.modo({"mostrar_parcerias":"0"},True,True,sessao,1),(False,False))
        self.assertEqual(self.modo({"mostrar_parcerias":"1"},False,True,sessao,1),(False,False))

    def test_escolhas_independentes_e_sessao_por_empresa(self):
        sessao={}
        marker={"filtro_parcerias_direcao":"1"}
        self.assertEqual(self.modo(marker|{"mostrar_parcerias_enviadas":"1"},True,True,sessao,1),(False,True))
        self.assertEqual(self.modo({},True,True,sessao,1),(False,True))
        self.assertEqual(self.modo({},True,True,sessao,2),(True,False))
        self.assertEqual(self.modo(marker|{"mostrar_parcerias_recebidas":"1"},True,True,sessao,1),(True,False))
        self.assertEqual(self.modo({"parceria_foco":"enviada"},True,True,sessao,1),(True,True))
        self.assertEqual(self.modo({},True,True,sessao,1),(True,False))
        self.assertEqual(self.modo(marker|{"mostrar_parcerias_recebidas":"1","mostrar_parcerias_enviadas":"1"},True,True,sessao,1),(True,True))
        self.assertEqual(self.modo(marker,True,True,sessao,1),(False,False))
        self.assertEqual(self.modo({"parceria_foco":"recebida"},True,True,sessao,1),(True,False))
        self.assertEqual(self.modo({},True,True,sessao,1),(False,False))
        self.assertEqual(self.modo(marker|{"mostrar_parcerias_enviadas":"1"},True,False,sessao,1),(False,False))
        self.assertEqual(self.modo({"parceria_foco":"enviada"},True,False,sessao,1),(False,False))

    def test_filtro_aplicado_antes_de_consultar_cards(self):
        source=Path(__file__).with_name("app.py").read_text()
        node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=="preparar_reservas")
        fonte=ast.unparse(node)
        self.assertIn("if mostrar_parcerias_enviadas and pode_gerir_parcerias:",fonte)
        self.assertIn("if mostrar_parcerias_recebidas and ids_ativas:",fonte)
        self.assertIn("or_(*escopos)",fonte)
        self.assertIn("_lista_opcionais_operacao(itens_timeline)",fonte)
        roteiro=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=="atualizar_roteiro")
        self.assertNotIn("qs['mostrar_parcerias'] = '1'",ast.unparse(roteiro))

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
        html=base.render("preparar",itens=[],itens_timeline=[],pode_ver_parcerias=True,pode_gerir_parcerias=True,
                         mostrar_parcerias_recebidas=True,mostrar_parcerias_enviadas=False)
        for label in ("Entregar","Retirar","Encerrado","Parcerias recebidas","Parcerias enviadas"):
            self.assertIn(label,html)
        self.assertIn('name="mostrar_parcerias_recebidas" value="1" checked',html)
        self.assertNotIn('name="mostrar_parcerias_enviadas" value="1" checked',html)
        self.assertIn('name="filtro_parcerias_direcao"',html)
        html=base.render("preparar",itens=[],itens_timeline=[],pode_ver_parcerias=True,pode_gerir_parcerias=True,
                         mostrar_parcerias_recebidas=False,mostrar_parcerias_enviadas=True)
        self.assertNotIn('name="mostrar_parcerias_recebidas" value="1" checked',html)
        self.assertIn('name="mostrar_parcerias_enviadas" value="1" checked',html)
        html=base.render("preparar",itens=[],itens_timeline=[],pode_ver_parcerias=True,pode_gerir_parcerias=False,
                         mostrar_parcerias_recebidas=True,mostrar_parcerias_enviadas=False)
        self.assertNotIn('name="mostrar_parcerias_enviadas"',html)
        self.assertIn('name="mostrar_parcerias_recebidas"',html)
        html=base.render("preparar",itens=[],itens_timeline=[],pode_ver_parcerias=False)
        self.assertNotIn('name="mostrar_parcerias_recebidas"',html)
        self.assertNotIn('name="mostrar_parcerias_enviadas"',html)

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
