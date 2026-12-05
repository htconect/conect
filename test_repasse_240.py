from datetime import date, timedelta
from types import SimpleNamespace
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from database import Base
from models import Empresa, Cliente, ProdutoServico, Solicitacao
from test_combos_multiplos_principais_222 import reservar
import app


def test_agenda_dia_mes_repasse_cancelado_e_legado(monkeypatch):
    engine = create_engine('sqlite:///:memory:'); Base.metadata.create_all(engine)
    dia = date.today()+timedelta(days=3)
    monkeypatch.setattr(app.templates, 'TemplateResponse', lambda name, context: context)
    with Session(engine, autoflush=False) as db:
        a=Empresa(nome='Karaoke RJ',slug='krj'); b=Empresa(nome='Vivioke',slug='vivi'); db.add_all([a,b]); db.flush()
        c=Cliente(empresa_id=a.id,nome='Cliente',identificador='cli')
        p=ProdutoServico(empresa_id=a.id,nome='Jukebox Básico',quantidade_disponivel=10,ativo=True,vitrine_ativo=True)
        q=ProdutoServico(empresa_id=b.id,nome='Jukebox Básico',quantidade_disponivel=10,ativo=True,vitrine_ativo=True)
        db.add_all([c,p,q]); db.flush()
        origens=[reservar(db,a,c,p,dia) for _ in range(2)]
        normal=reservar(db,a,c,p,dia); cancelado=reservar(db,a,c,p,dia); cancelado.status='cancelada'; db.commit()
        for o in origens:
            r=app.transferir_solicitacao_empresa(o.id,b.id,'',db,a)
            assert 'repasse_validado=1' in r.headers['location'], r.headers['location']
        def lista(emp, agenda=True, canc=False):
            params={'ativos':'1'}
            if agenda: params['locacao']='1'
            if canc: params['cancelados']='1'
            return app.solicitacoes(SimpleNamespace(query_params=params),data_inicial=dia.isoformat(),data_final=dia.isoformat(),db=db,empresa=emp)
        assert [i.id for i in lista(a)['itens']]==[normal.id]
        assert {i.id for i in lista(b)['itens']}=={o.transferencia_copia_id for o in origens}
        assert lista(a, canc=True)['total_equipamentos']==1
        assert lista(a,canc=True)['resumo_dias'][dia]['contratos']==1
        assert lista(b)['total_equipamentos']==2
        assert lista(a,agenda=False)['total_equipamentos']==3
        assert app._agenda_resumo_mensal(db,a,dia,dia)[1]==1
        assert app._agenda_resumo_mensal(db,b,dia,dia)[1]==2
        copia=db.get(Solicitacao,origens[0].transferencia_copia_id)
        copia.humiat_status='transferencia_interna'; db.commit()
        assert lista(a)['total_equipamentos']==2
        assert lista(b)['total_equipamentos']==1
        assert not app.contrato_aprovado_para_operacao(copia)
        assert app._google_calendar_sincronizar_solicitacao_manual(db,b,copia)=='ignorado'
        assert app._google_calendar_sincronizar_solicitacao_manual(db,a,origens[1])=='ignorado'
