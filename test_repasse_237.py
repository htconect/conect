from datetime import date,timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from database import Base
from models import Empresa, Cliente, ProdutoServico, Solicitacao, ReservaItem
from test_combos_multiplos_principais_222 import reservar, disponibilidade
import app


def test_regularizar_copia_legada_com_nome_diferente():
    engine=create_engine('sqlite:///:memory:'); Base.metadata.create_all(engine)
    dia=date.today()+timedelta(days=5)
    with Session(engine,autoflush=False) as db:
        a=Empresa(nome='Karaoke RJ',slug='krj'); b=Empresa(nome='Vivioke',slug='vivioke');db.add_all([a,b]);db.flush()
        c=Cliente(empresa_id=a.id,nome='Cliente',identificador='cliente'); p=ProdutoServico(empresa_id=a.id,nome='Jukebox Básico',quantidade_disponivel=2,ativo=True,vitrine_ativo=True); q=ProdutoServico(empresa_id=b.id,nome='Jukebox Residencial',quantidade_disponivel=2,ativo=True,vitrine_ativo=True);db.add_all([c,p,q]);db.flush()
        ids=[]
        for _ in range(2):
            sol=reservar(db,a,c,p,dia); sol.empresa_transferida_id=b.id; sol.valor_repasse=100
            cd=app._copiar_cliente_para_empresa(db,c,b.id)
            cp=Solicitacao(empresa_id=b.id,cliente_id=cd.id,data_evento=dia,hora_inicio=sol.hora_inicio,hora_fim=sol.hora_fim,status='aceito',transferencia_origem_id=sol.id,humiat_status='transferencia_interna',humiat_processado=True); db.add(cp);db.flush()
            sol.transferencia_copia_id=cp.id
            db.add(ReservaItem(empresa_id=b.id,solicitacao_id=cp.id,nome='Jukebox Básico',quantidade=1))
            ids.append((sol.id,cp.id,sol.itens[0].id))
        aid,bid,pid,qid=a.id,b.id,p.id,q.id;db.commit()
    for i,(sid,cid,lid) in enumerate(ids,1):
        with Session(engine,autoflush=False) as db:
            a,b=db.get(Empresa,aid),db.get(Empresa,bid)
            d=app._diagnostico_repasse_estoque(db,db.get(Solicitacao,sid))
            assert not d['validado'] and d['erro'] and d['mapeamentos'][0]['opcoes'][0].id==qid
            r=app.transferir_solicitacao_empresa(sid,bid,'',db,a)
            assert 'erro=' in r.headers['location']
            r=app.transferir_solicitacao_empresa(sid,bid,'',db,a,[f'{lid}:{qid}'])
            assert 'repasse_validado=1' in r.headers['location'],r.headers['location']
            assert db.get(Solicitacao,sid).transferencia_copia_id==cid
            assert disponibilidade(db,a,dia)['Jukebox Básico']==i
            assert disponibilidade(db,b,dia)['Jukebox Residencial']==2-i
            r=app.transferir_solicitacao_empresa(sid,bid,'',db,a)
            assert 'repasse_validado=1' in r.headers['location'],r.headers['location']
