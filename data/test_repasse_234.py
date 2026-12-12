from datetime import date, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from database import Base
from models import Empresa, Cliente, ProdutoServico, ItemProdutoServicoEstoque, OpcionalEmpresa, SolicitacaoOpcional, Agenda, Solicitacao
from test_combos_multiplos_principais_222 import reservar
import app


def test_repasse_validacao_e_retorno():
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        a = Empresa(nome='Origem', slug='origem', modulo_recursos_ativo=True)
        b = Empresa(nome='Destino', slug='destino', modulo_recursos_ativo=True)
        db.add_all([a,b]); db.flush()
        c = Cliente(empresa_id=a.id, nome='Teste', identificador='teste')
        pa = ProdutoServico(empresa_id=a.id, nome='Portátil', quantidade_disponivel=2)
        pb = ProdutoServico(empresa_id=b.id, nome='Portatil', quantidade_disponivel=2)
        ra = ItemProdutoServicoEstoque(empresa_id=a.id,nome='JBL',quantidade_estoque=2)
        rb = ItemProdutoServicoEstoque(empresa_id=b.id,nome='JBL',quantidade_estoque=0)
        db.add_all([c,pa,pb,ra,rb]); db.flush()
        oa = OpcionalEmpresa(empresa_id=a.id,nome='JBL',item_estoque_id=ra.id)
        ob = OpcionalEmpresa(empresa_id=b.id,nome='JBL',item_estoque_id=rb.id)
        db.add_all([oa,ob]); db.flush()
        dia = date.today()+timedelta(days=7)
        sol = reservar(db,a,c,pa,dia)
        db.add(SolicitacaoOpcional(empresa_id=a.id,solicitacao_id=sol.id,opcional_id=oa.id,item_estoque_id=ra.id,nome='JBL',quantidade=1))
        db.commit()
        app.transferir_solicitacao_empresa(sol.id,b.id,'',db,a)
        assert not sol.transferencia_copia_id
        assert app._alugado_por_produto_data(db,a.id,dia)=={pa.id:1}
        rb.quantidade_estoque=1; db.commit()
        app.transferir_solicitacao_empresa(sol.id,b.id,'',db,a)
        assert sol.transferencia_copia_id
        copia=db.get(Solicitacao,sol.transferencia_copia_id)
        assert copia.itens[0].produto_id==pb.id
        assert app._alugado_por_produto_data(db,a.id,dia)=={}
        assert app._alugado_por_produto_data(db,b.id,dia)=={pb.id:1}
        assert app._comprometimento_recursos_data(db,b.id,dia)=={rb.id:1}
        assert db.query(Agenda).filter_by(solicitacao_id=sol.id).count()==0
        assert db.query(Agenda).filter_by(solicitacao_id=copia.id).count()>0
        outro = reservar(db,a,c,pa,dia,quantidade=2)
        db.commit()
        app.transferir_solicitacao_empresa(sol.id,0,'',db,a)
        assert sol.transferencia_copia_id == copia.id
        assert app._alugado_por_produto_data(db,b.id,dia)=={pb.id:1}
        outro.status='cancelada'; db.commit()
        app.transferir_solicitacao_empresa(sol.id,0,'',db,a)
        assert app._alugado_por_produto_data(db,a.id,dia)=={pa.id:1}
        assert app._alugado_por_produto_data(db,b.id,dia)=={}
