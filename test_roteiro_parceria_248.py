"""Restrições de horário, autorização, roteirização isolada e card recebido."""
import ast
import unittest
from datetime import date, datetime, time, timedelta
from pathlib import Path
from types import SimpleNamespace as NS

TREE=ast.parse(Path(__file__).with_name("app.py").read_text())

class HTTPException(Exception):
    def __init__(self,status_code,detail=None):
        self.status_code=status_code
        self.detail=detail

def extrair(nome, **kw):
    n=next(x for x in TREE.body if isinstance(x,ast.FunctionDef) and x.name==nome)
    n=ast.parse(ast.unparse(n)).body[0]
    n.decorator_list=[]
    ns=dict(globals(),Agenda=object,Empresa=object,Session=object,Request=object,
            get_db=lambda:None,empresa_logada=lambda:None,Depends=lambda f:None,Form=lambda v:v,
            retirada_obrigatoria_ativa=lambda s:s.retirada_obrigatoria,**kw)
    auxiliares = [x for x in TREE.body if isinstance(x,ast.FunctionDef) and x.name in
                  {"_base_retirada_obrigatoria", "_hora_retirada_operacional", "_validar_ajuste_retirada_obrigatoria"}]
    exec(compile(ast.Module(body=auxiliares+[n],type_ignores=[]),"app.py","exec"),ns)
    return ns[nome]

class RoteiroParceriaTest(unittest.TestCase):
    def setUp(self):
        self.sol=NS(id=101,empresa_id=1,data_evento=date(2026,12,11),hora_inicio=time(17),
                    hora_fim=time(22),retirada_obrigatoria=False,retirada_data=None,retirada_hora=None,
                    valor=600,valor_pago=200)
        self.ag=NS(id=123,empresa_id=1,empresa_parceira_id=2,equipe_id=None,
                   equipe_parceira_id=None,roteiro_parceira_salvo=False,roteirizado=True,
                   status_operacional="pendente",tipo_evento="entrega",solicitacao=self.sol,
                   data=date(2026,12,11),hora_inicio=time(13),observacoes_operacionais="")
        self.val=extrair("_validar_horario_roteiro_parceira")
    def test_limite_entrega_mesmo_dia(self):
        for hora in ("08:00","16:59","17:00"):
            self.assertEqual(self.val(self.ag,"2026-12-11",hora)[0],self.sol.data_evento)
        for data,hora in (("2026-12-11","17:01"),("2026-12-12","08:00"),("invalida","08:00"),("2026-12-11","25:00")):
            with self.assertRaises(ValueError): self.val(self.ag,data,hora)
        self.assertEqual(self.val(self.ag,"2026-12-10","18:00")[0],date(2026,12,10))
    def test_retirada_obrigatoria_e_comum(self):
        self.ag.tipo_evento="retirada"
        with self.assertRaises(ValueError): self.val(self.ag,"2026-12-11","21:59")
        self.assertEqual(self.val(self.ag,"2026-12-11","22:00")[1],time(22))
        self.sol.retirada_obrigatoria=True
        self.sol.retirada_data=date(2026,12,12)
        self.sol.retirada_hora=time(8)
        with self.assertRaises(ValueError): self.val(self.ag,"2026-12-12","09:00")
        self.assertEqual(self.val(self.ag,"2026-12-12","08:00"),(date(2026,12,12),time(8)))
    def test_salvar_altera_so_agenda_e_equipe_local(self):
        equipe=NS(id=7,nome="Equipe Vivi")
        emp=NS(id=2,nome="Viviokê")
        antes=vars(self.sol).copy()
        commits=[]
        db=NS(commit=lambda:commits.append(True))
        f=extrair("roteirizar_operacao_parceira",
            _agenda_parceira_autorizada=lambda db,req,emp,id,lock:(self.ag,NS(id=1)),
            equipes_visiveis_usuario=lambda dbreq,db,id:[equipe],
            _empresa_modulo_ativo=lambda emp,m:True,
            _validar_horario_roteiro_parceira=self.val,
            _retorno_operacao_parceria=lambda item,erro="",equipe_id=None,foco="":(erro,equipe_id),
            agora_utc=lambda:datetime(2026,12,10,12))
        req=NS(session={"usuario_nome":"Vivi"})
        with self.assertRaises(HTTPException): f(123,req,"2026-12-11","11:00",99,db,emp)
        self.assertFalse(commits)
        erro,_=f(123,req,"2026-12-11","17:01",7,db,emp)
        self.assertIn("posterior",erro)
        self.assertFalse(commits)
        self.assertEqual(f(123,req,"2026-12-11","11:00",7,db,emp),("",7))
        self.assertEqual(self.ag.hora_inicio,time(11))
        self.assertEqual(self.ag.equipe_parceira_id,7)
        self.assertTrue(self.ag.roteiro_parceira_salvo)
        self.assertIsNone(self.ag.equipe_id)
        self.assertEqual(self.ag.empresa_id,1)
        self.assertEqual(vars(self.sol),antes)
        self.assertEqual(len(commits),1)
        self.ag.status_operacional="concluido"
        erro,_=f(123,req,"2026-12-11","10:00",7,db,emp)
        self.assertIn("pendentes",erro)
        self.assertEqual(self.ag.hora_inicio,time(11))
    def test_calculo_participa_so_na_empresa_executora(self):
        n=next(x for x in TREE.body if isinstance(x,ast.FunctionDef) and x.name=="calcular_tempos_operacao_manual")
        code=ast.unparse(n)
        for fragment in ("Agenda.empresa_parceira_id.is_(None)", "Agenda.empresa_parceira_id == empresa.id",
                         "Agenda.equipe_parceira_id == equipe_id","Agenda.roteiro_parceira_salvo == True",
                         "Agenda.empresa_id.in_(ids_ativas)", "if agenda_item.empresa_id != empresa.id"):
            self.assertIn(fragment,code)

class RoteiroParceriaVisualTest(unittest.TestCase):
    def test_card_tem_campos_so_para_parceira(self):
        from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest
        from test_parceria_operacional_visual_245 import dados_teste
        base=AgendaOperacaoVisualTest();base.setUp()
        d=dados_teste()
        d["roteiro_parceira_salvo"]=True
        d["equipe_parceira_id"]=base.equipe.id
        d["equipe_parceira_nome"]=base.equipe.nome
        recebido=base.render("preparar",itens=[],itens_timeline=[{"tipo_linha":"parceria","dados":d,"enviado":False}])
        for fragment in ('/parceria/123/roteiro','Salvar roteiro','data-operacao-chave="agenda-123"','max="18:00"','15:00 / 18:00',"Equipe teste"):
            self.assertIn(fragment,recebido)
        enviado=base.render("preparar",itens=[],itens_timeline=[{"tipo_linha":"parceria","dados":d,"enviado":True}])
        self.assertNotIn("/parceria/123/roteiro",enviado)
        self.assertIn("15:00 / 18:00",enviado)
        self.assertNotIn("data-operacao-chave=\"agenda-123\"",enviado)
        d["status"]="concluido"
        encerrado=base.render("preparar",itens=[],itens_timeline=[{"tipo_linha":"parceria","dados":d,"enviado":False}])
        self.assertNotIn("/parceria/123/roteiro",encerrado)
if __name__=="__main__":
    unittest.main()
