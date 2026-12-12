"""Regressões D+1: confirmação do contrato e disponibilidade são datas distintas."""
from datetime import date, time
from types import SimpleNamespace
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from database import Base
from models import Empresa, Cliente, Solicitacao, Pagamento, InfinitePayCobranca, LancamentoManualFinanceiro
import app


@pytest.mark.parametrize("venda,credito", [
    (date(2026,12,3), date(2026,12,4)),
    (date(2026,12,4), date(2026,12,7)),
    (date(2026,12,5), date(2026,12,7)),
    (date(2026,12,6), date(2026,12,7)),
    (date(2026,12,24), date(2026,12,28)),
    (date(2026,11,19), date(2026,11,23)),
    (date(2026,2,13), date(2026,2,18)),
    (date(2026,4,2), date(2026,4,6)),
    (date(2026,6,3), date(2026,6,5)),
    (date(2026,12,31), date(2027,1,4)),
    (date(2026,8,31), date(2026,9,1)),
])
def test_datas(venda, credito):
    assert app._data_credito_infinitepay(venda, "cartao") == credito
    assert app._data_credito_infinitepay(venda, "pix") == venda
    assert app._data_credito_infinitepay(venda, "infinitepay") == venda


def test_registro_financeiro_e_confirmacao(monkeypatch):
    sexta, segunda = date(2026,12,4), date(2026,12,7)
    monkeypatch.setattr(app, "hoje_financeiro_brasil", lambda: sexta)
    monkeypatch.setattr(app, "criar_eventos_operacionais", lambda *a: None)
    monkeypatch.setattr(app, "_processar_humiat_aceite", lambda *a: None)
    monkeypatch.setattr(app, "usuario_pode_financeiro", lambda *a: True)
    monkeypatch.setattr(app.templates, "TemplateResponse", lambda name, context: context)
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine, autoflush=False) as db:
        emp = Empresa(nome="KRJ", slug="krj")
        outra = Empresa(nome="Outra", slug="outra")
        db.add_all([emp, outra]); db.flush()
        cli = Cliente(empresa_id=emp.id, nome="Cliente", identificador="cli")
        db.add(cli); db.flush()
        def pagar(metodo, valor, nsu):
            sol = Solicitacao(empresa_id=emp.id, cliente_id=cli.id,
                data_evento=segunda, hora_inicio=time(15), hora_fim=time(20),
                status="aceite_pagamento_pendente", valor=valor, sinal=valor)
            db.add(sol); db.flush()
            cob = InfinitePayCobranca(empresa_id=emp.id, solicitacao_id=sol.id,
                order_nsu=nsu, tipo_pagamento="integral", valor_centavos=int(valor*100))
            db.add(cob); db.flush()
            assert app._registrar_pagamento_infinitepay(db, cob, "trans-"+nsu, capture_method=metodo)
            assert sol.status == "reserva_confirmada"
            assert sol.valor_pago == valor
            assert cob.status == "PAGO"
            p = db.get(Pagamento, cob.pagamento_id)
            assert p.data_pagamento == sexta
            l = db.query(LancamentoManualFinanceiro).filter_by(pagamento_id=p.id).one()
            # Um segundo retorno do checkout/webhook não cria duplicatas nem adia a data.
            assert app._registrar_pagamento_infinitepay(db, cob, "trans-"+nsu, capture_method=metodo)
            assert db.query(LancamentoManualFinanceiro).filter_by(pagamento_id=p.id).count() == 1
            return p, l
        cartao, credito = pagar("credit_card", 100, "card")
        pix, imediato = pagar("pix", 50, "pix")
        assert credito.data == segunda
        assert imediato.data == sexta
        assert app._creditos_infinitepay_pendentes(db, outra.id, sexta, [credito.conta_id]) == []
        assert [l.id for l in app._creditos_infinitepay_pendentes(db, emp.id, sexta, [credito.conta_id])] == [credito.id]
        # Data do lançamento manual não segue a regra de cartão online.
        db.add(LancamentoManualFinanceiro(empresa_id=emp.id, conta_id=credito.conta_id,
            data=sexta, descricao="Manual", valor=25, tipo="real", categoria="aluguel"))
        db.commit()
        pos = app._posicao_financeira_atual(db, emp.id)
        assert pos["banco"] == 75
        assert pos["receber"] == 100
        assert pos["projetado"] == 175
        rel = app._dados_relatorio_financeiro_categoria(db, emp.id, sexta, segunda)
        assert rel["entradas"] == 75
        contexto = app.financeiro(SimpleNamespace(query_params={}, session={}), conta_id=credito.conta_id,
            mes_cards="2026-12", db=db, empresa=emp)
        assert contexto["entradas"] == 75
        assert contexto["saldo_banco"] == 75
        assert contexto["total_creditos_pendentes"] == 100
        # Editar valor não deve antecipar o crédito.
        app._sincronizar_movimento_infinitepay(db, cartao, recalcular_data=False)
        assert credito.data == segunda
        app._sincronizar_movimento_infinitepay(db, cartao)
        assert credito.data == segunda
        db.commit()
        monkeypatch.setattr(app, "hoje_financeiro_brasil", lambda: segunda)
        pos = app._posicao_financeira_atual(db, emp.id)
        assert pos["banco"] == 175
        assert pos["receber"] == 0
        assert pos["projetado"] == 175
        assert app._dados_relatorio_financeiro_categoria(db, emp.id, sexta, segunda)["entradas"] == 175
    engine.dispose()
