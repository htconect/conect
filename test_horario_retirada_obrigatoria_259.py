"""Ajuste explícito do horário operacional da retirada obrigatória."""
import unittest
import re
from datetime import date, time
from types import SimpleNamespace as NS
from unittest.mock import MagicMock
from test_roteiro_parceria_248 import extrair, HTTPException
from test_agenda_operacao_visual_243 import AgendaOperacaoVisualTest
from test_parceria_operacional_visual_245 import dados_teste

class TestRetiradaObrigatoria(unittest.TestCase):
    def setUp(self):
        self.dia = date(2026, 12, 11)
        self.sol = NS(id=1, empresa_id=1, data_evento=self.dia, retirada_data=self.dia,
                      retirada_hora=time(20), hora_inicio=time(15), hora_fim=time(20),
                      retirada_obrigatoria=True, cliente=NS(nome="Cliente"), bairro="Centro")
        self.ag = NS(data=self.dia, hora_inicio=time(20), retirada_hora_base=None,
                     status_operacional="pendente", tipo_evento="retirada", solicitacao=self.sol)
        self.val = extrair("_validar_ajuste_retirada_obrigatoria")
        self.hora = extrair("_hora_retirada_operacional")
    def test_confirmacao_e_data_fixa(self):
        with self.assertRaisesRegex(ValueError,"Confirme"):
            self.val(self.ag,self.sol,self.dia,time(21))
        with self.assertRaisesRegex(ValueError,"data"):
            self.val(self.ag,self.sol,date(2026,12,12),time(21),True)
        self.ag.retirada_hora_base=self.val(self.ag,self.sol,self.dia,time(21),True)
        self.ag.hora_inicio=time(21)
        self.assertEqual(self.hora(self.ag,self.sol),time(21))
        self.assertEqual(self.val(self.ag,self.sol,self.dia,time(21)),self.ag.retirada_hora_base)
        with self.assertRaisesRegex(ValueError,"Confirme"):
            self.val(self.ag,self.sol,self.dia,time(20))
        self.assertIsNone(self.val(self.ag,self.sol,self.dia,time(20),True))
        self.assertEqual(self.sol.retirada_hora,time(20))
        self.ag.status_operacional="concluido"
        with self.assertRaisesRegex(ValueError,"concluída"):
            self.val(self.ag,self.sol,self.dia,time(22),True)
    def test_sincronizacao_preserva_e_reinicia_se_contrato_mudar(self):
        self.ag.retirada_hora_base=self.val(self.ag,self.sol,self.dia,time(21),True)
        self.ag.hora_inicio=time(21)
        class DB:
            def __init__(self,a):self.a=a
            def query(self,*a):return self
            def filter_by(self,**kw):return self
            def first(self):return self.a
        f=extrair("criar_ou_atualizar_retirada_obrigatoria",nome_item_reserva=lambda s:"Karaokê",Solicitacao=object)
        f(DB(self.ag),self.sol)
        self.assertEqual(self.ag.hora_inicio,time(21))
        self.assertEqual(self.ag.previsao_entrega,"21:00")
        self.sol.retirada_hora=time(19)
        f(DB(self.ag),self.sol)
        self.assertEqual(self.ag.hora_inicio,time(19))
        self.assertIsNone(self.ag.retirada_hora_base)
    def test_validador_parceria(self):
        f=extrair("_validar_horario_roteiro_parceira")
        with self.assertRaises(ValueError): f(self.ag,self.dia.isoformat(),"21:00")
        self.assertEqual(f(self.ag,self.dia.isoformat(),"21:00",True),(self.dia,time(21)))
    def test_salvar_equipe_propria(self):
        self.sol.valor=self.sol.valor_pago=100
        self.ag.observacoes_operacionais=""
        equipe=NS(id=7)
        # A reserva agora é travada antes do card para evitar concorrência com repasses.
        Agenda=object
        Solicitacao=NS(id=MagicMock(),empresa_id=MagicMock())
        Equipe=dict
        ag=self.ag
        commits=[]
        class DB:
            def query(self,m):self.m=m;return self
            def filter_by(self,**kw):return self
            def filter(self,*a):return self
            def with_for_update(self):return self
            def first(self):
                if self.m is Agenda: return ag
                if self.m is Agenda.solicitacao_id: return (ag.solicitacao.id,)
                if self.m is Solicitacao.id: return (ag.solicitacao.id,)
                return equipe
            def commit(self):commits.append(True)
        self.ag.empresa_parceira_id=None
        f=extrair("atualizar_roteiro",Equipe=Equipe,
                  equipes_visiveis_usuario=lambda req,db,eid:[equipe],
                  RedirectResponse=lambda destino,status_code:status_code)
        Agenda=NS(solicitacao_id=object())
        f.__globals__["Agenda"]=Agenda
        f.__globals__["Solicitacao"]=Solicitacao
        req=NS(headers={},session={"usuario_nome":"Junior"})
        db=DB();emp=NS(id=1)
        args=(req,1,"","21:00","",self.dia.isoformat(),"pendente","7","","",db,emp)
        anterior=vars(self.ag).copy()
        with self.assertRaises(HTTPException):f(*args)
        self.assertEqual(vars(self.ag),anterior)
        self.assertEqual(commits,[])
        self.assertEqual(f(*args,True),303)
        self.assertEqual(self.ag.hora_inicio,time(21))
        self.assertEqual(self.sol.retirada_hora,time(20))
        self.assertIn("Alteração confirmada",self.ag.observacoes_operacionais)
        self.assertEqual(f(*args),303)
        self.assertEqual(len(commits),2)

    def test_formularios(self):
        base=AgendaOperacaoVisualTest();base.setUp()
        base.sol.retirada_obrigatoria=True
        base.sol.retirada_data=base.dia
        base.sol.retirada_hora=time(15)
        base.agenda.tipo_evento="retirada"
        base.agenda.hora_inicio=time(16);base.agenda.previsao_entrega="16:00"
        html=base.render("preparar",itens=[base.agenda],itens_timeline=[{"tipo_linha":"agenda","agenda":base.agenda}])
        d=dados_teste();d.update(tipo="retirada",hora=time(22))
        parceiro=base.render("preparar",itens=[],itens_timeline=[{"tipo_linha":"parceria","dados":d,"enviado":False}])
        for pagina,hora,recebida in [(html,"16:00",False),(parceiro,"22:00",True)]:
            self.assertIn('data-hora-retirada-original="'+hora+'"',pagina)
            self.assertIn('name="confirmar_retirada_obrigatoria" value="0"',pagina)
            self.assertIn("Certeza que deseja alterar o horário da retirada?",pagina)
            campo=re.search(r'<input type="time" name="previsao_entrega"[^>]*>',pagina).group()
            self.assertNotIn("readonly",campo)
            self.assertIn('value="'+hora+'"',campo)
            campo_data=re.search(r'<input type="date" name="data_operacao"[^>]*>',pagina).group()
            self.assertEqual("readonly" in campo_data, recebida)

if __name__=="__main__":unittest.main()
