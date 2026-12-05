from datetime import date, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from database import Base
from models import Empresa, Cliente, ProdutoServico, Solicitacao
from test_combos_multiplos_principais_222 import reservar, disponibilidade
import app


def test_duas_jukebox_repasses_em_sessoes_separadas():
    engine=create_engine('sqlite:///:memory:'); Base.metadata.create_all(engine)
    dia=date.today()+timedelta(days=5)
    with Session(engine,autoflush=False) as db:
        a=Empresa(nome='Karaoke RJ',slug='krj'); b=Empresa(nome='Vivioke',slug='vivioke');db.add_all([a,b]);db.flush()
        c=Cliente(empresa_id=a.id,nome='Cliente',identificador='cliente'); p=ProdutoServico(empresa_id=a.id,nome='Jukebox Básico',quantidade_disponivel=2,ativo=True,vitrine_ativo=True); q=ProdutoServico(empresa_id=b.id,nome='Jukebox Básico',quantidade_disponivel=2,ativo=True,vitrine_ativo=True);db.add_all([c,p,q]);db.flush()
        ids=[reservar(db,a,c,p,dia).id for _ in range(2)]; aid,bid=a.id,b.id;db.commit()
    for i,sid in enumerate(ids,1):
        with Session(engine,autoflush=False) as db:
            a=db.get(Empresa,aid)
            r=app.transferir_solicitacao_empresa(sid,bid,'',db,a)
            assert 'repasse_validado=1' in r.headers['location'],r.headers['location']
        with Session(engine,autoflush=False) as db:
            a,b=db.get(Empresa,aid),db.get(Empresa,bid)
            assert disponibilidade(db,a,dia)['Jukebox Básico']==i
            assert disponibilidade(db,b,dia)['Jukebox Básico']==2-i
            d=app._diagnostico_repasse_estoque(db,db.get(Solicitacao,sid))
            assert d['validado'] and [x['quantidade'] for x in d['linhas']]==[0,1]
    # repair a legacy reverse link without creating another copy
    with Session(engine,autoflush=False) as db:
        sol=db.get(Solicitacao,ids[0]); cid=sol.transferencia_copia_id;sol.transferencia_copia_id=None;db.commit()
        r=app.transferir_solicitacao_empresa(sol.id,bid,'',db,db.get(Empresa,aid))
        assert 'repasse_validado=1' in r.headers['location']
        assert sol.transferencia_copia_id==cid
        assert disponibilidade(db,db.get(Empresa,bid),dia)['Jukebox Básico']==0
