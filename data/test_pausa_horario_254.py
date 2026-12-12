"""Testes da edição de hora da pausa, sem servidor externo."""
import ast
import unittest
from datetime import date, time, datetime
from types import SimpleNamespace as NS
from urllib.parse import urlparse, urlencode
from test_recursos_parceria_249 import TREE
from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest

class Erro(Exception):
    def __init__(self,status,detail=""):
        self.status_code=status
        super().__init__(detail)

def rota(permitidas):
    no=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="editar_hora_pausa_operacao_loja")
    no.decorator_list=[]
    ns=dict(Request=object, Session=object, Empresa=object, Form=lambda *a:None,
            Depends=lambda *a:None,get_db=None,empresa_logada=None,PausaOperacional=object,
            HTTPException=Erro,RedirectResponse=lambda url,status_code:NS(url=url,status_code=status_code),
            equipes_visiveis_usuario=lambda *a:[NS(id=i) for i in permitidas],
            datetime=datetime,urlparse=urlparse,urlencode=urlencode)
    exec(compile(ast.Module(body=[no],type_ignores=[]),"app.py","exec"),ns)
    return ns[no.name]

class DB:
    def __init__(self,pausa):
        self.pausa=pausa;self.commits=0;self.lock=False
    def query(self,*a):return self
    def filter_by(self,**kw):
        self.kw=kw;return self
    def with_for_update(self):self.lock=True;return self
    def first(self):
        return self.pausa if self.pausa and all(getattr(self.pausa,k)==v for k,v in self.kw.items()) else None
    def commit(self):self.commits+=1

class TestPausaHorario(unittest.TestCase):
    def setUp(self):
        self.pausa=NS(id=7,empresa_id=1,equipe_id=2,data=date(2026,12,11),hora_inicio=time(12),status="pendente",criado_por="Teste")
        self.db=DB(self.pausa)
        self.req=NS(headers={"referer":"https://conect.humiat.com.br/painel/reservas?equipe_id=2&mostrar_entregas=1&mostrar_parcerias=1"})
        self.emp=NS(id=1)
    def test_edita_so_hora_e_preserva_filtro(self):
        antes=vars(self.pausa).copy()
        r=rota([2])(7,self.req,"13:35",self.db,self.emp)
        self.assertEqual(vars(self.pausa),antes|{"hora_inicio":time(13,35)})
        self.assertEqual(self.db.commits,1)
        self.assertTrue(self.db.lock)
        self.assertEqual(r.status_code,303)
        self.assertEqual(r.url,"/painel/reservas?equipe_id=2&mostrar_entregas=1&mostrar_parcerias=1")
    def test_empresa_e_equipe(self):
        for e,eq,status in [(NS(id=3),[2],404),(self.emp,[1],403)]:
            with self.assertRaises(Erro) as cm:
                rota(eq)(7,self.req,"13:35",self.db,e)
            self.assertEqual(cm.exception.status_code,status)
        self.assertEqual(self.db.commits,0)
    def test_hora_invalida_e_encerrada(self):
        with self.assertRaises(Erro) as cm:
            rota([2])(7,self.req,"25:00",self.db,self.emp)
        self.assertEqual(cm.exception.status_code,400)
        self.pausa.status="concluido"
        with self.assertRaises(Erro) as cm:
            rota([2])(7,self.req,"13:00",self.db,self.emp)
        self.assertEqual(cm.exception.status_code,409)
        self.assertEqual(self.db.commits,0)
        self.assertEqual(self.pausa.hora_inicio,time(12))
    def test_sem_referer(self):
        r=rota([2])(7,NS(headers={}),"11:15",self.db,self.emp)
        self.assertIn("data_inicial=2026-12-11",r.url)
        self.assertIn("equipe_id=2",r.url)
    def test_renderiza_form_apenas_pendente(self):
        ctx=AgendaOperacaoVisualTest();ctx.setUp()
        for status in ("pendente","concluido"):
            ctx.pausa.status=status
            html=ctx.render("preparar",itens=[],total_contratos=0,total_equipamentos=0,
                            itens_timeline=[{"tipo_linha":"pausa","pausa":ctx.pausa}])
            self.assertEqual("/painel/reservas/pausa-loja/7/editar-hora" in html,status=="pendente")
            if status=="pendente":
                self.assertIn('name="hora_pausa" value="12:00"',html)
                self.assertIn("Salvar horário",html)

if __name__=="__main__":unittest.main()
