"""Conversão de parceria pendente em repasse total: regras e roteiro."""
import unittest
import ast
from datetime import date,time,datetime,timedelta
from types import SimpleNamespace as NS
from test_recursos_parceria_249 import TREE,extrair

class Erro(Exception):
    def __init__(self,status,detail):
        self.status_code=status
        super().__init__(detail)

class TestConversaoParceria(unittest.TestCase):
    def setUp(self):
        self.dia=date(2026,12,11)
        self.a=NS(id=9,solicitacao_id=276,empresa_id=1,empresa_parceira_id=2,
                  tipo_evento="entrega",status_operacional="pendente",data=self.dia,
                  hora_inicio=time(13),previsao_entrega="13:00",equipe_parceira_id=7,
                  roteiro_parceira_salvo=True,observacoes_operacionais="Roteiro salvo",
                  instrucoes_parceira="Portaria")
        self.planejar=extrair("_planejar_conversao_parceria",{})
    def test_mesma_empresa_pendente(self):
        antes=vars(self.a).copy()
        r,erro=self.planejar([self.a],276,1,2)
        self.assertFalse(erro)
        self.assertEqual(r["entrega"]["equipe_id"],7)
        self.assertEqual(r["entrega"]["hora_inicio"],time(13))
        self.assertEqual(vars(self.a),antes)
    def test_terceiro_copia_em_andamento_e_duplicidade_bloqueados(self):
        for a,d in [(self.a,3),(self.a,0),
                    (NS(**(vars(self.a)|{"solicitacao_id":999})),2),
                    (NS(**(vars(self.a)|{"status_operacional":"a_caminho"})),2),
                    (NS(**(vars(self.a)|{"status_operacional":"concluido"})),2)]:
            self.assertTrue(self.planejar([a],276,1,d)[1])
        self.assertTrue(self.planejar([self.a,self.a],276,1,2)[1])
    def test_conversao_preserva_rota_propria(self):
        copia=NS(id=300,data_evento=self.dia,hora_inicio=time(17),hora_fim=time(22),
                 retirada_obrigatoria=False,cliente=NS(nome="Cliente"),bairro="Centro")
        evento=NS(tipo_evento="entrega",status_operacional="pendente",data=self.dia,
                  hora_inicio=time(17),observacoes_operacionais=None,
                  empresa_parceira_id=None,equipe_parceira_id=None)
        Agenda,Equipe=object(),object()
        class DB:
            def flush(self):pass
            def query(self,m):self.modelo=m;return self
            def filter_by(self,**kw):return self
            def with_for_update(self):return self
            def all(self):return [evento] if self.modelo is Agenda else [NS(id=7)]
        ns=dict(Agenda=Agenda,Equipe=Equipe,HTTPException=Erro,SimpleNamespace=NS,
                nome_item_reserva=lambda c:"Karaokê",_empresa_modulo_ativo=lambda e,m:True,
                date=date,datetime=datetime,timedelta=timedelta,
                retirada_obrigatoria_ativa=lambda s:s.retirada_obrigatoria)
        # Validator annotations reference Agenda; use a separate namespace with actual type.
        vn=dict(ns,Agenda=object)
        ns["_validar_horario_roteiro_parceira"]=extrair("_validar_horario_roteiro_parceira",vn)
        aplicar=extrair("_aplicar_roteiros_conversao_parceria",ns)
        r,_=self.planejar([self.a],276,1,2)
        aplicar(DB(),copia,NS(id=2),r)
        self.assertEqual(evento.hora_inicio,time(13))
        self.assertEqual(evento.equipe_id,7)
        self.assertTrue(evento.roteirizado)
        self.assertFalse(evento.roteiro_parceira_salvo)
        self.assertIsNone(evento.empresa_parceira_id)
        self.assertIn("Portaria",evento.observacoes_operacionais)
    def test_validacao_e_rollback_mesma_transacao(self):
        fun=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=="transferir_solicitacao_empresa")
        fonte=ast.unparse(fun)
        self.assertLess(fonte.index("_planejar_conversao_parceria("),fonte.index("_sincronizar_copia_transferencia("))
        self.assertLess(fonte.index("_sincronizar_copia_transferencia("),fonte.index("_aplicar_roteiros_conversao_parceria("))
        self.assertIn("except HTTPException as exc:\n            db.rollback()",fonte)
        self.assertIn("evento.status_operacional == 'concluido'",fonte)

if __name__=="__main__":unittest.main()
