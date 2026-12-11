"""Criação antecipada, preservação e recuperação de buscas."""
import ast
import unittest
from datetime import date, time, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace as NS

TREE=ast.parse(Path(__file__).with_name("app.py").read_text())
NOMES={"criar_eventos_operacionais","criar_ou_atualizar_retirada_obrigatoria",
       "_base_retirada_obrigatoria","_hora_retirada_operacional","_previsao_retirada_operacional",
       "_criar_ou_obter_retirada_prevista","criar_retirada_apos_entrega","_recuperar_buscas_ausentes"}
# Lightweight ORM double: exercises actual production functions without network/database.
class Expr:
    def __eq__(self,other):return self
    def __gt__(self,other):return self
    def __invert__(self):return self
    def in_(self,other):return self
    def where(self,*args):return self
    def correlate(self,*args):return self
    def exists(self):return self
class Solicitacao(NS):
    id=empresa_id=status=itens=produto=cliente=Expr()
class Agenda(NS):
    id=empresa_id=solicitacao_id=tipo_evento=Expr()
    def __init__(self,**kw):
        super().__init__(previsao_entrega=None,observacoes_operacionais=None,roteirizado=False,**kw)

class DB:
    def __init__(self,sols=()):
        self.rows=[];self.sols=list(sols);self.commits=0
    def query(self,model):
        db=self
        class Query:
            filtros={}
            def filter_by(self,**kw):self.filtros=kw;return self
            def with_for_update(self,**kw):return self
            def filter(self,*args):return self
            def options(self,*args):return self
            def order_by(self,*args):return self
            def limit(self,*args):return self
            def all(self):
                if model is Solicitacao:
                    return [s for s in db.sols if s.status=="reserva_confirmada" and
                            any(a.solicitacao_id==s.id and a.tipo_evento=="entrega" for a in db.rows) and
                            not any(a.solicitacao_id==s.id and a.tipo_evento=="retirada" for a in db.rows)]
                return [a for a in db.rows if all(getattr(a,k)==v for k,v in self.filtros.items())]
            def first(self):
                if model is Solicitacao.id:return True
                rows=self.all();return rows[0] if rows else None
        return Query()
    def add(self,a):self.rows.append(a)
    def flush(self):pass
    def commit(self):self.commits+=1

def carregar():
    ns=dict(globals(),Session=object,nome_item_reserva=lambda s:"Jukebox",
            contrato_aprovado_para_operacao=lambda s:s.status=="reserva_confirmada" and bool(s.itens),
            retirada_obrigatoria_ativa=lambda s:s.retirada_obrigatoria,
            select=lambda *a:Expr(), selectinload=lambda *a:None, joinedload=lambda *a:None,
            _filtro_agenda_empresa_executora=lambda:Expr(),STATUS_CONTRATO_APROVADO={"reserva_confirmada"})
    exec(compile(ast.Module(body=[n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name in NOMES],type_ignores=[]),"app.py","exec"),ns)
    return ns

class BuscasTest(unittest.TestCase):
    def setUp(self):
        self.f=carregar()
        self.dia=date(2026,12,11)
    def sol(self,id=1,**kw):
        dados=dict(id=id,empresa_id=1,status="reserva_confirmada",itens=[1],produto=NS(prazo_retirada_dias=1),
                    cliente=NS(nome="Cliente"),bairro="Centro",data_evento=self.dia,hora_inicio=time(18),hora_fim=time(22),
                    retirada_obrigatoria=False,cortesia_retirada=True,retirada_data=None,retirada_hora=None)
        return Solicitacao(**(dados|kw))
    def test_confirmacao_normal_ou_obrigatoria(self):
        for sol,dia,hora in [(self.sol(),date(2026,12,12),time(8)),
            (self.sol(retirada_obrigatoria=True,retirada_data=date(2026,12,13),retirada_hora=time(10)),date(2026,12,13),time(10)),
            (self.sol(cortesia_retirada=False,produto=NS(prazo_retirada_dias=2)),date(2026,12,13),time(8))]:
            db=DB()
            self.f["criar_eventos_operacionais"](db,sol)
            self.assertEqual([a.tipo_evento for a in db.rows],["entrega","retirada"])
            self.assertEqual((db.rows[1].data,db.rows[1].hora_inicio),(dia,hora))
    def test_editar_ou_concluir_preserva_busca(self):
        db=DB();sol=self.sol()
        self.f["criar_eventos_operacionais"](db,sol)
        entrega,busca=db.rows
        busca.roteirizado=True;busca.hora_inicio=time(13);busca.previsao_entrega="13:00";busca.empresa_parceira_id=2
        antes=vars(busca).copy()
        self.f["criar_eventos_operacionais"](db,sol)
        entrega.solicitacao=sol;entrega.status_operacional="concluido"
        self.f["criar_retirada_apos_entrega"](db,entrega)
        self.assertEqual(len(db.rows),2);self.assertEqual(vars(busca),antes)
        busca.status_operacional="concluido"
        antes=vars(busca).copy()
        self.f["criar_eventos_operacionais"](db,sol)
        self.assertEqual(vars(busca),antes)
    def test_nao_cria_para_rascunho(self):
        db=DB()
        self.f["criar_eventos_operacionais"](db,self.sol(status="aguardando_aceite"))
        self.assertEqual(db.rows,[])
    def test_recuperacao_repetivel(self):
        sols=[self.sol(id=1),self.sol(id=2),self.sol(id=3,status="cancelada")]
        db=DB(sols)
        for sol in sols:
            db.add(Agenda(empresa_id=1,solicitacao_id=sol.id,tipo_evento="entrega",data=self.dia,
                          hora_inicio=sol.hora_inicio,titulo="Jukebox",bairro="Centro",status_operacional="pendente"))
        db.add(Agenda(empresa_id=1,solicitacao_id=2,tipo_evento="retirada",data=self.dia,
                      hora_inicio=time(20),titulo="Busca histórica",status_operacional="concluido"))
        self.assertEqual(self.f["_recuperar_buscas_ausentes"](db),1)
        self.assertEqual(self.f["_recuperar_buscas_ausentes"](db),0)
        self.assertEqual(len(db.rows),5)
    def test_prazo_zero_respeita_fim(self):
        sol=self.sol(cortesia_retirada=False,produto=NS(prazo_retirada_dias=0))
        self.assertEqual(self.f["_previsao_retirada_operacional"](sol),(self.dia,time(22)))
    def test_entrega_antecipada_nao_antecipa_busca(self):
        self.assertEqual(self.f["_previsao_retirada_operacional"](self.sol(),NS(data=date(2026,12,10))), (date(2026,12,12),time(8)))

if __name__=="__main__":unittest.main()
