"""Exercita a separação financeira, idempotência e validação do fluxo 1.0.274."""
import re
import unittest
from decimal import Decimal
from datetime import date, datetime
from types import SimpleNamespace as NS
from unittest.mock import Mock
from test_infinitepay_idempotencia_266 import extrair, FUNCS
import ast


class CaixinhaTest(unittest.TestCase):
    def test_centavos_exatos(self):
        f = extrair("_centavos_caixinha", re=re, Decimal=Decimal)
        for v, c in [("", 0), ("0", 0), ("5", 500), ("10,25", 1025), ("20.01", 2001)]:
            self.assertEqual(f(v), c)
        for v in ["-1", "1.005", "nan", "inf", "1e3", "10000000", "2,5.0"]:
            with self.assertRaises(ValueError):
                f(v)

    def registro(self, principal, tip):
        # Simula o write path com entidades e transação em memória, sem API externa.
        class Pagamento(NS):
            pass
        class Mov(NS):
            ordem = 0
        class Cobranca(NS):
            id = 1
            empresa_id = 1
            solicitacao_id = 3
            transaction_nsu = ""
            status = ""
        solicitacao, empresa = object(), object()
        item = NS(id=3, empresa_id=1, cliente=NS(nome="Cliente"))
        dono = NS(id=1)
        c = Cobranca(id=7, empresa_id=1, solicitacao_id=3, transaction_nsu=None, status="AGUARDANDO_PAGAMENTO",
                     pagamento_id=None, order_nsu="nsu", tipo_pagamento="restante" if principal else "caixinha",
                     valor_centavos=principal+tip, caixinha_centavos=tip, caixinha_empresa_id=2,
                     caixinha_lancamento_id=None, pago_em=None)
        db = Mock()
        db.get.side_effect = lambda modelo, ident: item if modelo is solicitacao else dono if modelo is empresa else None
        consulta = Mock()
        consulta.filter.return_value = consulta
        consulta.filter_by.return_value = consulta
        consulta.first.return_value = None
        consulta.scalar.return_value = 0
        consulta.all.return_value = []
        db.query.return_value = consulta
        added = []
        def add(obj):
            obj.id = 10 + len(added)
            added.append(obj)
        db.add.side_effect = add
        recalcular = Mock()
        aprovar = Mock()
        f = extrair("_registrar_pagamento_infinitepay", Solicitacao=solicitacao, Empresa=empresa,
                    InfinitePayCobranca=Cobranca, Pagamento=Pagamento,
                    LancamentoManualFinanceiro=Mov, logger=Mock(), func=Mock(),
                    hoje_financeiro_brasil=lambda: date(2026,12,16),
                    agora_utc=lambda: datetime(2026,12,16,18),
                    _conta_infinitepay=lambda db,id: NS(id=99),
                    _forma_pagamento_infinitepay=lambda forma: "pix",
                    _data_credito_infinitepay=lambda dia,forma: dia,
                    recalcular_pagamento_solicitacao=recalcular,
                    _pagamento_suficiente_para_confirmar=lambda a,b: True,
                    _aprovar_contrato_apos_pagamento=aprovar)
        self.assertTrue(f(db,c,"trans-7"))
        pagamentos = [p for p in added if isinstance(p, Pagamento)]
        movimentos = [m for m in added if isinstance(m, Mov)]
        self.assertEqual([p.valor for p in pagamentos], [principal/100] if principal else [])
        self.assertEqual([(m.categoria,m.valor) for m in movimentos],
                         ([("aluguel",principal/100)] if principal else []) + [("caixinha",tip/100)])
        self.assertEqual(c.caixinha_lancamento_id,movimentos[-1].id)
        self.assertEqual(c.status,"PAGO")
        self.assertEqual(recalcular.call_count, int(bool(principal)))
        self.assertEqual(aprovar.call_count, int(bool(principal)))
        n = len(added)
        self.assertTrue(f(db,c,"trans-7"))
        self.assertEqual(len(added),n)
        self.assertFalse(f(db,c,"outra-transacao"))
        self.assertEqual(len(added),n)

    def test_saldo_e_caixinha(self):
        self.registro(10000,2000)

    def test_avulsa_nao_quita_nem_aprova(self):
        self.registro(0,2000)

    def test_principal_legado(self):
        f=extrair("_principal_cobranca_centavos")
        self.assertEqual(f(NS(valor_centavos=12000,caixinha_centavos=2000)),10000)
        self.assertEqual(f(NS(valor_centavos=10000)),10000)

    def test_repasse_protegido_e_sem_transacao_externa(self):
        code=ast.unparse(FUNCS["financeiro_caixinha_repasse"])
        for regra in ["c.caixinha_repasse_id.is_(None)", "total != total_centavos",
                      "with_for_update(of=c)", "empresa_id=empresa.id", "categoria='caixinha'",
                      "x.caixinha_repasse_id = repasse.id", "db.commit()"]:
            self.assertIn(regra, code)
        self.assertNotIn("_infinitepay_post",code)
        self.assertNotIn("Pagamento(",code)
        self.assertIn('lanc.categoria', ast.unparse(FUNCS["financeiro_editar_manual"]))

if __name__ == "__main__":
    unittest.main()
