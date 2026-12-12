from datetime import date, datetime, time, timedelta
from sqlalchemy import create_engine, func
from sqlalchemy.orm import Session
from database import Base
from models import Empresa, Cliente, ProdutoServico, ComboProdutoPrincipal, ItemProdutoServicoEstoque, ProdutoServicoRecurso, Solicitacao, ReservaItem, SolicitacaoOpcional, HumiatMovimento, Agenda
from contagem_equipamentos import expressao_equipamentos, mapa_equipamentos, humiat_gratis_registro
import app


def preparar(db):
    empresa = Empresa(nome='Teste', slug='teste231', humiat_gratis_mes=4, humiat_saldo=20)
    db.add(empresa); db.flush()
    cliente = Cliente(empresa_id=empresa.id, nome='Cliente', identificador='teste'); db.add(cliente)
    p = ProdutoServico(empresa_id=empresa.id, nome='Portátil')
    c = ProdutoServico(empresa_id=empresa.id, nome='Portátil PRO', eh_combo=True)
    j = ItemProdutoServicoEstoque(empresa_id=empresa.id, nome='Caixa JBL', tipo='acessorio')
    m = ItemProdutoServicoEstoque(empresa_id=empresa.id, nome='Microfone JBL', tipo='acessorio')
    db.add_all([p,c,j,m]); db.flush()
    db.add_all([ComboProdutoPrincipal(empresa_id=empresa.id, combo_id=c.id, produto_principal_id=p.id, quantidade_por_combo=1),ProdutoServicoRecurso(empresa_id=empresa.id, produto_id=c.id, item_estoque_id=j.id, quantidade_por_unidade=2),ProdutoServicoRecurso(empresa_id=empresa.id, produto_id=c.id, item_estoque_id=m.id, quantidade_por_unidade=2)]);db.flush()
    return empresa, cliente, p, c, j


def pedido(db, e, cl, p, qtd=1, legado=False, **kw):
    dados=dict(empresa_id=e.id,cliente_id=cl.id,produto_id=p.id,data_evento=date(2026,11,30),hora_inicio=time(18),status='aceito',valor=100,aceite_em=datetime(2026,11,30,12))
    dados.update(kw); item=Solicitacao(**dados);db.add(item);db.flush()
    if not legado:
        db.add(ReservaItem(empresa_id=e.id,solicitacao_id=item.id,produto_id=p.id,nome=p.nome,quantidade=qtd));db.flush()
    return item


def test_dez_contratos_quinze_equipamentos_e_valor():
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine)
    with Session(engine,autoflush=False) as db:
        e,cl,p,c,j=preparar(db)
        itens=[pedido(db,e,cl,p) for _ in range(7)] + [pedido(db,e,cl,c,3), pedido(db,e,cl,c,2), pedido(db,e,cl,p,3)]
        mapa=mapa_equipamentos(db,itens)
        assert len(mapa)==10 and sum(mapa.values())==15
        assert db.query(func.sum(expressao_equipamentos()),func.sum(Solicitacao.valor)).filter(Solicitacao.empresa_id==e.id).one()==(15,1000)
        resumo,total=app._agenda_resumo_mensal(db,e,date(2026,11,1),date(2026,11,30))
        assert total==15 and resumo['2026-11-30']['contratos']==10 and resumo['2026-11-30']['equipamentos']==15
        _,_,_,total_fin=app._relatorio_financeiro_mensal(db,e.id,'2026-11')
        assert total_fin['quantidade']==15 and total_fin['contratos']==10 and total_fin['valor_total']==1000
        assert app._dados_evolucao_financeira(db,e.id,[2026])[2026][11]['quantidade']==15
    engine.dispose()


def test_combo_legado_quantidade_opcional_e_multidia():
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine)
    with Session(engine,autoflush=False) as db:
        e,cl,p,c,j=preparar(db)
        a=pedido(db,e,cl,c,2,retirada_obrigatoria=True,retirada_data=date(2026,12,2))
        b=pedido(db,e,cl,c,legado=True)
        db.add(SolicitacaoOpcional(empresa_id=e.id,solicitacao_id=b.id,item_estoque_id=j.id,nome='JBL adicional',quantidade=1));db.flush()
        assert mapa_equipamentos(db,[a,b])=={a.id:2,b.id:1}
        resumo=app._resumo_diario_equipamentos([a],{a.id:2},date(2026,11,30),date(2026,12,2))
        assert list(resumo)==[date(2026,11,30),date(2026,12,1)] and resumo[date(2026,12,1)]['equipamentos']==2
        j.conta_como_equipamento=False;db.flush()
        assert mapa_equipamentos(db,[a,b])=={a.id:2,b.id:1}
    engine.dispose()


def test_humiat_novo_aceite_fracao_gratis_sem_retroativo(monkeypatch):
    monkeypatch.setattr(app,'_sincronizar_cliente_aluguel_organiza',lambda *args:None)
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine)
    with Session(engine,autoflush=False) as db:
        e,cl,p,c,j=preparar(db)
        antigo=pedido(db,e,cl,c,humiat_processado=True,humiat_competencia='2026-11',humiat_status='gratuito',humiat_custo=1)
        isento=pedido(db,e,cl,c,humiat_gratis_usados=-1)
        novo=pedido(db,e,cl,c,6)
        app._processar_humiat_aceite(db,e,antigo);app._processar_humiat_aceite(db,e,isento)
        app._processar_humiat_aceite(db,e,novo);db.flush()
        assert antigo.humiat_custo==1 and isento.humiat_processado is False
        assert novo.humiat_gratis_usados==3 and novo.humiat_custo==3 and e.humiat_saldo==17
        assert humiat_gratis_registro(antigo)==1
        app._processar_humiat_aceite(db,e,novo);db.flush()
        assert e.humiat_saldo==17 and db.query(HumiatMovimento).count()==1
        e.humiat_saldo=1;db.flush()
        pendente=pedido(db,e,cl,c,3)
        app._processar_humiat_aceite(db,e,pendente);db.flush()
        assert pendente.humiat_status=='pendente_saldo' and pendente.humiat_custo==3 and e.humiat_saldo==1
        e.humiat_saldo=5;db.flush();assert app._quitar_humiats_pendentes(db,e)==1;db.flush()
        assert e.humiat_saldo==2 and pendente.humiat_status=='debitado'
    engine.dispose()


def test_contrato_portatil_jbl_mais_just_dance():
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine)
    with Session(engine,autoflush=False) as db:
        e,cl,p,c,j=preparar(db)
        p.nome='The Voice Portátil JBL'
        dance=ProdutoServico(empresa_id=e.id,nome='Just Dance');db.add(dance);db.flush()
        db.add_all([ProdutoServicoRecurso(empresa_id=e.id,produto_id=p.id,item_estoque_id=j.id,quantidade_por_unidade=1),ProdutoServicoRecurso(empresa_id=e.id,produto_id=dance.id,item_estoque_id=j.id,quantidade_por_unidade=1)])
        a=pedido(db,e,cl,p)
        db.add(ReservaItem(empresa_id=e.id,solicitacao_id=a.id,produto_id=dance.id,nome=dance.nome,quantidade=1));db.flush()
        assert mapa_equipamentos(db,[a])=={a.id:2}
    engine.dispose()
