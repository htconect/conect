from datetime import date, timedelta, time
from urllib.parse import unquote
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from database import Base
from models import Empresa, Cliente, ProdutoServico, Agenda
from test_combos_multiplos_principais_222 import reservar, disponibilidade
import app

@pytest.mark.parametrize('status,etapa,confirmar,permitir', [
    ('pendente','entrega',False,True),
    ('a_caminho','entrega',False,False),
    ('a_caminho','entrega',True,True),
    ('concluido','entrega',True,False),
    ('concluido','retirada',True,False),
    ('a_caminho','retirada',True,False),
])
def test_repasse_status_operacao(status,etapa,confirmar,permitir):
    engine=create_engine('sqlite:///:memory:'); Base.metadata.create_all(engine)
    dia=date.today()+timedelta(days=1)
    with Session(engine,autoflush=False) as db:
        a=Empresa(nome='Karaoke RJ',slug='krj'); b=Empresa(nome='Vivioke',slug='vivi')
        db.add_all([a,b]);db.flush()
        c=Cliente(empresa_id=a.id,nome='Cliente',identificador='cli')
        p=ProdutoServico(empresa_id=a.id,nome='Jukebox Básico',quantidade_disponivel=1,ativo=True,vitrine_ativo=True)
        q=ProdutoServico(empresa_id=b.id,nome='Jukebox Básico',quantidade_disponivel=1,ativo=True,vitrine_ativo=True)
        db.add_all([c,p,q]);db.flush(); sol=reservar(db,a,c,p,dia)
        agenda=Agenda(empresa_id=a.id,solicitacao_id=sol.id,data=dia,hora_inicio=time(10),titulo='Jukebox',tipo_evento=etapa,status_operacional=status,roteirizado=True,previsao_entrega='10:00')
        db.add(agenda);db.commit()
        r=app.transferir_solicitacao_empresa(sol.id,b.id,'',db,a,[],confirmar)
        local=unquote(r.headers['location'])
        assert ('repasse_validado=1' in local)==permitir,local
        assert disponibilidade(db,a,dia)['Jukebox Básico']==int(permitir)
        assert disponibilidade(db,b,dia)['Jukebox Básico']==int(not permitir)
        if not permitir:
            assert 'Karaoke RJ' in local
            assert f'#{sol.id}' in local
            assert db.get(Agenda,agenda.id).status_operacional==status
