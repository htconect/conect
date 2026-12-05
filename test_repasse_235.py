from datetime import date, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from database import Base
from models import Empresa, Cliente, ProdutoServico, Solicitacao, Pagamento
from test_combos_multiplos_principais_222 import reservar, disponibilidade
import app


def test_repasse_estoque_vitrine_e_financeiro_autoflush_desligado():
    engine=create_engine('sqlite:///:memory:'); Base.metadata.create_all(engine)
    with Session(engine, autoflush=False) as db:
        a=Empresa(nome='Origem',slug='origem'); b=Empresa(nome='Destino',slug='destino'); db.add_all([a,b]);db.flush()
        c=Cliente(empresa_id=a.id,nome='Cliente',identificador='cliente'); pa=ProdutoServico(empresa_id=a.id,nome='Portátil',quantidade_disponivel=1,ativo=True,vitrine_ativo=True); pb=ProdutoServico(empresa_id=b.id,nome='Portátil',quantidade_disponivel=1,ativo=True,vitrine_ativo=True)
        db.add_all([c,pa,pb]);db.flush(); dia=date.today()+timedelta(days=2)
        sol=reservar(db,a,c,pa,dia); sol.valor=500; sol.sinal=100; sol.valor_pago=100; sol.sinal_recebido=True
        db.add(Pagamento(empresa_id=a.id,solicitacao_id=sol.id,valor=100,data_pagamento=date.today(),forma_pagamento='pix'));db.commit()
        assert disponibilidade(db,a,dia)['Portátil']==0
        resposta=app.transferir_solicitacao_empresa(sol.id,b.id,'',db,a)
        assert 'repasse_validado=1' in resposta.headers['location']
        copia=db.get(Solicitacao,sol.transferencia_copia_id)
        assert disponibilidade(db,a,dia)['Portátil']==1
        assert disponibilidade(db,b,dia)['Portátil']==0
        assert sol.valor_repasse==100 and copia.valor_pago==100
        assert app.recalcular_pagamento_solicitacao(db,copia)==100
        db.commit()
        pos_a=app._posicao_financeira_atual(db,a.id,dia); pos_b=app._posicao_financeira_atual(db,b.id,dia)
        assert pos_a['pagar_repasses']==100 and pos_a['receber_contratos']==0
        assert pos_b['receber_interempresa']==100 and pos_b['receber_contratos']==400
        db.add(Pagamento(empresa_id=b.id,solicitacao_id=copia.id,valor=400,data_pagamento=date.today(),forma_pagamento='pix'))
        assert app.recalcular_pagamento_solicitacao(db,copia)==500
        db.commit()
        app.transferir_solicitacao_empresa(sol.id,b.id,'',db,a)
        assert copia.valor_pago==500
        assert app._posicao_financeira_atual(db,b.id,dia)['receber_contratos']==0
