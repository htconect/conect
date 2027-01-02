import secrets
from datetime import time
from sqlalchemy import (
    Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, LargeBinary, Numeric, String, Text, Time,
    UniqueConstraint, func, false
)
from sqlalchemy.orm import relationship
from database import Base


class Empresa(Base):
    __tablename__ = "empresas"

    id = Column(Integer, primary_key=True)
    nome = Column(String(120), nullable=False)
    slug = Column(String(80), nullable=False, unique=True, index=True)
    identificador_principal = Column(String(20), nullable=False, default="telefone")  # telefone, cpf, cnpj
    ativa = Column(Boolean, default=True)
    usuario_admin = Column(String(80), nullable=True, unique=True, index=True)
    senha_admin = Column(String(120), nullable=True)
    criado_em = Column(DateTime, server_default=func.now())
    pix_copia_cola = Column(Text, nullable=True)
    pix_nome_recebedor = Column(String(160), nullable=True)
    pix_banco = Column(String(120), nullable=True)
    whatsapp_retorno = Column(String(30), nullable=True)
    pre_contrato_token = Column(String(64), nullable=True, index=True)
    pre_contrato_responsavel_nome = Column(String(120), nullable=True)
    pre_contrato_responsavel_telefone = Column(String(30), nullable=True)
    pre_contrato_responsavel_email = Column(String(160), nullable=True)
    vitrine_responsavel_token = Column(String(64), nullable=True)  # responsável padrão da vitrine
    vitrine_responsavel_configurado = Column(Boolean, default=False)  # escolhido explicitamente após atualização
    infinitepay_ativa = Column(Boolean, default=False)
    nfse_ativa = Column(Boolean, default=False)
    infinitepay_handle = Column(String(80), nullable=True)
    infinitepay_valor_sinal = Column(Float, default=0)
    exige_sinal = Column(Boolean, default=False)
    suporte_inicio = Column(String(5), nullable=True)
    suporte_fim = Column(String(5), nullable=True)
    mostrar_suporte_contrato = Column(Boolean, default=False)
    logo_url = Column(String(300), nullable=True)
    logo_original_url = Column(String(300), nullable=True)
    tema = Column(String(30), default="azul")
    # Identidade da experiência pública / vitrine do cliente.
    vitrine_ativa = Column(Boolean, default=False)
    vitrine_combos_periodo_json = Column(Text, nullable=True)
    vitrine_titulo = Column(String(160), nullable=True)
    vitrine_subtitulo = Column(String(240), nullable=True)
    vitrine_cor_primaria = Column(String(20), default="#6D4AFF")
    vitrine_cor_secundaria = Column(String(20), default="#EEF0FF")
    vitrine_fundo_url = Column(String(300), nullable=True)
    vitrine_fundo_original_url = Column(String(300), nullable=True)
    # Cadastro guiado da empresa e vitrine simplificada.
    cidade_atendimento = Column(String(120), nullable=True)
    vitrine_descricao = Column(String(500), nullable=True)
    vitrine_modelo = Column(String(30), default="moderno")
    vitrine_botao_texto = Column(String(60), default="Adicionar ao pedido")
    catalogo_musicas_url = Column(String(500), nullable=True)
    frete_tipo = Column(String(20), default="consultar")  # consultar, fixo, km
    frete_valor_fixo = Column(Float, default=0)
    frete_valor_km = Column(Float, default=0)
    frete_cep_origem = Column(String(20), nullable=True)
    # Endereço de partida completo (rua, número, município/UF), usado pela Routes API.
    frete_endereco_origem = Column(String(300), nullable=True)
    # Mantido para compatibilidade histórica; a regra atual cobra ida + volta (2x).
    frete_multiplicador_km = Column(Float, default=2)

    # Funcionalidades por empresa. Empresas novas começam enxutas e o ADM habilita
    # somente o que realmente fizer sentido para a operação.
    modulo_equipes_ativo = Column(Boolean, default=False)
    modulo_recursos_ativo = Column(Boolean, default=False)
    modulo_opcionais_ativo = Column(Boolean, default=False)
    modulo_cupons_ativo = Column(Boolean, default=False)
    financeiro_simplificado = Column(Boolean, nullable=False, default=False, server_default=false())
    utiliza_brinde = Column(Boolean, default=False, nullable=False)
    inteligencia_ativa = Column(Boolean, default=False)

    # Fluxo da vitrine: direto = cadastro da locação; aprovacao = oportunidade
    # anterior ao contrato, para a empresa decidir entre atender ou indicar no LokaFest.
    vitrine_fluxo = Column(String(20), default="direto")
    # Link reutilizável que força o fluxo direto da vitrine sem alterar a regra pública.
    vitrine_link_direto_token = Column(String(64), nullable=True, index=True)
    lokafest_ativo = Column(Boolean, default=False)
    lokafest_url = Column(String(300), nullable=True)

    # Horários e retirada. A duração padrão pertence à empresa; itens apenas
    # podem acrescentar tempo sobre a regra da empresa/tipo de evento.
    duracao_padrao_minutos = Column(Integer, default=240)
    retirada_cortesia_proximo_dia = Column(Boolean, default=False)
    retirada_hora_maxima = Column(String(5), default="22:00")
    hora_extra_primeira_valor = Column(Float, default=100)
    hora_extra_demais_valor = Column(Float, default=50)

    # Metadados compartilhados pelo ecossistema Humiat. O slug local do Connect
    # continua em ``slug``; ``humiat_slug`` preserva o identificador global quando
    # Humiat ID enviar um alias diferente.
    humiat_slug = Column(String(80), nullable=True, index=True)
    humiat_sistemas_json = Column(Text, nullable=True)
    origem_cadastro = Column(String(30), default="manual")
    mensagem_reserva = Column(Text, nullable=True)
    mensagem_aceite = Column(Text, nullable=True)
    mensagem_pagamento = Column(Text, nullable=True)
    mensagem_confirmacao = Column(Text, nullable=True)
    mensagem_preparacao = Column(Text, nullable=True)
    mensagem_a_caminho = Column(Text, nullable=True)
    mensagem_localizacao = Column(Text, nullable=True)
    mensagem_hora_fim = Column(Text, nullable=True)
    mostrar_mensagem_hora_fim = Column(Boolean, default=True)
    logo_idb_url = Column(String(300), nullable=True)
    # Carteira Humiat da empresa. A franquia mensal reinicia por competência; o saldo não vence.
    humiat_saldo = Column(Integer, nullable=False, default=0)
    humiat_gratis_mes = Column(Integer, nullable=False, default=4)
    humiat_custo_contrato = Column(Integer, nullable=False, default=1)

    # Google Agenda: configuração e autorização são isoladas por empresa.
    google_calendar_ativo = Column(Boolean, default=False)
    google_calendar_contratos = Column(Boolean, default=True)
    google_calendar_operacao = Column(Boolean, default=True)
    google_calendar_id = Column(String(255), default="primary")
    google_calendar_reminder_1 = Column(Integer, default=1440)
    google_calendar_reminder_2 = Column(Integer, default=120)
    google_calendar_duracao_operacao_min = Column(Integer, default=30)
    google_calendar_access_token = Column(Text, nullable=True)
    google_calendar_refresh_token = Column(Text, nullable=True)
    google_calendar_token_expires_at = Column(DateTime, nullable=True)
    google_calendar_email = Column(String(160), nullable=True)

    clientes = relationship("Cliente", back_populates="empresa")
    produtos = relationship("ProdutoServico", back_populates="empresa")
    contratos = relationship("Contrato", back_populates="empresa")



