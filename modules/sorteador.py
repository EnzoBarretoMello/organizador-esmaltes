
import streamlit as st
import random
import time
from pathlib import Path

from database.db import fetch_all


# =========================================================
# CONFIGURAÇÕES
# =========================================================

ROOT = Path(__file__).resolve().parents[1]


# =========================================================
# BUSCAR OPÇÕES DOS FILTROS
# =========================================================

def buscar_opcoes(tabela):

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


# =========================================================
# BUSCAR ESMALTES DISPONÍVEIS
# =========================================================

def buscar_esmaltes(
    marca=None,
    cor=None,
    acabamento=None,
    favoritos=False,
    status="Tenho"
):

    query = """
        SELECT
            e.*,
            m.nome AS marca_nome,
            c.nome AS cor_nome,
            a.nome AS acabamento_nome
        FROM esmaltes e
        LEFT JOIN marcas m ON e.marca_id = m.id
        LEFT JOIN cores c ON e.cor_id = c.id
        LEFT JOIN acabamentos a ON e.acabamento_id = a.id
        WHERE 1 = 1
    """

    parametros = []

    if marca:
        query += " AND e.marca_id = ?"
        parametros.append(marca)

    if cor:
        query += " AND e.cor_id = ?"
        parametros.append(cor)

    if acabamento:
        query += " AND e.acabamento_id = ?"
        parametros.append(acabamento)

    if favoritos:
        query += " AND e.favorito = 1"

    if status != "Todos":
        query += " AND e.status = ?"
        parametros.append(status)

    query += " ORDER BY e.nome"

    registros = fetch_all(query, tuple(parametros))

    return [dict(registro) for registro in registros]


# =========================================================
# ANIMAÇÃO DA ROLETA
# =========================================================

