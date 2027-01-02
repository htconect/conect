"""Remarcação da retirada pela titular: estoque, contrato e operação."""
import ast
import unittest
from datetime import date, time, timedelta, datetime
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock, MagicMock
from urllib.parse import urlparse, urlunparse, urlencode, parse_qsl, quote

TREE=ast.parse(Path(__file__).with_name("app.py").read_text())
FUNCS={n.name:n for n in TREE.body if isinstance(n,ast.FunctionDef)}

class HTTPError(Exception):
    def __init__(self,status_code,detail=None):
        self.status_code=status_code
        self.detail=detail
        super().__init__(detail)

def load(names,ns):
    for name in names:
        f=ast.parse(ast.unparse(FUNCS[name])).body[0]
        f.decorator_list=[]
        exec(compile(ast.Module(body=[f],type_ignores=[]),"app.py","exec"),ns)
    return ns

class TestRemarcacao(unittest.TestCase):
    def setUp(self):
        self.dia=date(2026,12,31)
        self.retirada=date(2027,1,2)
        self.sol=NS(id=4,empresa_id=1,data_evento=self.dia,retirada_data=self.retirada,
                    hora_inicio=time(13),hora_fim=time(18),retirada_hora=time(9),
                    retirada_obrigatoria=True,status="reserva_confirmada",cancelado_em=None,
                    valor=850,valor_pago=200,sinal=200,valor_frete=30,horas_adicionais=0,
                    cliente=NS(nome="Cliente"),bairro="Centro")
        self.ag=NS(data=self.retirada,hora_inicio=time(9),retirada_hora_base=None,
                   status_operacional="pendente",tipo_evento="retirada",solicitacao=self.sol,
                   empresa_parceira_id=None,observacoes_operacionais="")
        self.emp=NS(id=1)
        self.db=MagicMock()
        self.ns=load(["_base_retirada_obrigatoria","_hora_retirada_operacional",
                      "_validar_ajuste_retirada_obrigatoria","_remarcar_data_retirada_obrigatoria",
                      "texto_retirada_contrato"],
                     dict(globals(), Solicitacao=NS, retirada_obrigatoria_ativa=lambda s:s.retirada_obrigatoria,
                          HTTPException=HTTPError, _proteger_edicao_repasse=Mock(),
                          STATUS_ESTOQUE_RESERVANTES={"reserva_confirmada"},
                          HistoricoOpcionalContrato=NS, _validar_estoque_antes_de_confirmar=Mock(),
                          _marcar_reenvio_contrato=Mock()))
    def remarcar(self,dia,hora=time(8)):
        self.ns["_remarcar_data_retirada_obrigatoria"](self.db,self.emp,self.sol,dia,hora,"Junior")
    def test_prorroga_apenas_os_dias_novos_sem_mudar_valores(self):
        novo=self.retirada+timedelta(days=2)
        self.remarcar(novo)
        self.assertEqual((self.sol.retirada_data,self.sol.retirada_hora),(novo,time(8)))
        self.assertEqual((self.sol.valor,self.sol.valor_pago,self.sol.sinal,self.sol.valor_frete,self.sol.hora_fim,self.sol.status),
                         (850,200,200,30,time(18),"reserva_confirmada"))
        self.ns["_validar_estoque_antes_de_confirmar"].assert_called_once_with(
            self.db,self.emp,self.sol,validar_desde=self.retirada)
        self.ns["_marcar_reenvio_contrato"].assert_called_once_with(self.sol)
        self.assertIn("02/01/2027",self.db.add.call_args.args[0].descricao)
        self.assertIn("04/01/2027",self.db.add.call_args.args[0].descricao)
        self.assertEqual(self.ns["texto_retirada_contrato"](self.sol),"Retirada obrigatória em 04/01/2027 às 08:00.")
    def test_antecipa_retirada_sem_revalidar_bloqueios_antigos(self):
        self.remarcar(date(2027,1,1))
        self.ns["_validar_estoque_antes_de_confirmar"].assert_not_called()
        self.assertEqual(self.sol.retirada_data,date(2027,1,1))
    def test_retirada_anterior_ao_evento_invalida(self):
        for dia,hora in ((self.dia-timedelta(days=1),time(20)),(self.dia,time(12))):
            with self.assertRaises(HTTPError):self.remarcar(dia,hora)
        self.assertEqual(self.sol.retirada_data,self.retirada)
        self.db.add.assert_not_called()
    def test_cancelado_ou_empresa_diferente(self):
        self.sol.status="cancelada"
        with self.assertRaises(HTTPError):self.remarcar(self.retirada+timedelta(days=1))
        self.sol.status="reserva_confirmada";self.emp.id=2
        with self.assertRaises(HTTPError):self.remarcar(self.retirada+timedelta(days=1))
        self.db.add.assert_not_called()
    def test_parceira_recebida_nao_altera_data_do_contrato(self):
        with self.assertRaisesRegex(ValueError,"empresa dona"):
            self.ns["_validar_ajuste_retirada_obrigatoria"](self.ag,self.sol,self.retirada+timedelta(days=1),time(8),True)
    def _rota(self,confirmado=True,concluido=False,falha_estoque=False):
        self.ag.status_operacional="concluido" if concluido else "pendente"
        Agenda=NS(solicitacao_id=object()); Solicitacao=NS(id=MagicMock(),empresa_id=MagicMock())
        Equipe=object()
        equipe=NS(id=7)
        def query(model):
            q=MagicMock()
            q.filter_by.return_value=q
            q.filter.return_value=q
            q.with_for_update.return_value=q
            q.first.return_value= (self.sol.id,) if model is Agenda.solicitacao_id or model is Solicitacao.id else self.ag if model is Agenda else equipe
            return q
        self.db.query.side_effect=query
        if falha_estoque:
            self.ns["_validar_estoque_antes_de_confirmar"].side_effect=HTTPError(409,"Estoque insuficiente")
        ns=self.ns
        ns.update(Agenda=Agenda,Solicitacao=Solicitacao,Equipe=Equipe,Empresa=NS,Session=object,Request=object,
                  Form=lambda x:x,Depends=lambda x:None,get_db=None,empresa_logada=None,
                  equipes_visiveis_usuario=lambda *a:[equipe],RedirectResponse=lambda url,status_code: url)
        f=load(["atualizar_roteiro"],ns)["atualizar_roteiro"]
        req=NS(session={"usuario_nome":"Junior"},headers={"referer":"/painel/reservas?data_inicial=2027-01-02&data_final=2027-01-02&mostrar_retiradas=1&equipe_id=7"})
        return f(req,21,"","10:00","","2027-01-04","pendente","7","","",self.db,self.emp,confirmado)
    def test_rota_move_card_e_filtro_preserva_equipe(self):
        url=self._rota()
        self.assertIn("data_inicial=2027-01-04",url)
        self.assertIn("equipe_id=7",url)
        self.assertEqual((self.ag.data,self.sol.retirada_data,self.ag.hora_inicio,self.ag.equipe_id,self.ag.retirada_hora_base),
                         (date(2027,1,4),date(2027,1,4),time(10),7,None))
        self.db.commit.assert_called_once()
    def test_rota_exige_confirmacao(self):
        with self.assertRaisesRegex(HTTPError,"Confirme"):
            self._rota(confirmado=False)
        self.assertEqual(self.ag.data,self.retirada)
        self.db.commit.assert_not_called()
    def test_rota_nao_remarca_concluida(self):
        with self.assertRaisesRegex(HTTPError,"concluir"):
            self._rota(concluido=True)
        self.assertEqual(self.ag.data,self.retirada)
        self.db.commit.assert_not_called()
    def test_rota_rollback_em_conflito(self):
        with self.assertRaisesRegex(HTTPError,"Estoque insuficiente"):
            self._rota(falha_estoque=True)
        self.db.rollback.assert_called_once()
        self.db.commit.assert_not_called()
        self.assertEqual(self.ag.data,self.retirada)
    def test_contrato_confirmado_aceita_horario_fora_do_limite_da_vitrine(self):
        ns = self.ns
        ns.update(Agenda=object(), Solicitacao=object(), Empresa=NS, Session=object, Request=object,
                  Form=lambda x:x, Depends=lambda x:None, get_db=None, empresa_logada=None,
                  RedirectResponse=lambda url,status_code:url,
                  _validar_hora_retirada_obrigatoria=Mock(side_effect=ValueError("Limite comercial")),
                  criar_ou_atualizar_retirada_obrigatoria=Mock())
        def query(model):
            q=MagicMock()
            q.filter_by.return_value=q
            q.with_for_update.return_value=q
            q.first.return_value=self.sol if model is ns["Solicitacao"] else self.ag
            return q
        self.db.query.side_effect=query
        f=load(["atualizar_retirada_obrigatoria_reserva"],ns)["atualizar_retirada_obrigatoria_reserva"]
        url=f(4,NS(session={}),"23:30",self.db,self.emp,self.retirada.isoformat(),True)
        self.assertIn("retirada_atualizada=1",url)
        self.assertEqual(self.sol.retirada_hora,time(23,30))
        ns["_validar_hora_retirada_obrigatoria"].assert_not_called()
        self.db.commit.assert_called_once()

    def test_checagem_estoque_limita_novos_dias(self):
        fonte=ast.unparse(FUNCS["_validar_estoque_antes_de_confirmar"])
        self.assertIn("max(item.data_evento, validar_desde or item.data_evento)",fonte)
        self.assertEqual(fonte.count("range(primeiro_deslocamento, (fim - item.data_evento).days)"),2)

if __name__=="__main__":
    unittest.main()
