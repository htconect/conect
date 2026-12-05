from datetime import date,timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from database import Base
from models import Empresa, Cliente, ProdutoServico, ItemProdutoServicoEstoque, ProdutoServicoRecurso
from test_combos_multiplos_principais_222 import reservar, disponibilidade
import app

def test_repasse_avulso_mesmo_nome_recursos_distintos():
    engine=create_engine('sqlite:///:memory:'); Base.metadata.create_all(engine)
    dia=date.today()+timedelta(days=5)
    with Session(engine,autoflush=False) as db:
        a=Empresa(nome='Karaoke RJ',slug='krj',modulo_recursos_ativo=True)
        b=Empresa(nome='Vivioke',slug='vivioke',modulo_recursos_ativo=True)
        db.add_all([a,b]);db.flush()
        c=Cliente(empresa_id=a.id,nome='Cliente',identificador='cliente')
        p=ProdutoServico(empresa_id=a.id,nome='Jukebox Básico',quantidade_disponivel=2,ativo=True,vitrine_ativo=True)
        q=ProdutoServico(empresa_id=b.id,nome='Jukebox Básico',quantidade_disponivel=2,ativo=True,vitrine_ativo=True)
        ra=ItemProdutoServicoEstoque(empresa_id=a.id,nome='Microfone origem',quantidade_estoque=4)
        rb=ItemProdutoServicoEstoque(empresa_id=b.id,nome='Microfone destino',quantidade_estoque=1)
        db.add_all([c,p,q,ra,rb]);db.flush()
        db.add_all([ProdutoServicoRecurso(empresa_id=a.id,produto_id=p.id,item_estoque_id=ra.id,quantidade_por_unidade=2),ProdutoServicoRecurso(empresa_id=b.id,produto_id=q.id,item_estoque_id=rb.id,quantidade_por_unidade=1)])
        s1=reservar(db,a,c,p,dia);s2=reservar(db,a,c,p,dia);db.commit()
        assert disponibilidade(db,a,dia)['Jukebox Básico']==0
        r=app.transferir_solicitacao_empresa(s1.id,b.id,'',db,a)
        assert 'repasse_validado=1' in r.headers['location'],r.headers['location']
        assert disponibilidade(db,a,dia)['Jukebox Básico']==1
        assert app._comprometimento_recursos_data(db,b.id,dia)=={rb.id:1}
        r=app.transferir_solicitacao_empresa(s2.id,b.id,'',db,a)
        assert 'erro=' in r.headers['location'],r.headers['location']
        assert disponibilidade(db,a,dia)['Jukebox Básico']==1
        rb.quantidade_estoque=2;db.commit()
        r=app.transferir_solicitacao_empresa(s2.id,b.id,'',db,a)
        assert 'repasse_validado=1' in r.headers['location'],r.headers['location']
        assert disponibilidade(db,a,dia)['Jukebox Básico']==2
        assert disponibilidade(db,b,dia)['Jukebox Básico']==0
        assert app._comprometimento_recursos_data(db,b.id,dia)=={rb.id:2}
