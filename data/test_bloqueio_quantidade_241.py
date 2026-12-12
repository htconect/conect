from datetime import date, timedelta
import pytest
from sqlalchemy import create_engine, text, inspect
from models import ProdutoServico, BloqueioProduto, ComboProdutoPrincipal, Empresa
from test_combos_multiplos_principais_222 import preparar, reservar, disponibilidade
import app


def test_parcial_soma_combo_periodo_e_empresa():
    engine, db, emp, cli = preparar()
    with db:
        p = ProdutoServico(empresa_id=emp.id,nome='Jukebox',quantidade_disponivel=5,ativo=True,vitrine_ativo=True)
        c = ProdutoServico(empresa_id=emp.id,nome='Combo',eh_combo=True,ativo=True,vitrine_ativo=True)
        outra = Empresa(nome='Outra',slug='outra241'); db.add_all([p,c,outra]); db.flush()
        q=ProdutoServico(empresa_id=outra.id,nome='Jukebox',quantidade_disponivel=5,ativo=True,vitrine_ativo=True); db.add(q)
        db.add(ComboProdutoPrincipal(empresa_id=emp.id,combo_id=c.id,produto_principal_id=p.id,quantidade_por_combo=1)); db.flush()
        dia=date.today()+timedelta(days=2)
        reservar(db,emp,cli,p,dia,2); db.commit()
        for _ in range(2):
            r=app.criar_bloqueio_produto(p.id,dia.isoformat(),(dia+timedelta(days=1)).isoformat(),'Manutenção',db,emp,quantidade='1')
            assert 'salvo=' in r.headers['location']
        assert disponibilidade(db,emp,dia)=={'Jukebox':1,'Combo':1}
        assert disponibilidade(db,outra,dia)=={'Jukebox':5}
        assert disponibilidade(db,emp,dia+timedelta(days=1))=={'Jukebox':3,'Combo':3}
        assert disponibilidade(db,emp,dia+timedelta(days=2))=={'Jukebox':5,'Combo':5}
        tentativa=reservar(db,emp,cli,c,dia,2,status='aguardando_aceite')
        with pytest.raises(app.HTTPException) as exc: app._validar_estoque_antes_de_confirmar(db,emp,tentativa)
        assert exc.value.status_code==409
        db.rollback()
        reg=db.query(BloqueioProduto).first(); app.excluir_bloqueio_produto(reg.id,db,emp)
        assert disponibilidade(db,emp,dia)=={'Jukebox':2,'Combo':2}
        assert not app._bloqueios_produtos_na_data(db,emp.id,dia)
    engine.dispose()


def test_migracao_preserva_bloqueio_total():
    e=create_engine('sqlite:///:memory:')
    with e.begin() as conn:
        conn.execute(text('CREATE TABLE bloqueios_produto (id INTEGER PRIMARY KEY)'))
        conn.execute(text('INSERT INTO bloqueios_produto (id) VALUES (1)'))
    app._garantir_coluna_bloqueio_quantidade(e); app._garantir_coluna_bloqueio_quantidade(e)
    with e.connect() as conn: assert conn.execute(text('SELECT quantidade FROM bloqueios_produto')).scalar() is None
    e.dispose()
