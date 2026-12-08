
import streamlit as st
from pathlib import Path
from contextlib import closing

from database.db import fetch_all, execute, get_connection
from services.imagem_service import salvar_imagem, excluir_imagem


# =========================================================
# CONFIGURAÇÕES
# =========================================================

ROOT = Path(__file__).resolve().parents[1]

PRIORIDADES = ["Baixa", "Média", "Alta"]


# =========================================================
# FUNÇÕES AUXILIARES
# =========================================================

def buscar_opcoes(tabela):
    """
    Busca marcas, cores ou acabamentos cadastrados no banco.
    """
    tabelas_permitidas = {
        "marcas",
        "cores",
        "acabamentos"
    }

    if tabela not in tabelas_permitidas:
        raise ValueError("Tabela não permitida.")

    registros = fetch_all(
        f"SELECT id, nome FROM {tabela} ORDER BY nome"
    )

    return [dict(registro) for registro in registros]


def buscar_desejos():
    """
    Busca todos os desejos e suas informações relacionadas.
    """
    return fetch_all("""
        SELECT
            d.*,
            m.nome AS marca_nome,
            c.nome AS cor_nome,
            a.nome AS acabamento_nome
        FROM lista_desejos d
        LEFT JOIN marcas m ON d.marca_id = m.id
        LEFT JOIN cores c ON d.cor_id = c.id
        LEFT JOIN acabamentos a ON d.acabamento_id = a.id
        ORDER BY
            CASE d.prioridade
                WHEN 'Alta' THEN 1
                WHEN 'Média' THEN 2
                WHEN 'Baixa' THEN 3
            END,
            d.criado_em DESC
    """)


def buscar_desejo_por_id(desejo_id):
    """
    Busca um desejo específico.
    """
    resultado = fetch_all(
        "SELECT * FROM lista_desejos WHERE id = ?",
        (desejo_id,)
    )

    return resultado[0] if resultado else None


def excluir_desejo(desejo_id):
    """
    Exclui um desejo e sua imagem.
    """
    desejo = buscar_desejo_por_id(desejo_id)

    if not desejo:
        return

    caminho_imagem = desejo["imagem"]

    execute(
        "DELETE FROM lista_desejos WHERE id = ?",
        (desejo_id,)
    )

    if caminho_imagem:
        excluir_imagem(caminho_imagem)


# =========================================================
# CADASTRAR DESEJO
# =========================================================

