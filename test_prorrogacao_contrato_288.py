"""Prorrogação no mesmo contrato: valor, estoque, busca e migração."""
import ast
import sqlite3
import unittest
from datetime import date, time, timedelta
from decimal import Decimal
from types import SimpleNamespace as NS
from pathlib import Path
from unittest.mock import MagicMock, Mock
from urllib.parse import unquote, quote
import re
from test_schema_autorizacao_sem_sinal_286 import SQLiteBind, sqlite_inspect

TREE=ast.parse(Path(__file__).with_name("app.py").read_text())
FUNCS={n.name:n for n in TREE.body if isinstance(n,ast.FunctionDef)}

class HTTPException(Exception):
    def __init__(self,status_code,detail=None):
        self.status_code=status_code
        self.detail=detail
        super().__init__(detail)

def carregar(nome, ns):
    f=ast.parse(ast.unparse(FUNCS[nome])).body[0]
    f.decorator_list=[]
    exec(compile(ast.Module(body=[f],type_ignores=[]),"app.py","exec"),ns)
    return ns[nome]

class TestProrrogacao(unittest.TestCase):
    def setUp(self):
        self.s=NS(id=50,empresa_id=1,contrato_id=3,public_token="mesmo-token",
            data_evento=date(2026,12,31),hora_inicio=time(14),hora_fim=time(20),
            retirada_data=date(2027,1,2),retirada_hora=time(10),retirada_obrigatoria=True,
            cortesia_retirada=False,valor=750,valor_pago=750,sinal=200,
            valor_equipamentos=700,valor_frete=50,valor_desconto=0,
            valor_horas_adicionais=0,valor_desconto_quitacao=0,
            dias_prorrogados=0,valor_prorrogacao=0,status="reserva_confirmada",
            transferencia_origem_id=None,empresa_transferida_id=None,cancelado_em=None,
            itens=[NS(id=5,quantidade=1)],opcionais_contrato=[NS(id=15,quantidade=1)])
        self.b=NS(id=71,data=self.s.retirada_data,hora_inicio=time(10),status_operacional="pendente",
                  empresa_parceira_id=2,equipe_parceira_id=4,equipe_id=None,roteirizado=True,
                  roteiro_parceira_salvo=True,retirada_hora_base="old",observacoes_operacionais="")
        self.empresa=NS(id=1)
        self.db=MagicMock()
        self.original=vars(self.s).copy()
        self.busca_original=vars(self.b).copy()
        self.db.rollback.side_effect=lambda: (vars(self.s).update(self.original),vars(self.b).update(self.busca_original))
        self.Agenda=object();self.Solicitacao=object()
        self.retirada_existe=True
        def query(model):
            q=MagicMock()
            q.filter_by.return_value=q
            q.with_for_update.return_value=q
            q.first.return_value=self.s if model is self.Solicitacao else self.b if self.retirada_existe else None
            return q
        self.db.query.side_effect=query
        def sincronizar(db,item):
            self.b.data=item.retirada_data
            self.b.hora_inicio=item.retirada_hora
            self.retirada_existe=True
        self.ns=dict(globals(),Agenda=self.Agenda,Solicitacao=self.Solicitacao,
                    Empresa=NS,Session=object,Request=object,Form=lambda x:x,Depends=lambda x:None,
                    get_db=None,empresa_logada=None,RedirectResponse=lambda url,status_code:unquote(url),
                    _proteger_edicao_repasse=Mock(),
                    contrato_aprovado_para_operacao=lambda s:s.status=="reserva_confirmada" and bool(s.itens),
                    _previsao_retirada_operacional=lambda s,e:(date(2027,1,2),time(10)),
                    _infinitepay_habilitada=Mock(return_value=False),
                    _infinitepay_cobranca_pendente_ativa=Mock(return_value=None),
                    _validar_estoque_antes_de_confirmar=Mock(),
                    criar_ou_atualizar_retirada_obrigatoria=Mock(side_effect=sincronizar),
                    _marcar_reenvio_contrato=Mock(),
                    HistoricoOpcionalContrato=NS,moeda_br=lambda n:f"{n:.2f}")
        for nome in ("_pode_prorrogar_contrato","_base_prorrogacao_contrato","_valor_prorrogacao_informado","prorrogar_contrato"):
            carregar(nome,self.ns)
    def salvar(self,dias=2,valor="200,00",base="2027-01-02",confirma=True):
        return self.ns["prorrogar_contrato"](50,NS(session={"usuario_nome":"Junior"}),dias,valor,base,confirma,self.db,self.empresa)

    def test_promocao_ano_novo_reserva_2_e_3_janeiro(self):
        self.assertIn("prorrogado=1", self.salvar())
        self.assertEqual(self.s.retirada_data,date(2027,1,4))
        self.assertEqual((self.s.valor,self.s.valor_pago,self.s.valor_prorrogacao,self.s.dias_prorrogados),(950,750,200,2))
        self.assertEqual((self.s.id,self.s.public_token,self.s.data_evento,self.s.sinal,self.s.valor_frete),(50,"mesmo-token",date(2026,12,31),200,50))
        self.assertEqual(self.s.itens,self.original["itens"])
        self.assertEqual(self.s.opcionais_contrato,self.original["opcionais_contrato"])
        self.ns["_validar_estoque_antes_de_confirmar"].assert_called_once_with(self.db,self.empresa,self.s,validar_desde=date(2027,1,2))
        self.assertEqual((self.b.id,self.b.data,self.b.empresa_parceira_id,self.b.equipe_parceira_id),(71,date(2027,1,4),2,4))
        self.assertFalse(self.b.roteiro_parceira_salvo)
        self.assertFalse(self.b.roteirizado)
        self.assertEqual(self.b.status_operacional,"pendente")
        self.ns["_marcar_reenvio_contrato"].assert_called_once_with(self.s)
        self.assertEqual(self.db.add.call_args.args[0].valor_novo,950)
        self.db.commit.assert_called_once()

    def test_cortesia_sem_alterar_valor_ainda_valida_estoque(self):
        self.ns["_infinitepay_habilitada"].return_value=True
        self.ns["_infinitepay_cobranca_pendente_ativa"].return_value=object()
        self.assertIn("prorrogado=1",self.salvar(valor="0,00"))
        self.assertEqual((self.s.valor,self.s.valor_prorrogacao,self.s.valor_pago,self.s.dias_prorrogados),(750,0,750,2))
        self.ns["_validar_estoque_antes_de_confirmar"].assert_called_once()
        self.ns["_infinitepay_cobranca_pendente_ativa"].assert_not_called()

    def test_estoque_insuficiente_reverte_tudo(self):
        self.ns["_validar_estoque_antes_de_confirmar"].side_effect=HTTPException(409,"Estoque insuficiente")
        self.assertIn("Estoque insuficiente",self.salvar())
        self.db.rollback.assert_called_once()
        self.db.commit.assert_not_called()
        self.assertEqual(vars(self.s),self.original)
        self.assertEqual(vars(self.b),self.busca_original)
        self.ns["_marcar_reenvio_contrato"].assert_not_called()

    def test_repeticao_nao_duplica_adicional(self):
        self.salvar()
        self.original=vars(self.s).copy()
        self.busca_original=vars(self.b).copy()
        self.assertIn("A data da retirada mudou",self.salvar())
        self.assertEqual(self.s.valor,950)
        self.db.commit.assert_called_once()

    def test_nova_prorrogacao_acumula(self):
        self.salvar()
        self.assertIn("prorrogado=1",self.salvar(1,"50.25","2027-01-04"))
        self.assertEqual((self.s.dias_prorrogados,self.s.valor_prorrogacao,self.s.valor),(3,250.25,1000.25))
        self.assertEqual(self.s.retirada_data,date(2027,1,5))

    def test_checkout_antigo_impede_acrescimo(self):
        self.ns["_infinitepay_habilitada"].return_value=True
        self.ns["_infinitepay_cobranca_pendente_ativa"].return_value=object()
        self.assertIn("cobrança InfinitePay pendente",self.salvar())
        self.db.commit.assert_not_called()
        self.ns["_validar_estoque_antes_de_confirmar"].assert_not_called()

    def test_retirada_encerrada_nao_prorroga(self):
        self.b.status_operacional="concluido"
        self.assertIn("Somente um contrato ativo",self.salvar())
        self.db.commit.assert_not_called()

    def test_contrato_sem_data_obrigatoria_valida_desde_fim_original(self):
        self.s.retirada_data=None;self.s.retirada_obrigatoria=False;self.s.cortesia_retirada=True
        self.assertIn("prorrogado=1",self.salvar())
        self.ns["_validar_estoque_antes_de_confirmar"].assert_called_once_with(self.db,self.empresa,self.s,validar_desde=date(2027,1,1))
        self.assertTrue(self.s.retirada_obrigatoria)
        self.assertFalse(self.s.cortesia_retirada)

    def test_sem_busca_existente_materializa_no_mesmo_contrato(self):
        self.retirada_existe=False
        self.assertIn("prorrogado=1",self.salvar())
        self.ns["criar_ou_atualizar_retirada_obrigatoria"].assert_called_once_with(self.db,self.s)

    def test_valores_invalidos(self):
        for valor in ("-200","NaN","inf","1.234,00","200,001",""):
            with self.subTest(valor=valor):
                self.assertIn("valor adicional válido",self.salvar(valor=valor))
        self.db.commit.assert_not_called()

    def test_prazo_validado_e_confirmacao(self):
        self.assertIn("Confirme",self.salvar(dias=0))
        self.assertIn("Confirme",self.salvar(confirma=False))
        self.assertIn("45 dias",self.salvar(dias=45))
        self.db.commit.assert_not_called()