class UsuarioEmpresa(Base):
    __tablename__ = "usuarios_empresa"
    __table_args__ = (UniqueConstraint("empresa_id", "usuario", name="uq_usuario_empresa"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    nome = Column(String(120), nullable=False)
    usuario = Column(String(80), nullable=False, index=True)
    telefone = Column(String(30), nullable=True)
    email = Column(String(160), nullable=True)
    # Identidade central. O mesmo Humiat ID pode existir em empresas diferentes,
    # por isso o vínculo não é único globalmente no Connect.
    humiat_user_id = Column(Integer, nullable=True, index=True)
    pre_contrato_token = Column(String(64), nullable=True, index=True)
    senha = Column(String(120), nullable=False)
    ativo = Column(Boolean, default=True)
    # Acessos por área de trabalho. O administrador principal da empresa ignora estas marcações.
    acesso_agenda = Column(Boolean, default=False)
    acesso_operacao = Column(Boolean, default=False)
    acesso_buscar_cliente = Column(Boolean, default=False)
    acesso_financeiro = Column(Boolean, default=False)
    acesso_cadastros = Column(Boolean, default=False)
    acesso_relatorios = Column(Boolean, default=False)
    # Permite visualizar cards ainda sem equipe/roteirização na Operação.
    acesso_nao_roteirizados = Column(Boolean, default=False)
    criado_em = Column(DateTime, server_default=func.now())

    empresa = relationship("Empresa")
    equipes = relationship("Equipe", secondary="usuarios_equipes", back_populates="usuarios")


class Equipe(Base):
    __tablename__ = "equipes"
    __table_args__ = (UniqueConstraint("empresa_id", "nome", name="uq_equipe_empresa_nome"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    nome = Column(String(80), nullable=False)
    ordem = Column(Integer, nullable=False, default=0)
    ativa = Column(Boolean, default=True)
    criado_em = Column(DateTime, server_default=func.now())

    empresa = relationship("Empresa")
    usuarios = relationship("UsuarioEmpresa", secondary="usuarios_equipes", back_populates="equipes")


class UsuarioEquipe(Base):
    __tablename__ = "usuarios_equipes"
    __table_args__ = (UniqueConstraint("usuario_id", "equipe_id", name="uq_usuario_equipe"),)

    id = Column(Integer, primary_key=True)
    usuario_id = Column(Integer, ForeignKey("usuarios_empresa.id"), nullable=False, index=True)
    equipe_id = Column(Integer, ForeignKey("equipes.id"), nullable=False, index=True)


class CampoGlobal(Base):
    __tablename__ = "campos_globais"

    id = Column(Integer, primary_key=True)
    chave = Column(String(80), nullable=False, unique=True)
    rotulo = Column(String(120), nullable=False)
    tipo = Column(String(30), nullable=False, default="texto")  # texto, data, hora, email, telefone
    ativo = Column(Boolean, default=True)


class CampoEmpresa(Base):
    __tablename__ = "campos_empresa"
    __table_args__ = (UniqueConstraint("empresa_id", "campo_id", name="uq_empresa_campo"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    campo_id = Column(Integer, ForeignKey("campos_globais.id"), nullable=False)
    obrigatorio = Column(Boolean, default=False)
    visivel = Column(Boolean, default=True)
    ordem = Column(Integer, default=0)

    empresa = relationship("Empresa")
    campo = relationship("CampoGlobal")


class Cliente(Base):
    __tablename__ = "clientes"
    __table_args__ = (UniqueConstraint("empresa_id", "identificador", name="uq_cliente_empresa_identificador"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    identificador = Column(String(60), nullable=False, index=True)
    telefone = Column(String(30))
    cpf = Column(String(20))
    cnpj = Column(String(25))
    nome = Column(String(160))
    data_nascimento = Column(Date, nullable=True)
    email = Column(String(160))
    endereco = Column(String(200))
    numero = Column(String(30))
    complemento = Column(String(120))
    bairro = Column(String(120))
    cidade = Column(String(120))
    estado = Column(String(40))
    cep = Column(String(20))
    observacoes = Column(Text)
    como_conheceu = Column(String(40), nullable=True, index=True)
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())
    criado_em = Column(DateTime, server_default=func.now())

    empresa = relationship("Empresa", back_populates="clientes")
    solicitacoes = relationship("Solicitacao", back_populates="cliente")
    equipamentos = relationship("EquipamentoCliente", back_populates="cliente")
    enderecos = relationship("EnderecoCliente", back_populates="cliente", cascade="all, delete-orphan")


class EnderecoCliente(Base):
    __tablename__ = "enderecos_clientes"
    __table_args__ = (
        UniqueConstraint(
            "empresa_id", "cliente_id", "endereco", "numero", "complemento", "bairro", "cidade", "estado", "cep",
            name="uq_endereco_cliente_completo"
        ),
    )

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False, index=True)
    apelido = Column(String(120))
    endereco = Column(String(200), nullable=False)
    numero = Column(String(30))
    complemento = Column(String(120))
    bairro = Column(String(120))
    cidade = Column(String(120))
    estado = Column(String(40))
    cep = Column(String(20))
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, server_default=func.now())
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())

    cliente = relationship("Cliente", back_populates="enderecos")


class EquipamentoCliente(Base):
    __tablename__ = "equipamentos_clientes"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    nome = Column(String(140), nullable=False)
    marca = Column(String(100))
    modelo = Column(String(100))
    numero_serie = Column(String(120))
    observacoes = Column(Text)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, server_default=func.now())

    cliente = relationship("Cliente", back_populates="equipamentos")


class Contrato(Base):
    __tablename__ = "contratos"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    nome = Column(String(140), nullable=False)
    descricao = Column(Text)
    clausulas = Column(Text, nullable=False)
    ativo = Column(Boolean, default=True)

    empresa = relationship("Empresa", back_populates="contratos")


class Cupom(Base):
    __tablename__ = "cupons"
    __table_args__ = (UniqueConstraint("empresa_id", "codigo", name="uq_cupom_empresa_codigo"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    codigo = Column(String(60), nullable=False, index=True)
    descricao = Column(String(240), nullable=True)
    percentual = Column(Float, nullable=False, default=0)
    valido_ate = Column(Date, nullable=True)
    ativo = Column(Boolean, nullable=False, default=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    empresa = relationship("Empresa")



class VitrineCategoria(Base):
    __tablename__ = "vitrine_categorias"
    __table_args__ = (UniqueConstraint("empresa_id", "nome", name="uq_vitrine_categoria_empresa_nome"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    nome = Column(String(80), nullable=False)
    ordem = Column(Integer, nullable=False, default=0)
    ativa = Column(Boolean, nullable=False, default=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    empresa = relationship("Empresa")


class VitrineCompartilhamento(Base):
    """Link curto das escolhas da vitrine; nunca armazena cadastro pessoal."""
    __tablename__ = "vitrine_compartilhamentos"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    codigo = Column(String(24), unique=True, index=True, nullable=False)
    pedido_json = Column(Text, nullable=False)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)


class VitrineOportunidade(Base):
    """Pedido da vitrine antes de virar contrato/reserva.

    Esta entidade não ocupa estoque, não aparece em Contratos/Operação e não cria
    Cliente. Ela existe apenas para a empresa decidir entre atender ou indicar
    pelo LokaFest.
    """
    __tablename__ = "vitrine_oportunidades"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    public_token = Column(String(64), nullable=False, unique=True, index=True, default=lambda: secrets.token_urlsafe(24))
    data_evento = Column(Date, nullable=False, index=True)
    tipo_evento = Column(String(30), nullable=False, default="residencial")
    whatsapp = Column(String(30), nullable=False)
    pedido_json = Column(Text, nullable=False)
    autoriza_parceiros = Column(Boolean, nullable=False, default=False)
    status = Column(String(20), nullable=False, default="pendente", index=True)  # pendente, convertida, indicada, cancelada
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=True, index=True)
    indicado_em = Column(DateTime, nullable=True)
    convertido_em = Column(DateTime, nullable=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    empresa = relationship("Empresa")
    solicitacao = relationship("Solicitacao", foreign_keys=[solicitacao_id])


class ProdutoServico(Base):
    __tablename__ = "produtos_servicos"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    contrato_id = Column(Integer, ForeignKey("contratos.id"))
    nome = Column(String(140), nullable=False)
    descricao = Column(Text)
    tipo_locacao = Column(String(50), default="livre")  # livre ou horas_fixas
    horas_fixas = Column(Integer, nullable=True)
    quantidade_disponivel = Column(Integer, default=1)
    eh_combo = Column(Boolean, nullable=False, default=False)
    # principal: estoque próprio; combo: produtos vinculados; opcional: recurso existente.
    tipo_cadastro = Column(String(20), nullable=False, default="principal", server_default="principal")
    # Combo consome um ProdutoServico principal existente; não possui estoque próprio.
    produto_principal_id = Column(Integer, ForeignKey("produtos_servicos.id", ondelete="SET NULL"), nullable=True, index=True)
    valor_base = Column(Float, default=0)
    duracao_minutos = Column(Integer, default=240)
    prazo_retirada_dias = Column(Integer, default=1)
    carga_pontos = Column(Integer, nullable=False, default=1)
    volume_logistico = Column(Integer, nullable=False, default=1)
    permite_interno = Column(Boolean, nullable=False, default=True)
    permite_mala = Column(Boolean, nullable=False, default=True)
    permite_teto = Column(Boolean, nullable=False, default=False)
    ativo = Column(Boolean, default=True)
    # Campos exclusivos da vitrine pública. Mantêm a operação interna separada da apresentação ao cliente.
    vitrine_ativo = Column(Boolean, default=True)
    vitrine_resumo = Column(String(240), nullable=True)
    vitrine_categoria = Column(String(80), nullable=True)
    vitrine_ordem = Column(Integer, default=0)
    preco_por_tipo_evento = Column(Boolean, default=False)
    utiliza_opcionais = Column(Boolean, default=False)

    empresa = relationship("Empresa", back_populates="produtos")
    contrato = relationship("Contrato")
    fotos = relationship("ProdutoFoto", back_populates="produto", cascade="all, delete-orphan", order_by="ProdutoFoto.ordem, ProdutoFoto.id")
    opcionais = relationship("ProdutoOpcional", back_populates="produto", cascade="all, delete-orphan", order_by="ProdutoOpcional.ordem, ProdutoOpcional.id")


class ComboProdutoPrincipal(Base):
    """Produtos principais usados por uma unidade do combo. Nunca é um estoque separado."""
    __tablename__ = "combo_produtos_principais"
    __table_args__ = (UniqueConstraint("combo_id", "produto_principal_id", name="uq_combo_produto_principal"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    combo_id = Column(Integer, ForeignKey("produtos_servicos.id", ondelete="CASCADE"), nullable=False, index=True)
    produto_principal_id = Column(Integer, ForeignKey("produtos_servicos.id", ondelete="RESTRICT"), nullable=False, index=True)
    quantidade_por_combo = Column(Integer, nullable=False, default=1)



class ProdutoOpcional(Base):
    __tablename__ = "produto_opcionais"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    produto_id = Column(Integer, ForeignKey("produtos_servicos.id", ondelete="CASCADE"), nullable=False, index=True)
    nome = Column(String(140), nullable=False)
    quantidade = Column(Integer, nullable=False, default=1)
    valor = Column(Float, nullable=False, default=0)
    ativo = Column(Boolean, nullable=False, default=True)
    ordem = Column(Integer, nullable=False, default=0)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    produto = relationship("ProdutoServico", back_populates="opcionais")


class OpcionalEmpresa(Base):
    __tablename__ = "opcionais_empresa"
    __table_args__ = (UniqueConstraint("empresa_id", "nome", name="uq_opcional_empresa_nome"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    nome = Column(String(140), nullable=False)
    quantidade = Column(Integer, nullable=False, default=1)
    valor = Column(Float, nullable=False, default=0)
    foto_url = Column(String(500), nullable=True)
    # Vínculo comercial -> estoque. O opcional continua existindo mesmo sem estoque;
    # quando a empresa controla recursos, esta unidade extra também consome o item vinculado.
    item_estoque_id = Column(Integer, ForeignKey("itens_produto_servico_estoque.id", ondelete="SET NULL"), nullable=True, index=True)
    ativo = Column(Boolean, nullable=False, default=True)
    ordem = Column(Integer, nullable=False, default=0)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    empresa = relationship("Empresa")
    item_estoque = relationship("ItemProdutoServicoEstoque")


class ProdutoOpcionalExclusao(Base):
    __tablename__ = "produto_opcionais_exclusoes"
    __table_args__ = (UniqueConstraint("produto_id", "opcional_id", name="uq_produto_opcional_exclusao"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    produto_id = Column(Integer, ForeignKey("produtos_servicos.id", ondelete="CASCADE"), nullable=False, index=True)
    opcional_id = Column(Integer, ForeignKey("opcionais_empresa.id", ondelete="CASCADE"), nullable=False, index=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    opcional = relationship("OpcionalEmpresa")


class TipoEventoEmpresa(Base):
    __tablename__ = "tipos_evento_empresa"
    __table_args__ = (UniqueConstraint("empresa_id", "nome", name="uq_tipo_evento_empresa_nome"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    nome = Column(String(100), nullable=False)
    descricao = Column(String(240), nullable=True)
    duracao_minutos = Column(Integer, nullable=True)
    ordem = Column(Integer, nullable=False, default=0)
    ativo = Column(Boolean, nullable=False, default=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    empresa = relationship("Empresa")


class ProdutoPrecoEvento(Base):
    __tablename__ = "produto_precos_evento"
    __table_args__ = (UniqueConstraint("produto_id", "tipo_evento_id", name="uq_produto_preco_evento"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    produto_id = Column(Integer, ForeignKey("produtos_servicos.id", ondelete="CASCADE"), nullable=False, index=True)
    tipo_evento_id = Column(Integer, ForeignKey("tipos_evento_empresa.id", ondelete="CASCADE"), nullable=False, index=True)
    modo = Column(String(20), nullable=False, default="normal")  # normal, especifico, consulta
    valor = Column(Float, nullable=True)
    horas_modo = Column(String(20), nullable=False, default="padrao")  # padrao, adicionar
    horas_adicionais = Column(Integer, nullable=False, default=0)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    empresa = relationship("Empresa")
    produto = relationship("ProdutoServico")
    tipo_evento = relationship("TipoEventoEmpresa")


class ProdutoFoto(Base):
    __tablename__ = "produto_fotos"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    produto_id = Column(Integer, ForeignKey("produtos_servicos.id", ondelete="CASCADE"), nullable=False, index=True)
    arquivo_url = Column(String(300), nullable=False)
    original_url = Column(String(300), nullable=True)
    miniatura_url = Column(String(300), nullable=True)
    ordem = Column(Integer, nullable=False, default=0)
    capa = Column(Boolean, nullable=False, default=False)
    criado_em = Column(DateTime, server_default=func.now())

    empresa = relationship("Empresa")
    produto = relationship("ProdutoServico", back_populates="fotos")


class MidiaImagem(Base):
    __tablename__ = "midias_imagens"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    contexto = Column(String(40), nullable=False, index=True)
    entidade_tipo = Column(String(40), nullable=True, index=True)
    entidade_id = Column(Integer, nullable=True, index=True)
    mime_type = Column(String(40), nullable=False, default="image/webp")
    largura = Column(Integer, nullable=True)
    altura = Column(Integer, nullable=True)
    tamanho_bytes = Column(Integer, nullable=False, default=0)
    dados = Column(LargeBinary, nullable=False)
    criado_em = Column(DateTime, server_default=func.now())

    empresa = relationship("Empresa")


class ItemProdutoServicoEstoque(Base):
    __tablename__ = "itens_produto_servico_estoque"
    __table_args__ = (
        UniqueConstraint("empresa_id", "nome", name="uq_item_produto_servico_empresa_nome"),
        UniqueConstraint("empresa_id", "recurso_origem_id", name="uq_recurso_compartilhado_empresa"),
    )

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    # Se preenchido, a quantidade é uma autorização, não um novo estoque físico.
    recurso_origem_id = Column(Integer, ForeignKey("itens_produto_servico_estoque.id", ondelete="RESTRICT"), nullable=True, index=True)
    nome = Column(String(140), nullable=False)
    quantidade_estoque = Column(Integer, nullable=False, default=0)
    tipo = Column(String(20), nullable=False, default="acessorio")  # principal ou acessorio
    conta_como_equipamento = Column(Boolean, nullable=True)  # None: classificação automática JBL
    ativo = Column(Boolean, nullable=False, default=True)
    criado_em = Column(DateTime, server_default=func.now())


class ProdutoServicoRecurso(Base):
    __tablename__ = "produtos_servicos_recursos"
    __table_args__ = (UniqueConstraint("produto_id", "item_estoque_id", name="uq_produto_recurso_item"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    produto_id = Column(Integer, ForeignKey("produtos_servicos.id", ondelete="CASCADE"), nullable=False, index=True)
    item_estoque_id = Column(Integer, ForeignKey("itens_produto_servico_estoque.id", ondelete="CASCADE"), nullable=False, index=True)
    quantidade_por_unidade = Column(Integer, nullable=False, default=1)
    criado_em = Column(DateTime, server_default=func.now())


class SolicitacaoRecurso(Base):
    __tablename__ = "solicitacoes_recursos"
    __table_args__ = (UniqueConstraint("solicitacao_id", "item_estoque_id", name="uq_solicitacao_recurso_item"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id", ondelete="CASCADE"), nullable=False, index=True)
    item_estoque_id = Column(Integer, ForeignKey("itens_produto_servico_estoque.id", ondelete="CASCADE"), nullable=False, index=True)
    quantidade = Column(Integer, nullable=False, default=0)
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())


class SolicitacaoOpcional(Base):
    """Snapshot dos opcionais cobrados no contrato.

    É separado de ReservaItem porque opcional é composição comercial, enquanto recurso
    é consumo físico. ``item_estoque_id`` congela o vínculo opcional -> recurso no momento
    da inclusão para não alterar contratos antigos se o cadastro mudar depois.
    """
    __tablename__ = "solicitacoes_opcionais"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id", ondelete="CASCADE"), nullable=False, index=True)
    produto_id = Column(Integer, ForeignKey("produtos_servicos.id", ondelete="SET NULL"), nullable=True, index=True)
    opcional_id = Column(Integer, ForeignKey("opcionais_empresa.id", ondelete="SET NULL"), nullable=True, index=True)
    item_estoque_id = Column(Integer, ForeignKey("itens_produto_servico_estoque.id", ondelete="SET NULL"), nullable=True, index=True)
    nome = Column(String(140), nullable=False)
    quantidade = Column(Integer, nullable=False, default=1)
    valor_unitario = Column(Float, nullable=False, default=0)
    valor_total = Column(Float, nullable=False, default=0)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    opcional = relationship("OpcionalEmpresa")
    item_estoque = relationship("ItemProdutoServicoEstoque")


class HistoricoOpcionalContrato(Base):
    """Trilha auditável das mudanças feitas no catálogo pelo link do cliente."""
    __tablename__ = "historico_opcionais_contrato"
    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id", ondelete="CASCADE"), nullable=False, index=True)
    descricao = Column(String(500), nullable=False)
    valor_anterior = Column(Float, nullable=False)
    valor_novo = Column(Float, nullable=False)
    valor_pago = Column(Float, nullable=False, default=0)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)


class Solicitacao(Base):
    __tablename__ = "solicitacoes"

    id = Column(Integer, primary_key=True)
    # Token público imprevisível. IDs numéricos continuam apenas para uso interno.
    public_token = Column(String(64), nullable=True, unique=True, index=True, default=lambda: secrets.token_urlsafe(32))
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produtos_servicos.id"), nullable=True)
    contrato_id = Column(Integer, ForeignKey("contratos.id"), nullable=True)

    data_evento = Column(Date, nullable=False)
    hora_inicio = Column(Time, nullable=False)
    hora_fim = Column(Time, nullable=True)
    # Tipo comercial usado para resolver preço/duração: Residencial ou Empresa.
    # A duração base pertence à empresa; o item pode apenas acrescentar horas.
    tipo_evento_comercial = Column(String(30), nullable=True, default="residencial")
    retirada_obrigatoria = Column(Boolean, default=False)
    retirada_data = Column(Date, nullable=True)
    retirada_hora = Column(Time, nullable=True)
    bairro = Column(String(120))
    # Endereço do EVENTO pertence ao contrato/reserva. ``local`` é o logradouro
    # legado e continua sendo usado para compatibilidade; os demais campos
    # congelam o destino daquele contrato para não depender do cadastro do cliente.
    local = Column(String(200))
    local_numero = Column(String(30), nullable=True)
    local_complemento = Column(String(120), nullable=True)
    local_cidade = Column(String(120), nullable=True)
    local_estado = Column(String(40), nullable=True)
    local_cep = Column(String(20), nullable=True)
    local_nome = Column(String(160))
    local_responsavel_nome = Column(String(160))
    local_responsavel_telefone = Column(String(40))
    retirada_responsavel_nome = Column(String(160))
    retirada_responsavel_telefone = Column(String(40))
    acesso_local = Column(String(40))
    valor = Column(Float, default=0)
    # Composição comercial do contrato. ``valor`` permanece sendo o total líquido final
    # para compatibilidade com todo o Financeiro/InfinitePay já existente.
    valor_equipamentos = Column(Float, default=0)
    cupom_codigo = Column(String(60), nullable=True)
    cupom_percentual = Column(Float, default=0)
    # ``valor_desconto`` continua sendo o desconto total por compatibilidade.
    # Os dois campos abaixo preservam a origem para novos contratos sem reinterpretar o legado.
    valor_desconto = Column(Float, default=0)
    valor_desconto_cupom = Column(Float, default=0)
    valor_desconto_manual = Column(Float, default=0)
    # Desconto de quitação, separado de cupom e desconto comercial.
    valor_desconto_quitacao = Column(Float, nullable=False, default=0, server_default="0")
    valor_frete = Column(Float, default=0)
    # Snapshot da duração/horas extras do contrato. A duração base vem da empresa/tipo
    # de evento; cada item pode apenas acrescentar tempo à regra da empresa.
    duracao_contratada_minutos = Column(Integer, nullable=True)
    horas_adicionais = Column(Integer, nullable=False, default=0)
    valor_horas_adicionais = Column(Float, nullable=False, default=0)
    # Prorrogações do mesmo contrato: dias e adicional comercial acumulados.
    dias_prorrogados = Column(Integer, nullable=False, default=0, server_default="0")
    valor_prorrogacao = Column(Float, nullable=False, default=0, server_default="0")
    cortesia_retirada = Column(Boolean, nullable=False, default=False)
    campanha_organiza_id = Column(Integer, nullable=True, index=True)
    campanha_organiza_nome = Column(String(180), nullable=True)
    campanha_resultado = Column(Boolean, nullable=False, default=False, index=True)
    sinal = Column(Float, default=0)
    # Autorização individual: não representa recebimento nem desconto.
    sinal_dispensado_em = Column(DateTime, nullable=True)
    sinal_dispensado_por = Column(String(120), nullable=True)
    valor_pago = Column(Float, default=0)
    sinal_recebido = Column(Boolean, default=False)
    pagamento_confirmado_em = Column(DateTime, nullable=True)
    # Transferência operacional/financeira: o contrato continua pertencendo à empresa de origem,
    # mas pode ser marcado para execução/repasse a outra empresa.
    empresa_transferida_id = Column(Integer, ForeignKey("empresas.id"), nullable=True)
    valor_repasse = Column(Float, default=0)
    # Quando a empresa de destino também usa o Conect, o registro de destino
    # é uma cópia operacional vinculada ao contrato original.
    transferencia_origem_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=True, index=True)
    transferencia_copia_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=True, index=True)
    transferida_em = Column(DateTime, nullable=True)
    repasse_pago_em = Column(DateTime, nullable=True)
    repasse_pago_por = Column(String(120), nullable=True)
    observacoes = Column(Text)
    status = Column(String(30), default="pre_reserva")  # pre_reserva, aprovada, rejeitada, alteracao
    aceite_em = Column(DateTime, nullable=True)

    # Um único evento Google acompanha o contrato durante todo o ciclo.
    google_calendar_event_id = Column(String(255), nullable=True)
    google_calendar_calendario_id = Column(String(255), nullable=True)
    google_calendar_etapa = Column(String(20), nullable=True)
    google_calendar_assinatura = Column(String(64), nullable=True)
    google_calendar_sincronizado_em = Column(DateTime, nullable=True)
    google_calendar_erro = Column(Text, nullable=True)
    criado_em = Column(DateTime, server_default=func.now())

    cliente = relationship("Cliente", back_populates="solicitacoes")
    produto = relationship("ProdutoServico")
    contrato = relationship("Contrato")
    empresa_transferida = relationship("Empresa", foreign_keys=[empresa_transferida_id])
    itens = relationship("ReservaItem", back_populates="solicitacao", cascade="all, delete-orphan")
    opcionais_contrato = relationship("SolicitacaoOpcional", cascade="all, delete-orphan", order_by="SolicitacaoOpcional.id")
    aprovado_em = Column(DateTime, nullable=True)
    contrato_enviado_em = Column(DateTime, nullable=True)
    # Auditoria do fluxo público de WhatsApp. O clique indica apenas que o cliente
    # acionou o botão no Conect; o WhatsApp não confirma ao site se a mensagem foi enviada.
    whatsapp_pre_contrato_clique_em = Column(DateTime, nullable=True)
    whatsapp_pre_contrato_delegado_em = Column(DateTime, nullable=True)
    whatsapp_aceite_clique_em = Column(DateTime, nullable=True)
    whatsapp_aceite_delegado_em = Column(DateTime, nullable=True)
    whatsapp_contrato_clique_em = Column(DateTime, nullable=True)
    whatsapp_contrato_delegado_em = Column(DateTime, nullable=True)
    # InfinitePay: registra que o Conect encaminhou o fluxo ao WhatsApp. Isso não
    # comprova o toque final em Enviar dentro do aplicativo.
    whatsapp_contrato_acionado_em = Column(DateTime, nullable=True)
    # Controle operacional criado na v1.0.24. Somente contratos que passarem
    # pelo NOVO fluxo a partir desta versão entram na fila "Confirmar recebimento".
    # Registros antigos permanecem fora da fila mesmo que possuam histórico de
    # WhatsApp/contrato enviado de versões anteriores.
    whatsapp_contrato_confirmacao_pendente = Column(Boolean, nullable=False, default=False)
    opcionais_alterados_em = Column(DateTime, nullable=True)
    opcionais_reenvio_pendente = Column(Boolean, nullable=False, default=False)
    # Confirmação operacional feita pelo atendente após constatar que o cliente
    # recebeu/tem o contrato.
    contrato_recebido_em = Column(DateTime, nullable=True)
    contrato_recebido_por = Column(String(120), nullable=True)
    # Aceite manual precisa ser reversível sem confundir com o aceite feito pelo cliente.
    aceite_manual_em = Column(DateTime, nullable=True)
    aceite_manual_por = Column(String(120), nullable=True)
    aceite_manual_motivo = Column(Text, nullable=True)
    aceite_manual_status_anterior = Column(String(30), nullable=True)
    aceite_manual_desfeito_em = Column(DateTime, nullable=True)
    aceite_manual_desfeito_por = Column(String(120), nullable=True)
    # Responsáveis de comunicação: contrato/comercial e operação/logística.
    responsavel_contrato = Column(String(120), nullable=True)
    responsavel_contrato_telefone = Column(String(30), nullable=True)
    responsavel_operacao = Column(String(120), nullable=True)
    cancelado_em = Column(DateTime, nullable=True)
    # Controle de cobrança Humiat: somente definido quando o contrato é aceito.
    humiat_processado = Column(Boolean, nullable=False, default=False)
    humiat_competencia = Column(String(7), nullable=True)  # AAAA-MM do aceite
    humiat_custo = Column(Integer, nullable=False, default=0)
    humiat_gratis_usados = Column(Integer, nullable=True)  # NULL legado; -1 aceite anterior sem cobrança
    humiat_status = Column(String(30), nullable=True)  # gratuito, debitado, pendente_saldo
    # Coordenadas internas usadas somente pela Inteligência Logística.
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    status_geocodificacao = Column(String(20), nullable=True, default="pendente")
    data_geocodificacao = Column(DateTime, nullable=True)

    agenda = relationship("Agenda", back_populates="solicitacao", uselist=False)
    pagamentos = relationship("Pagamento", back_populates="solicitacao", cascade="all, delete-orphan")


class HumiatMovimento(Base):
    __tablename__ = "humiat_movimentos"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=True, index=True)
    tipo = Column(String(30), nullable=False)  # credito, consumo_contrato, ajuste, estorno
    quantidade = Column(Integer, nullable=False)  # positivo=entrada, negativo=saída
    saldo_anterior = Column(Integer, nullable=False, default=0)
    saldo_posterior = Column(Integer, nullable=False, default=0)
    motivo = Column(String(200), nullable=True)
    observacao = Column(Text, nullable=True)
    usuario = Column(String(120), nullable=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    empresa = relationship("Empresa")
    solicitacao = relationship("Solicitacao")


class HumiatCompra(Base):
    __tablename__ = "humiat_compras"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    order_nsu = Column(String(140), nullable=False, unique=True, index=True)
    quantidade = Column(Integer, nullable=False)
    valor_centavos = Column(Integer, nullable=False, default=0)
    valor_unitario_centavos = Column(Integer, nullable=False, default=0)
    status = Column(String(30), nullable=False, default="AGUARDANDO_PAGAMENTO", index=True)
    checkout_url = Column(Text, nullable=True)
    comprador_nome = Column(String(160), nullable=True)
    comprador_email = Column(String(180), nullable=True)
    comprador_telefone = Column(String(30), nullable=True)
    transaction_nsu = Column(String(180), nullable=True, unique=True, index=True)
    invoice_slug = Column(String(180), nullable=True)
    receipt_url = Column(Text, nullable=True)
    capture_method = Column(String(40), nullable=True)
    installments = Column(Integer, nullable=False, default=0)
    paid_amount_centavos = Column(Integer, nullable=False, default=0)
    pago_em = Column(DateTime, nullable=True)
    creditado_em = Column(DateTime, nullable=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())

    empresa = relationship("Empresa")


class ReservaItem(Base):
    __tablename__ = "reserva_itens"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produtos_servicos.id"), nullable=True)
    nome = Column(String(160), nullable=False)
    descricao = Column(Text)
    quantidade = Column(Integer, default=1)
    valor_unitario = Column(Float, default=0)
    valor_total = Column(Float, default=0)

    solicitacao = relationship("Solicitacao", back_populates="itens")
    produto = relationship("ProdutoServico")


class Pagamento(Base):
    __tablename__ = "pagamentos"
    # Identidade imutável da cobrança online; valores iguais em pedidos
    # distintos continuam permitidos. NULL para pagamentos manuais/legados.
    infinitepay_order_nsu = Column(String(120), nullable=True, unique=True)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=False)
    data_pagamento = Column(Date, nullable=False)
    valor = Column(Float, default=0)  # somente o aluguel efetivamente recebido
    desconto_quitacao_centavos = Column(Integer, nullable=False, default=0, server_default="0")
    caixinha_centavos = Column(Integer, nullable=False, default=0, server_default="0")
    caixinha_empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=True)
    caixinha_repasse_id = Column(Integer, ForeignKey("caixinha_repasses.id"), nullable=True, index=True)

    forma_pagamento = Column(String(30))
    comprovante_no_nome_cliente = Column(Boolean, default=True)
    nome_comprovante = Column(String(160))
    observacoes = Column(Text)
    usuario_registro = Column(String(120))
    conciliado_por = Column(String(120))
    conciliado_em = Column(DateTime, nullable=True)
    criado_em = Column(DateTime, server_default=func.now())

    solicitacao = relationship("Solicitacao", back_populates="pagamentos")


class InfinitePayTaxa(Base):
    __tablename__ = "infinitepay_taxas"
    __table_args__ = (UniqueConstraint("empresa_id", "parcelas", name="uq_infinitepay_taxa_empresa_parcelas"),)

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    parcelas = Column(Integer, nullable=False)
    taxa_percentual = Column(Float, nullable=False, default=0)
    ativa = Column(Boolean, nullable=False, default=True)
    criado_em = Column(DateTime, server_default=func.now())


class InfinitePayCobranca(Base):
    __tablename__ = "infinitepay_cobrancas"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=False, index=True)
    pagamento_id = Column(Integer, ForeignKey("pagamentos.id"), nullable=True, index=True)
    order_nsu = Column(String(120), nullable=False, unique=True, index=True)
    tipo_pagamento = Column(String(20), nullable=False)  # sinal | integral | restante
    valor_centavos = Column(Integer, nullable=False, default=0)  # total do checkout
    caixinha_centavos = Column(Integer, nullable=False, default=0, server_default="0")
    caixinha_empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=True)
    caixinha_lancamento_id = Column(Integer, ForeignKey("lancamentos_manuais_financeiros.id"), nullable=True, unique=True)
    caixinha_repasse_id = Column(Integer, ForeignKey("caixinha_repasses.id"), nullable=True, index=True)
    status = Column(String(30), nullable=False, default="AGUARDANDO_PAGAMENTO")
    checkout_url = Column(Text, nullable=True)
    transaction_nsu = Column(String(180), nullable=True, unique=True, index=True)
    invoice_slug = Column(String(180), nullable=True)
    receipt_url = Column(Text, nullable=True)
    capture_method = Column(String(40), nullable=True)
    installments = Column(Integer, nullable=False, default=0)
    paid_amount_centavos = Column(Integer, nullable=False, default=0)
    pago_em = Column(DateTime, nullable=True)
    cancelado_em = Column(DateTime, nullable=True)
    cancelado_por = Column(String(120), nullable=True)
    motivo_cancelamento = Column(Text, nullable=True)
    criado_em = Column(DateTime, server_default=func.now())
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())



class AvaliacaoContrato(Base):
    """Uma avaliação por contrato, atribuída à empresa que executa a entrega."""
    __tablename__ = "avaliacoes_contratos"
    id = Column(Integer, primary_key=True)
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=False, unique=True, index=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    empresa_entrega_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    nota = Column(Integer, nullable=False)
    comentario = Column(Text, nullable=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)


class CaixinhaRepasse(Base):
    """Baixa integral de contribuições custodiadas pela empresa que recebeu."""
    __tablename__ = "caixinha_repasses"
    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    empresa_entrega_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    lancamento_id = Column(Integer, ForeignKey("lancamentos_manuais_financeiros.id"), nullable=True, unique=True)
    valor_centavos = Column(Integer, nullable=False)
    data = Column(Date, nullable=False)
    registrado_por = Column(String(120), nullable=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)


class BloqueioData(Base):
    __tablename__ = "bloqueios_data"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    data_inicio = Column(Date, nullable=False, index=True)
    data_fim = Column(Date, nullable=False, index=True)
    descricao = Column(String(160), nullable=True)
    ativo = Column(Boolean, nullable=False, default=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    empresa = relationship("Empresa")


class BloqueioProduto(Base):
    """Impedimento de novas locações de um modelo por intervalo de datas (inclusive)."""
    __tablename__ = "bloqueios_produto"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    produto_id = Column(Integer, ForeignKey("produtos_servicos.id", ondelete="CASCADE"), nullable=False, index=True)
    data_inicio = Column(Date, nullable=False, index=True)
    data_fim = Column(Date, nullable=False, index=True)
    quantidade = Column(Integer, nullable=True)  # NULL: bloqueio comercial total legado
    descricao = Column(String(160), nullable=True)
    ativo = Column(Boolean, nullable=False, default=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    produto = relationship("ProdutoServico")
    empresa = relationship("Empresa")


class ParceriaOperacional(Base):
    """Vínculo bilateral aprovado pelo administrador geral; não concede acesso a contratos alheios."""
    __tablename__ = "parcerias_operacionais"
    __table_args__ = (UniqueConstraint("empresa_a_id", "empresa_b_id", name="uq_parceria_operacional"),)
    id = Column(Integer, primary_key=True)
    empresa_a_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    empresa_b_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    ativa = Column(Boolean, nullable=False, default=True)


class Agenda(Base):
    __tablename__ = "agenda"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=False)
    data = Column(Date, nullable=False, index=True)
    hora_inicio = Column(Time, nullable=False)
    hora_fim = Column(Time, nullable=True)
    titulo = Column(String(180), nullable=False)
    bairro = Column(String(120))
    criado_em = Column(DateTime, server_default=func.now())
    equipe_id = Column(Integer, ForeignKey("equipes.id"), nullable=True, index=True)
    roteirizado = Column(Boolean, default=False)
    previsao_entrega = Column(String(5))
    link_localizacao = Column(Text)
    tipo_evento = Column(String(20), default="entrega")  # entrega ou retirada
    status_operacional = Column(String(20), default="pendente")  # pendente ou concluido
    observacoes_operacionais = Column(Text, nullable=True)
    # A empresa_id e a solicitacao_id continuam pertencendo à empresa de origem.
    empresa_parceira_id = Column(Integer, ForeignKey("empresas.id"), nullable=True, index=True)
    instrucoes_parceira = Column(Text, nullable=True)
    equipe_parceira_id = Column(Integer, ForeignKey("equipes.id", ondelete="SET NULL"), nullable=True, index=True)
    roteiro_parceira_salvo = Column(Boolean, nullable=False, default=False, server_default=false())
    retirada_hora_base = Column(String(32), nullable=True)  # acordo vigente ao confirmar ajuste operacional

    solicitacao = relationship("Solicitacao", back_populates="agenda")
    equipe = relationship("Equipe", foreign_keys=[equipe_id])
    equipe_parceira = relationship("Equipe", foreign_keys=[equipe_parceira_id])


class PausaOperacional(Base):
    """Pausa manual da Operação, independente da Inteligência Logística.

    É usada para representar um retorno intermediário à loja sem alterar contrato,
    entrega, retirada ou ordem definida pelo operador.
    """
    __tablename__ = "pausas_operacionais"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    equipe_id = Column(Integer, ForeignKey("equipes.id"), nullable=False, index=True)
    data = Column(Date, nullable=False, index=True)
    hora_inicio = Column(Time, nullable=False)
    status = Column(String(20), nullable=False, default="pendente")
    criado_por = Column(String(120), nullable=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    equipe = relationship("Equipe")


class ContaFinanceira(Base):
    __tablename__ = "contas_financeiras"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    nome = Column(String(80), nullable=False)
    tipo = Column(String(20), default="banco")  # banco, dinheiro, cartao
    saldo_inicial = Column(Float, default=0)
    ativa = Column(Boolean, default=True)
    criado_em = Column(DateTime, server_default=func.now())


class LancamentoBanco(Base):
    __tablename__ = "lancamentos_banco"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    conta_id = Column(Integer, ForeignKey("contas_financeiras.id"), nullable=False)
    data = Column(Date, nullable=False, index=True)
    historico = Column(Text, nullable=False)
    documento = Column(String(80), nullable=True)
    valor = Column(Float, default=0)
    saldo = Column(Float, default=0)
    categoria = Column(String(20), default="aluguel")  # casa, empresa, aluguel, manutencao
    categoria_confirmada = Column(Boolean, default=False)
    pagamento_id = Column(Integer, ForeignKey("pagamentos.id"), nullable=True)
    organiza_lancamento_id = Column(Integer, ForeignKey("lancamentos_organiza.id"), nullable=True)
    repasse_solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=True)
    hash_importacao = Column(String(64), nullable=True, index=True)
    origem_importacao = Column(String(120), nullable=True)
    ordem = Column(Integer, default=0, index=True)
    criado_em = Column(DateTime, server_default=func.now())

    conta = relationship("ContaFinanceira")
    pagamento = relationship("Pagamento")
    organiza_lancamento = relationship("LancamentoOrganiza", foreign_keys=[organiza_lancamento_id])
    repasse_solicitacao = relationship("Solicitacao", foreign_keys=[repasse_solicitacao_id])
    vinculos_repasse = relationship(
        "VinculoRepasseBanco",
        back_populates="lancamento",
        cascade="all, delete-orphan",
    )



class VinculoRepasseBanco(Base):
    """Rateio de um lançamento bancário entre um ou mais repasses de contratos."""
    __tablename__ = "vinculos_repasse_banco"
    __table_args__ = (
        UniqueConstraint("lancamento_banco_id", "solicitacao_id", name="uq_vinculo_repasse_banco"),
    )

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    lancamento_banco_id = Column(Integer, ForeignKey("lancamentos_banco.id"), nullable=False, index=True)
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=False, index=True)
    valor = Column(Float, default=0)
    criado_em = Column(DateTime, server_default=func.now())
    criado_por = Column(String(120), nullable=True)

    lancamento = relationship("LancamentoBanco", back_populates="vinculos_repasse")
    solicitacao = relationship("Solicitacao")


class LancamentoManualFinanceiro(Base):
    __tablename__ = "lancamentos_manuais_financeiros"

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    # Títulos a receber/pagar não têm banco previsto. A conta é definida apenas
    # para movimentos reais; a baixa do título herda o banco do movimento vinculado.
    conta_id = Column(Integer, ForeignKey("contas_financeiras.id"), nullable=True)
    data = Column(Date, nullable=False, index=True)
    descricao = Column(Text, nullable=False)
    valor = Column(Float, default=0)
    categoria = Column(String(20), default="empresa")
    tipo = Column(String(20), default="real")  # real, receber ou pagar
    recebido = Column(Boolean, default=False)
    pagamento_id = Column(Integer, ForeignKey("pagamentos.id"), nullable=True)
    organiza_lancamento_id = Column(Integer, ForeignKey("lancamentos_organiza.id"), nullable=True, index=True)
    repasse_solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=True)
    ordem = Column(Integer, default=0, index=True)
    criado_em = Column(DateTime, server_default=func.now())

    conta = relationship("ContaFinanceira")
    pagamento = relationship("Pagamento")
    organiza_lancamento = relationship("LancamentoOrganiza", foreign_keys=[organiza_lancamento_id])
    repasse_solicitacao = relationship("Solicitacao", foreign_keys=[repasse_solicitacao_id])


class VinculoTituloFinanceiro(Base):
    """Baixa parcial entre um movimento financeiro e um título manual a pagar/receber."""
    __tablename__ = "vinculos_titulos_financeiros"
    __table_args__ = (
        UniqueConstraint("lancamento_banco_id", "titulo_id", name="uq_vinculo_titulo_banco"),
        UniqueConstraint("lancamento_manual_id", "titulo_id", name="uq_vinculo_titulo_manual"),
    )

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    titulo_id = Column(Integer, ForeignKey("lancamentos_manuais_financeiros.id"), nullable=False, index=True)
    lancamento_banco_id = Column(Integer, ForeignKey("lancamentos_banco.id"), nullable=True, index=True)
    lancamento_manual_id = Column(Integer, ForeignKey("lancamentos_manuais_financeiros.id"), nullable=True, index=True)
    valor = Column(Float, nullable=False, default=0)
    criado_em = Column(DateTime, server_default=func.now())
    criado_por = Column(String(120), nullable=True)

    titulo = relationship("LancamentoManualFinanceiro", foreign_keys=[titulo_id])
    lancamento_banco = relationship("LancamentoBanco", foreign_keys=[lancamento_banco_id])
    lancamento_manual = relationship("LancamentoManualFinanceiro", foreign_keys=[lancamento_manual_id])


class VinculoOrganizaFinanceiro(Base):
    """Rateio parcial entre um movimento financeiro e um lançamento do Organiza."""
    __tablename__ = "vinculos_organiza_financeiros"
    __table_args__ = (
        UniqueConstraint("lancamento_banco_id", "organiza_lancamento_id", name="uq_vinculo_organiza_banco"),
        UniqueConstraint("lancamento_manual_id", "organiza_lancamento_id", name="uq_vinculo_organiza_manual"),
    )

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    organiza_lancamento_id = Column(Integer, ForeignKey("lancamentos_organiza.id"), nullable=False, index=True)
    lancamento_banco_id = Column(Integer, ForeignKey("lancamentos_banco.id"), nullable=True, index=True)
    lancamento_manual_id = Column(Integer, ForeignKey("lancamentos_manuais_financeiros.id"), nullable=True, index=True)
    valor = Column(Float, nullable=False, default=0)
    criado_em = Column(DateTime, server_default=func.now())
    criado_por = Column(String(120), nullable=True)

    organiza_lancamento = relationship("LancamentoOrganiza", foreign_keys=[organiza_lancamento_id])
    lancamento_banco = relationship("LancamentoBanco", foreign_keys=[lancamento_banco_id])
    lancamento_manual = relationship("LancamentoManualFinanceiro", foreign_keys=[lancamento_manual_id])


class LancamentoOrganiza(Base):
    """Lançamento financeiro recebido do sistema Organiza."""
    __tablename__ = "lancamentos_organiza"

    id = Column(Integer, primary_key=True, index=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=True, index=True)
    id_externo = Column(String(120), unique=True, nullable=False, index=True)
    tipo = Column(String(30), nullable=False)  # venda | manutencao
    cliente = Column(String(255), nullable=True)
    descricao = Column(String(500), nullable=True)
    valor = Column(Numeric(12, 2), nullable=False, default=0)
    falta_receber = Column(Numeric(12, 2), nullable=False, default=0)
    data_pagamento = Column(Date, nullable=False)
    banco = Column(String(255), nullable=False)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

class VeiculoLogistico(Base):
    __tablename__ = "veiculos_logisticos"
    __table_args__ = (UniqueConstraint("empresa_id", "nome", name="uq_veiculo_logistico_nome"),)
    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    nome = Column(String(100), nullable=False)
    capacidade_pontos = Column(Integer, nullable=True)
    capacidade_interno = Column(Integer, nullable=False, default=4)
    capacidade_mala = Column(Integer, nullable=False, default=1)
    capacidade_teto = Column(Integer, nullable=False, default=3)
    ativo = Column(Boolean, nullable=False, default=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)
    perfis_carga = relationship("VeiculoPerfilCarga", back_populates="veiculo", cascade="all, delete-orphan")

class VeiculoPerfilCarga(Base):
    __tablename__ = "veiculos_perfis_carga"
    __table_args__ = (UniqueConstraint("veiculo_id", "produto_id", name="uq_veiculo_produto_carga"),)
    id = Column(Integer, primary_key=True)
    veiculo_id = Column(Integer, ForeignKey("veiculos_logisticos.id", ondelete="CASCADE"), nullable=False, index=True)
    produto_id = Column(Integer, ForeignKey("produtos_servicos.id", ondelete="CASCADE"), nullable=False, index=True)
    volumes = Column(Integer, nullable=False, default=1)
    permite_interno = Column(Boolean, nullable=False, default=True)
    permite_mala = Column(Boolean, nullable=False, default=False)
    permite_teto = Column(Boolean, nullable=False, default=False)  # teto / outros suportes externos
    ativo = Column(Boolean, nullable=False, default=True)
    veiculo = relationship("VeiculoLogistico", back_populates="perfis_carga")
    produto = relationship("ProdutoServico")



class EvolucaoFinanceiraHistorico(Base):
    """Base histórica mensal usada no comparativo financeiro.

    Meses automáticos (a partir de 07/2026 no caso da Karaokê RJ) não precisam
    ser gravados aqui: são calculados diretamente a partir dos contratos.
    """
    __tablename__ = "evolucao_financeira_historico"
    __table_args__ = (
        UniqueConstraint("empresa_id", "ano", "mes", name="uq_evolucao_fin_empresa_ano_mes"),
    )

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    ano = Column(Integer, nullable=False, index=True)
    mes = Column(Integer, nullable=False)
    quantidade_contratos = Column(Integer, nullable=False, default=0)
    valor_total = Column(Float, nullable=False, default=0)
    observacao = Column(String(240), nullable=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())

    empresa = relationship("Empresa")


class EvolucaoVendasHistorico(Base):
    """Histórico trimestral de vendas para períodos ainda não cobertos pelo Organiza."""
    __tablename__ = "evolucao_vendas_historico"
    __table_args__ = (
        UniqueConstraint("empresa_id", "ano", "trimestre", name="uq_evolucao_vendas_empresa_ano_tri"),
    )

    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    ano = Column(Integer, nullable=False, index=True)
    trimestre = Column(Integer, nullable=False)
    quantidade_vendas = Column(Integer, nullable=False, default=0)
    valor_total = Column(Float, nullable=False, default=0)
    observacao = Column(String(240), nullable=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())

    empresa = relationship("Empresa")

class ConfiguracaoRotaInteligente(Base):
    __tablename__ = "configuracoes_rota_inteligente"
    __table_args__ = (UniqueConstraint("empresa_id", name="uq_config_rota_empresa"),)
    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    endereco_loja = Column(String(300), nullable=True)
    latitude_loja = Column(Float, nullable=True)
    longitude_loja = Column(Float, nullable=True)
    minutos_montagem = Column(Integer, nullable=False, default=30)
    minutos_desmontagem = Column(Integer, nullable=False, default=20)
    antecedencia_entrega = Column(Integer, nullable=False, default=60)
    horario_minimo_cliente = Column(Time, nullable=False, default=time(8, 0))
    raio_retirada_estrategica_km = Column(Float, nullable=False, default=10)
    desvio_max_retirada_estrategica_min = Column(Integer, nullable=False, default=60)
    minutos_parada_loja = Column(Integer, nullable=False, default=20)
    velocidade_media_kmh = Column(Float, nullable=False, default=30)
    custo_km = Column(Float, nullable=False, default=0)
    custo_hora_equipe = Column(Float, nullable=False, default=0)
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())

class RotaInteligente(Base):
    __tablename__ = "rotas_inteligentes"
    __table_args__ = (
        UniqueConstraint("empresa_id", "chave_consumo", name="uq_rota_chave_consumo"),
    )
    id = Column(Integer, primary_key=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False, index=True)
    equipe_id = Column(Integer, ForeignKey("equipes.id"), nullable=True, index=True)
    veiculo_id = Column(Integer, ForeignKey("veiculos_logisticos.id"), nullable=True, index=True)
    codigo = Column(String(40), nullable=False, unique=True, index=True)
    chave_consumo = Column(String(120), nullable=False)
    data_operacao = Column(Date, nullable=False, index=True)
    horario_saida = Column(Time, nullable=False)
    status = Column(String(30), nullable=False, default="planejada")
    humiat_consumido = Column(Boolean, nullable=False, default=False)
    custo_humiat = Column(Integer, nullable=False, default=1)
    distancia_total_km = Column(Float, nullable=False, default=0)
    duracao_total_min = Column(Integer, nullable=False, default=0)
    retornos_loja = Column(Integer, nullable=False, default=0)
    carga_maxima_pontos = Column(Integer, nullable=False, default=0)
    custo_estimado = Column(Float, nullable=False, default=0)
    versao_calculo = Column(Integer, nullable=False, default=1)
    criado_por = Column(String(120), nullable=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now())
    equipe = relationship("Equipe")
    veiculo = relationship("VeiculoLogistico")
    paradas = relationship("RotaInteligenteParada", back_populates="rota", cascade="all, delete-orphan", order_by="RotaInteligenteParada.ordem")

class RotaInteligenteParada(Base):
    __tablename__ = "rotas_inteligentes_paradas"
    id = Column(Integer, primary_key=True)
    rota_id = Column(Integer, ForeignKey("rotas_inteligentes.id"), nullable=False, index=True)
    agenda_id = Column(Integer, ForeignKey("agenda.id"), nullable=True, index=True)
    solicitacao_id = Column(Integer, ForeignKey("solicitacoes.id"), nullable=True, index=True)
    ordem = Column(Integer, nullable=False)
    tipo = Column(String(20), nullable=False)  # loja, entrega, retirada
    titulo = Column(String(180), nullable=False)
    endereco = Column(String(300), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    horario_limite = Column(Time, nullable=True)
    chegada_prevista = Column(DateTime, nullable=True)
    saida_prevista = Column(DateTime, nullable=True)
    chegada_real = Column(DateTime, nullable=True)
    distancia_anterior_km = Column(Float, nullable=False, default=0)
    deslocamento_anterior_min = Column(Integer, nullable=False, default=0)
    servico_min = Column(Integer, nullable=False, default=0)
    status = Column(String(20), nullable=False, default="pendente")
    risco = Column(String(20), nullable=False, default="normal")
    motivo_prioridade = Column(Text, nullable=True)
    fixada = Column(Boolean, nullable=False, default=False)
    retorno_loja = Column(Boolean, nullable=False, default=False)
    carga_movimento = Column(Integer, nullable=False, default=0)
    carga_apos_parada = Column(Integer, nullable=False, default=0)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)
    rota = relationship("RotaInteligente", back_populates="paradas")
    agenda = relationship("Agenda")
    solicitacao = relationship("Solicitacao")