def cadastrar_desejo():

    st.subheader("Adicionar à lista de desejos")
    st.write("Encontre aquele esmalte que ainda falta na coleção! ♡")

    marcas = buscar_opcoes("marcas")
    cores = buscar_opcoes("cores")
    acabamentos = buscar_opcoes("acabamentos")

    with st.form("form_novo_desejo", clear_on_submit=True):

        nome = st.text_input(
            "Nome do esmalte *",
            placeholder="Ex.: Renda, Gabriela, Lua..."
        )

        col1, col2 = st.columns(2)

        marca = col1.selectbox(
            "Marca",
            options=[None] + marcas,
            format_func=lambda x: (
                "Não informada" if x is None else x["nome"]
            )
        )

        cor = col2.selectbox(
            "Cor desejada",
            options=[None] + cores,
            format_func=lambda x: (
                "Não informada" if x is None else x["nome"]
            )
        )

        acabamento = col1.selectbox(
            "Acabamento",
            options=[None] + acabamentos,
            format_func=lambda x: (
                "Não informado" if x is None else x["nome"]
            )
        )

        prioridade = col2.selectbox(
            "Prioridade",
            PRIORIDADES,
            index=1
        )

        st.markdown("##### Informações de compra")

        col3, col4 = st.columns(2)

        preco = col3.number_input(
            "Preço estimado (R$)",
            min_value=0.0,
            value=0.0,
            step=1.0,
            format="%.2f"
        )

        link = col4.text_input(
            "Link da loja",
            placeholder="https://..."
        )

        foto = st.file_uploader(
            "Foto do esmalte",
            type=["png", "jpg", "jpeg", "webp"],
            key="foto_novo_desejo"
        )

        observacoes = st.text_area(
            "Observações",
            placeholder="Anote detalhes sobre esse esmalte..."
        )

        enviar = st.form_submit_button(
            "♡ Adicionar à lista de desejos",
            type="primary",
            use_container_width=True
        )

    if enviar:

        if not nome.strip():
            st.error("Informe o nome do esmalte.")
            return

        caminho_imagem = None

        try:
            if foto:
                caminho_imagem = salvar_imagem(foto)

            execute("""
                INSERT INTO lista_desejos (
                    nome,
                    marca_id,
                    cor_id,
                    acabamento_id,
                    imagem,
                    preco_estimado,
                    link_loja,
                    prioridade,
                    observacoes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                nome.strip(),
                marca["id"] if marca else None,
                cor["id"] if cor else None,
                acabamento["id"] if acabamento else None,
                caminho_imagem,
                preco if preco > 0 else None,
                link.strip() or None,
                prioridade,
                observacoes.strip()
            ))

            st.success("Esmalte adicionado à lista de desejos! 🎀")
            st.rerun()

        except Exception as erro:

            if caminho_imagem:
                excluir_imagem(caminho_imagem)

            st.error(f"Não foi possível cadastrar o desejo: {erro}")


# =========================================================
# EDITAR DESEJO
# =========================================================

def editar_desejo(desejo):

    desejo_id = desejo["id"]

    marcas = buscar_opcoes("marcas")
    cores = buscar_opcoes("cores")
    acabamentos = buscar_opcoes("acabamentos")

    marca_atual = next(
        (m for m in marcas if m["id"] == desejo["marca_id"]),
        None
    )

    cor_atual = next(
        (c for c in cores if c["id"] == desejo["cor_id"]),
        None
    )

    acabamento_atual = next(
        (a for a in acabamentos if a["id"] == desejo["acabamento_id"]),
        None
    )

    with st.form(f"form_editar_desejo_{desejo_id}"):

        nome = st.text_input(
            "Nome do esmalte *",
            value=desejo["nome"]
        )

        col1, col2 = st.columns(2)

        marca = col1.selectbox(
            "Marca",
            options=[None] + marcas,
            index=(
                marcas.index(marca_atual) + 1
                if marca_atual else 0
            ),
            format_func=lambda x: (
                "Não informada" if x is None else x["nome"]
            )
        )

        cor = col2.selectbox(
            "Cor",
            options=[None] + cores,
            index=(
                cores.index(cor_atual) + 1
                if cor_atual else 0
            ),
            format_func=lambda x: (
                "Não informada" if x is None else x["nome"]
            )
        )

        acabamento = col1.selectbox(
            "Acabamento",
            options=[None] + acabamentos,
            index=(
                acabamentos.index(acabamento_atual) + 1
                if acabamento_atual else 0
            ),
            format_func=lambda x: (
                "Não informado" if x is None else x["nome"]
            )
        )

        prioridade = col2.selectbox(
            "Prioridade",
            PRIORIDADES,
            index=(
                PRIORIDADES.index(desejo["prioridade"])
                if desejo["prioridade"] in PRIORIDADES
                else 1
            )
        )

        preco = st.number_input(
            "Preço estimado (R$)",
            min_value=0.0,
            value=float(desejo["preco_estimado"] or 0),
            step=1.0,
            format="%.2f"
        )

        link = st.text_input(
            "Link da loja",
            value=desejo["link_loja"] or ""
        )

        observacoes = st.text_area(
            "Observações",
            value=desejo["observacoes"] or ""
        )

        nova_foto = st.file_uploader(
            "Substituir foto",
            type=["png", "jpg", "jpeg", "webp"],
            key=f"nova_foto_{desejo_id}"
        )

        remover_foto = st.checkbox(
            "Remover foto atual",
            value=False
        )

        salvar = st.form_submit_button(
            "Salvar alterações",
            type="primary",
            use_container_width=True
        )

    if salvar:

        if not nome.strip():
            st.error("Informe o nome do esmalte.")
            return

        imagem_antiga = desejo["imagem"]
        imagem_nova = None

        try:

            if nova_foto:
                imagem_nova = salvar_imagem(nova_foto)
                caminho_final = imagem_nova

            elif remover_foto:
                caminho_final = None

            else:
                caminho_final = imagem_antiga

            execute("""
                UPDATE lista_desejos
                SET
                    nome = ?,
                    marca_id = ?,
                    cor_id = ?,
                    acabamento_id = ?,
                    imagem = ?,
                    preco_estimado = ?,
                    link_loja = ?,
                    prioridade = ?,
                    observacoes = ?
                WHERE id = ?
            """, (
                nome.strip(),
                marca["id"] if marca else None,
                cor["id"] if cor else None,
                acabamento["id"] if acabamento else None,
                caminho_final,
                preco if preco > 0 else None,
                link.strip() or None,
                prioridade,
                observacoes.strip(),
                desejo_id
            ))

            if caminho_final != imagem_antiga and imagem_antiga:
                excluir_imagem(imagem_antiga)

            st.success("Desejo atualizado com sucesso! ♡")
            st.rerun()

        except Exception as erro:

            if imagem_nova:
                excluir_imagem(imagem_nova)

            st.error(f"Erro ao atualizar o desejo: {erro}")


# =========================================================
# TRANSFERIR DESEJO PARA O CATÁLOGO
# =========================================================

def comprar_desejo(desejo_id):

    desejo = buscar_desejo_por_id(desejo_id)

    if not desejo:
        st.error("Desejo não encontrado.")
        return

    try:

        # A transferência e a exclusão acontecem
        # na mesma transação do banco de dados.

        with closing(get_connection()) as conn:

            with conn:

                conn.execute("""
                    INSERT INTO esmaltes (
                        nome,
                        marca_id,
                        cor_id,
                        acabamento_id,
                        imagem,
                        data_aquisicao,
                        favorito,
                        status,
                        observacoes
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    desejo["nome"],
                    desejo["marca_id"],
                    desejo["cor_id"],
                    desejo["acabamento_id"],
                    desejo["imagem"],
                    __import__("datetime").date.today().isoformat(),
                    0,
                    "Tenho",
                    desejo["observacoes"] or ""
                ))

                conn.execute(
                    "DELETE FROM lista_desejos WHERE id = ?",
                    (desejo_id,)
                )

        st.success(
            f"🎀 {desejo['nome']} foi adicionado ao seu catálogo!"
        )

        st.rerun()

    except Exception as erro:

        st.error(
            f"Não foi possível transferir o esmalte: {erro}"
        )


