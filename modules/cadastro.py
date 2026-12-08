
import streamlit as st
from database.db import fetch_all, execute
from services.imagem_service import salvar_imagem


def render_cadastro():
    st.title("Novo esmalte 🎀")
    st.write("Guarde mais uma cor especial na sua coleção. ♡")

    # Busca os dados do banco
    marcas = fetch_all("SELECT id, nome FROM marcas ORDER BY nome")
    cores = fetch_all("SELECT id, nome FROM cores ORDER BY nome")
    acabamentos = fetch_all(
        "SELECT id, nome FROM acabamentos ORDER BY nome"
    )

    # Converte as opções em dicionários simples
    marcas = [dict(item) for item in marcas]
    cores = [dict(item) for item in cores]
    acabamentos = [dict(item) for item in acabamentos]

    # Cria opções usando nomes, em vez de objetos sqlite3.Row
    marcas_dict = {item["nome"]: item["id"] for item in marcas}
    cores_dict = {item["nome"]: item["id"] for item in cores}
    acabamentos_dict = {
        item["nome"]: item["id"] for item in acabamentos
    }

    with st.form("form_cadastro", clear_on_submit=True):

        nome = st.text_input("Nome do esmalte *")

        c1, c2 = st.columns(2)

        marca_nome = c1.selectbox(
            "Marca",
            options=["Não informada"] + list(marcas_dict.keys())
        )

        cor_nome = c2.selectbox(
            "Cor",
            options=["Não informada"] + list(cores_dict.keys())
        )

        acabamento_nome = c1.selectbox(
            "Acabamento",
            options=["Não informado"] + list(acabamentos_dict.keys())
        )

        data = c2.date_input(
            "Data de aquisição",
            value=None
        )

        status = st.selectbox(
            "Situação",
            ["Tenho", "Está acabando", "Acabou", "Emprestado"]
        )

        favorito = st.checkbox("Adicionar aos favoritos")

        foto = st.file_uploader(
            "Foto do esmalte",
            type=["png", "jpg", "jpeg", "webp"]
        )

        observacoes = st.text_area("Observações")

        enviar = st.form_submit_button(
            "Salvar esmalte",
            type="primary",
            use_container_width=True
        )

    if enviar:

        if not nome.strip():
            st.error("Informe o nome do esmalte.")
            return

        caminho = None

        try:
            # Salva a imagem, caso tenha sido enviada
            if foto is not None:
                caminho = salvar_imagem(foto)

            # Recupera os IDs correspondentes às opções escolhidas
            marca_id = marcas_dict.get(marca_nome)
            cor_id = cores_dict.get(cor_nome)
            acabamento_id = acabamentos_dict.get(acabamento_nome)

            # Insere o esmalte no banco
            execute(
                """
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
                """,
                (
                    nome.strip(),
                    marca_id,
                    cor_id,
                    acabamento_id,
                    caminho,
                    data.isoformat() if data else None,
                    int(favorito),
                    status,
                    observacoes.strip()
                )
            )

            st.success("🎀 Esmalte cadastrado com sucesso!")
            st.toast("Seu esmalte foi adicionado à coleção!")

        except Exception as erro:
            st.error(f"Não foi possível cadastrar o esmalte: {erro}")
