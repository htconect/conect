from sqlalchemy import create_engine, inspect, text
import app


def test_migracao_base_legada_idempotente(monkeypatch):
    eng = create_engine('sqlite:///:memory:')
    monkeypatch.setattr(app, 'engine', eng)
    with eng.begin() as c:
        c.execute(text('CREATE TABLE itens_produto_servico_estoque (id INTEGER PRIMARY KEY, nome TEXT)'))
        c.execute(text('CREATE TABLE solicitacoes (id INTEGER PRIMARY KEY, humiat_processado BOOLEAN, aceite_em TIMESTAMP, status TEXT, humiat_custo INTEGER)'))
        c.execute(text("INSERT INTO solicitacoes VALUES (1,false,NULL,'reserva_confirmada',0),(2,true,NULL,'reserva_confirmada',3),(3,false,NULL,'reserva',0),(4,false,NULL,'aceite_pagamento_pendente',0)"))
        c.execute(text("INSERT INTO itens_produto_servico_estoque VALUES (1,'JBL')"))
    app._garantir_schema_contagem_equipamentos_232()
    assert 'conta_como_equipamento' in {c['name'] for c in inspect(eng).get_columns('itens_produto_servico_estoque')}
    with eng.begin() as c:
        assert c.execute(text('SELECT humiat_gratis_usados,humiat_custo FROM solicitacoes ORDER BY id')).all() == [(-1,0),(None,3),(None,0),(-1,0)]
        c.execute(text('UPDATE itens_produto_servico_estoque SET conta_como_equipamento = false WHERE id = 1'))
        c.execute(text("UPDATE solicitacoes SET status='reserva_confirmada' WHERE id=3"))
    app._garantir_schema_contagem_equipamentos_232()
    with eng.connect() as c:
        assert c.execute(text('SELECT conta_como_equipamento FROM itens_produto_servico_estoque')).scalar() == 0
        assert c.execute(text('SELECT humiat_gratis_usados FROM solicitacoes WHERE id=3')).scalar() is None
    eng.dispose()