# =========================================================
# EXIBIR LISTA DE DESEJOS
# =========================================================

def exibir_desejos():

    st.subheader("Meus esmaltes desejados ♡")

    desejos = buscar_desejos()

    if not desejos:
        st.info(
            "Sua lista ainda está vazia. "
            "Adicione os esmaltes que deseja comprar! 💗"
        )
        return

    # Filtros

    col1, col2 = st.columns(2)

    filtro_prioridade = col1.selectbox(
        "Filtrar por prioridade",
        ["Todas"] + PRIORIDADES
    )

    pesquisa = col2.text_input(
        "Pesquisar esmalte",
        placeholder="Digite um nome ou marca..."
    )

    desejos_filtrados = []

    for desejo in desejos:

        if (
            filtro_prioridade != "Todas"
            and desejo["prioridade"] != filtro_prioridade
        ):
            continue

        texto = (
            desejo["nome"] + " " +
            (desejo["marca_nome"] or "")
        ).lower()

        if pesquisa.lower() not in texto:
            continue

        desejos_filtrados.append(desejo)

    # Resumo financeiro

    total = sum(
        float(d["preco_estimado"] or 0)
        for d in desejos_filtrados
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Esmaltes desejados",
        len(desejos_filtrados)
    )

    col2.metric(
        "Valor estimado",
        f"R$ {total:.2f}"
    )

    st.divider()

    if not desejos_filtrados:
        st.info("Nenhum desejo encontrado com esses filtros.")
        return

    # Cartões dos desejos

    for desejo in desejos_filtrados:

        with st.expander(
            f"💗 {desejo['nome']}  |  {desejo['prioridade']}"
        ):

            col1, col2 = st.columns([1, 2])

            with col1:

                if desejo["imagem"]:

                    caminho = Path(desejo["imagem"])

                    if caminho.exists():
                        st.image(
                            str(caminho),
                            use_container_width=True
                        )
                    else:
                        st.caption("Imagem não encontrada.")

                else:
                    st.caption("Sem foto cadastrada.")

            with col2:

                st.write(
                    f"**Marca:** {desejo['marca_nome'] or 'Não informada'}"
                )

                st.write(
                    f"**Cor:** {desejo['cor_nome'] or 'Não informada'}"
                )

                st.write(
                    f"**Acabamento:** "
                    f"{desejo['acabamento_nome'] or 'Não informado'}"
                )

                st.write(
                    f"**Prioridade:** {desejo['prioridade']}"
                )

                preco = desejo["preco_estimado"]

                st.write(
                    f"**Preço estimado:** "
                    f"R$ {preco:.2f}" if preco is not None
                    else "**Preço:** Não informado"
                )

                if desejo["link_loja"]:
                    st.link_button(
                        "Ver na loja 🛍️",
                        desejo["link_loja"]
                    )

                if desejo["observacoes"]:
                    st.caption(desejo["observacoes"])

            st.divider()

            # Ações

            st.markdown("**Gerenciar desejo**")

            editar = st.checkbox(
                "Editar informações",
                key=f"editar_desejo_{desejo['id']}"
            )

            if editar:
                editar_desejo(desejo)

            col1, col2 = st.columns(2)

            if col1.button(
                "♡ Marcar como comprado",
                key=f"comprar_{desejo['id']}",
                type="primary",
                use_container_width=True
            ):
                comprar_desejo(desejo["id"])

            if col2.button(
                "Excluir desejo",
                key=f"excluir_{desejo['id']}",
                use_container_width=True
            ):

                excluir_desejo(desejo["id"])

                st.success("Desejo excluído.")
                st.rerun()


# =========================================================
# TELA PRINCIPAL
# =========================================================

def render_lista_desejos():

    st.title("Minha lista de desejos 🎀")

    st.write(
        "Todos os esmaltes que você sonha em ter "
        "na sua coleção. ♡"
    )

    st.divider()

    cadastrar_desejo()

    st.divider()

    exibir_desejos()