class TestComposicaoProrrogacao(unittest.TestCase):
    def test_edicao_opcionais_preserva_prorrogacao(self):
        ns=dict(globals(),Solicitacao=NS)
        carregar("_total_pedido_frete_unico",ns)
        f=carregar("_totais_alteracao_opcionais",ns)
        s=NS(valor_equipamentos=700,valor_frete=50,valor_desconto=0,valor_horas_adicionais=0,
             valor=950,valor_prorrogacao=200,valor_desconto_quitacao=0)
        self.assertEqual(f(s,80,0),(780,1030))
        self.assertEqual(f(s,0,20),(680,930))

    def test_composicao_contrato_e_recalculo_preservam_valor_adicional(self):
        ns=dict(globals(),Solicitacao=NS,Cupom=NS,_calcular_desconto_cupom=lambda t,c:0,
            _rotulo_desconto_cupom=lambda *a:"")
        carregar("_total_pedido_frete_unico",ns)
        comp=carregar("composicao_valores_contrato",ns)
        regravar=carregar("_aplicar_composicao_comercial",ns)
        s=NS(valor_equipamentos=700,valor_frete=50,valor_desconto=0,valor_horas_adicionais=0,
             valor=950,valor_prorrogacao=200,dias_prorrogados=2,valor_desconto_quitacao=0)
        c=comp(s)
        self.assertEqual((c["equipamentos"],c["prorrogacao"],c["dias_prorrogados"],c["total"]),(700,200,2,950))
        regravar(s,700,50,None)
        self.assertEqual(s.valor,950)

    def test_migracao_legada_idempotente(self):
        db=sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("CREATE TABLE solicitacoes(id INTEGER PRIMARY KEY,valor REAL,valor_pago REAL); INSERT INTO solicitacoes VALUES(1,750,200);")
        f=carregar("_garantir_schema_prorrogacao",dict(text=lambda x:x,inspect=sqlite_inspect))
        f(SQLiteBind(db))
        self.assertEqual(db.execute("SELECT * FROM solicitacoes").fetchone(),(1,750,200,0,0))
        db.execute("UPDATE solicitacoes SET dias_prorrogados=2,valor_prorrogacao=200")
        db.commit()
        f(SQLiteBind(db))
        self.assertEqual(db.execute("SELECT * FROM solicitacoes").fetchone(),(1,750,200,2,200))

    def test_estoque_usa_intervalo_exclusivo_ate_retirada(self):
        fonte=ast.unparse(FUNCS["_reservas_ativas_na_data"])
        self.assertIn("Solicitacao.retirada_data > data_consulta",fonte)
        fonte=ast.unparse(FUNCS["_validar_estoque_antes_de_confirmar"])
        self.assertIn("_comprometimento_recursos_data",fonte)
        self.assertIn("_bloquear_estoque_antes_de_reservar",fonte)
        self.assertIn("excluir_solicitacao_id=item.id",fonte)

if __name__=="__main__":
    unittest.main()
