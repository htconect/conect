"""Contagem comercial independente de sinal, estoque e valor do contrato."""
from sqlalchemy import select, func, case
from models import Solicitacao, ReservaItem


def expressao_equipamentos():
    s = Solicitacao.__table__
    r = ReservaItem.__table__
    # A unidade comercial é a linha do contrato, não o recurso físico de estoque.
    linhas = select(func.sum(case((r.c.quantidade > 0, r.c.quantidade), else_=1))).where(r.c.solicitacao_id == s.c.id, r.c.empresa_id == s.c.empresa_id).correlate(s).scalar_subquery()
    return func.coalesce(linhas, case((s.c.produto_id.isnot(None), 1), else_=0))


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