def animar_sorteio(esmaltes, resultado):

    area_animacao = st.empty()

    # Quantidade de mudanças de nomes durante a animação
    quantidade_frames = 22

    for i in range(quantidade_frames):

        esmalte_atual = random.choice(esmaltes)

        area_animacao.markdown(
            f"""
            <div style="
                background: linear-gradient(
                    135deg,
                    #fce8f1,
                    #fff6fa
                );
                border: 2px solid #e98db5;
                border-radius: 22px;
                padding: 30px 15px;
                text-align: center;
                margin: 15px 0;
            ">
                <div style="font-size: 35px;">🎀</div>
                <div style="
                    color: #c96591;
                    font-size: 13px;
                    font-weight: bold;
                ">
                    SORTEANDO SEU ESMALTE...
                </div>
                <div style="
                    color: #85435f;
                    font-size: 25px;
                    font-weight: bold;
                    margin-top: 12px;
                ">
                    {esmalte_atual["nome"]}
                </div>
                <div style="font-size: 22px; margin-top: 10px;">
                    ♡ 💗 ♡
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # A animação desacelera gradualmente
        time.sleep(0.06 + (i * 0.012))

    # Revela o resultado
    area_animacao.empty()

    return resultado


# =========================================================
# EXIBIR RESULTADO
# =========================================================

def exibir_resultado(esmalte):

    st.markdown("---")
    st.subheader("🎉 Seu esmalte sorteado!")

    col1, col2 = st.columns([1, 2])

    with col1:

        if esmalte["imagem"]:

            caminho = Path(esmalte["imagem"])

            if caminho.exists():
                st.image(
                    str(caminho),
                    use_container_width=True
                )
            else:
                st.markdown(
                    "<div style='font-size:80px;text-align:center'>💅</div>",
                    unsafe_allow_html=True
                )

        else:
            st.markdown(
                "<div style='font-size:80px;text-align:center'>💅</div>",
                unsafe_allow_html=True
            )

    with col2:

        st.markdown(
            f"""
            <div style="
                background: linear-gradient(
                    135deg,
                    #fce8f1,
                    #fff6fa
                );
                padding: 20px;
                border-radius: 18px;
                border: 1px solid #e98db5;
            ">
                <div style="
                    color: #c96591;
                    font-size: 13px;
                    font-weight: bold;
                ">
                    O ESCOLHIDO DA VEZ
                </div>
                <div style="
                    color: #85435f;
                    font-size: 27px;
                    font-weight: bold;
                    margin: 8px 0;
                ">
                    {esmalte["nome"]}
                </div>
                <div style="color: #9b6079;">
                    ♡ Uma nova cor para experimentar!
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.write("")

        st.write(
            f"**Marca:** {esmalte['marca_nome'] or 'Não informada'}"
        )

        st.write(
            f"**Cor:** {esmalte['cor_nome'] or 'Não informada'}"
        )

        st.write(
            f"**Acabamento:** "
            f"{esmalte['acabamento_nome'] or 'Não informado'}"
        )

        st.write(
            f"**Situação:** {esmalte['status']}"
        )

        if esmalte["favorito"]:
            st.markdown("💗 Este esmalte está nos favoritos!")


# =========================================================
# TELA PRINCIPAL DO SORTEADOR
# =========================================================

def render_sorteador():

    st.title("Sorteador de Esmaltes 🎡")

    st.write(
        "Está em dúvida sobre qual cor usar? "
        "Deixe a sorte escolher por você! ♡"
    )

    st.divider()

    # -----------------------------------------------------
    # MODO DE SORTEIO
    # -----------------------------------------------------

    modo = st.radio(
        "Como deseja sortear?",
        [
            "Sorteio simples 🎀",
            "Sorteio com filtros 💗"
        ],
        horizontal=True,
        key="modo_sorteador"
    )

    marca_id = None
    cor_id = None
    acabamento_id = None
    favoritos = False
    status = "Tenho"

    # -----------------------------------------------------
    # FILTROS AVANÇADOS
    # -----------------------------------------------------

    if modo == "Sorteio com filtros 💗":

        st.subheader("Personalize seu sorteio")

        marcas = buscar_opcoes("marcas")
        cores = buscar_opcoes("cores")
        acabamentos = buscar_opcoes("acabamentos")

        col1, col2 = st.columns(2)

        marca = col1.selectbox(
            "Marca",
            options=[None] + marcas,
            format_func=lambda x: (
                "Todas as marcas" if x is None else x["nome"]
            )
        )

        cor = col2.selectbox(
            "Cor",
            options=[None] + cores,
            format_func=lambda x: (
                "Todas as cores" if x is None else x["nome"]
            )
        )

        acabamento = col1.selectbox(
            "Acabamento",
            options=[None] + acabamentos,
            format_func=lambda x: (
                "Todos os acabamentos" if x is None else x["nome"]
            )
        )

        status = col2.selectbox(
            "Situação do esmalte",
            [
                "Tenho",
                "Está acabando",
                "Acabou",
                "Emprestado",
                "Todos"
            ]
        )

        favoritos = st.checkbox(
            "Sortear somente meus esmaltes favoritos 💗"
        )

        marca_id = marca["id"] if marca else None
        cor_id = cor["id"] if cor else None
        acabamento_id = (
            acabamento["id"] if acabamento else None
        )

    # -----------------------------------------------------
    # CARREGAR ESMALTES
    # -----------------------------------------------------

    esmaltes = buscar_esmaltes(
        marca=marca_id,
        cor=cor_id,
        acabamento=acabamento_id,
        favoritos=favoritos,
        status=status
    )

    st.divider()

    st.markdown(
        f"**Esmaltes disponíveis para o sorteio:** {len(esmaltes)}"
    )

    if not esmaltes:

        st.warning(
            "Não encontramos esmaltes com esses filtros. "
            "Tente selecionar outras opções."
        )

        return

    # -----------------------------------------------------
    # BOTÃO DE SORTEIO
    # -----------------------------------------------------

    st.markdown(
        """
        <div style="text-align:center;padding:10px;">
            <div style="font-size:48px;">🎡</div>
            <div style="
                color:#c96591;
                font-size:16px;
                font-weight:bold;
            ">
                Preparada para descobrir sua próxima cor?
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button(
        "🎀 GIRAR A ROLETA!",
        type="primary",
        use_container_width=True
    ):

        resultado = random.choice(esmaltes)

        animar_sorteio(esmaltes, resultado)

        st.session_state["resultado_sorteador"] = resultado

    # -----------------------------------------------------
    # RESULTADO SALVO NA SESSÃO
    # -----------------------------------------------------

    resultado_salvo = st.session_state.get(
        "resultado_sorteador"
    )

    if resultado_salvo:

        # Verifica se o resultado ainda pertence
        # ao conjunto atual de filtros.
        ids_disponiveis = {
            esmalte["id"] for esmalte in esmaltes
        }

        if resultado_salvo["id"] in ids_disponiveis:

            exibir_resultado(resultado_salvo)

        else:

            st.session_state.pop(
                "resultado_sorteador",
                None
            )
