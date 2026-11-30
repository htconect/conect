"""Contagem comercial independente de sinal, estoque e valor do contrato."""
from sqlalchemy import select, func, case, or_, and_
from models import Solicitacao, ReservaItem, ProdutoServico, ComboProdutoPrincipal, ProdutoServicoRecurso, ItemProdutoServicoEstoque, SolicitacaoOpcional


def expressao_equipamentos():
    s = Solicitacao.__table__
    r = ReservaItem.__table__
    p = ProdutoServico.__table__
    c = ComboProdutoPrincipal.__table__
    v = ProdutoServicoRecurso.__table__
    e = ItemProdutoServicoEstoque.__table__
    o = SolicitacaoOpcional.__table__
    nome = func.lower(e.c.nome)
    auto = and_(nome.like('%jbl%'), *[~nome.like('%'+x+'%') for x in ('cabo','microfone','pedestal','fonte','carregador','suporte','bolsa','capa')])
    equipamento = func.coalesce(e.c.conta_como_equipamento, auto)
    def unidades(pid, correlatos):
        principais = select(func.sum(c.c.quantidade_por_combo)).where(c.c.combo_id == p.c.id, c.c.empresa_id == p.c.empresa_id).correlate(p).scalar_subquery()
        recursos = v.join(e, e.c.id == v.c.item_estoque_id)
        filtro = (v.c.produto_id == p.c.id, v.c.empresa_id == p.c.empresa_id, e.c.empresa_id == p.c.empresa_id)
        extras = select(func.coalesce(func.sum(v.c.quantidade_por_unidade), 0)).select_from(recursos).where(*filtro, e.c.tipo != 'principal', equipamento).correlate(p).scalar_subquery()
        legados = select(func.sum(v.c.quantidade_por_unidade)).select_from(recursos).where(*filtro, e.c.tipo == 'principal').correlate(p).scalar_subquery()
        base_combo = func.coalesce(principais, case((p.c.produto_principal_id.isnot(None), 1), else_=func.coalesce(legados, 1)))
        qtd = case((p.c.eh_combo == True, base_combo + extras), (p.c.tipo_cadastro == 'opcional', case((extras > 0, extras), else_=1)), else_=1 + extras)
        return func.coalesce(select(qtd).where(p.c.id == pid, p.c.empresa_id == s.c.empresa_id).correlate(s, *correlatos).scalar_subquery(), 1)
    linhas = select(func.sum(case((r.c.quantidade > 0, r.c.quantidade), else_=1) * unidades(r.c.produto_id, (r,)))).where(r.c.solicitacao_id == s.c.id, r.c.empresa_id == s.c.empresa_id).correlate(s).scalar_subquery()
    adicionais = select(func.coalesce(func.sum(o.c.quantidade), 0)).select_from(o.join(e,e.c.id == o.c.item_estoque_id)).where(o.c.solicitacao_id == s.c.id, o.c.empresa_id == s.c.empresa_id, e.c.empresa_id == s.c.empresa_id, e.c.tipo != 'principal', equipamento).correlate(s).scalar_subquery()
    return func.coalesce(linhas, case((s.c.produto_id.isnot(None), unidades(s.c.produto_id, ())), else_=0)) + adicionais


def mapa_equipamentos(db, itens):
    ids = {i.id for i in itens if i is not None and i.id is not None}
    resultado = {}
    ids = list(ids)
    for inicio in range(0, len(ids), 500):
        resultado.update({i: int(q or 0) for i, q in db.query(Solicitacao.id, expressao_equipamentos()).filter(Solicitacao.id.in_(ids[inicio:inicio+500])).all()})
    return resultado


def total_equipamentos(itens, mapa):
    return sum(mapa.get(i.id, 0) for i in itens if i is not None)


def humiat_gratis_expr():
    return func.coalesce(Solicitacao.humiat_gratis_usados, case((Solicitacao.humiat_status == 'gratuito', Solicitacao.humiat_custo), else_=0))


def humiat_pago_expr():
    return case((Solicitacao.humiat_status.in_(['debitado', 'pendente_saldo']), Solicitacao.humiat_custo), else_=0)


def humiat_gratis_registro(item):
    return max(0, int(item.humiat_gratis_usados if item.humiat_gratis_usados is not None else (item.humiat_custo if item.humiat_status == 'gratuito' else 0) or 0))
