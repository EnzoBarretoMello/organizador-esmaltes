
import streamlit as st
import streamlit.components.v1 as components
import importlib
import inspect

from database.db import init_db


# ==========================================
# CONFIGURAÇÃO DA PÁGINA
# ==========================================

st.set_page_config(
    page_title="Meu Acervo de Esmaltes",
    page_icon="💅",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# INICIALIZAÇÃO DO BANCO DE DADOS
# ==========================================

init_db()


# ==========================================
# REGISTRO DO PWA
# ==========================================

components.html(
    """
    <script>
        const appWindow = window.parent;

        // Adiciona o Manifest à página principal
        const doc = appWindow.document;

        if (!doc.querySelector('link[rel="manifest"]')) {
            const manifest = doc.createElement('link');
            manifest.rel = 'manifest';
            manifest.href = '/app/static/manifest.json';
            doc.head.appendChild(manifest);
        }

        // Registra o Service Worker
        if ('serviceWorker' in appWindow.navigator) {
            appWindow.navigator.serviceWorker.register(
                '/service-worker.js',
                { scope: '/' }
            )
            .then(registration => {
                console.log(
                    'Service Worker registrado:',
                    registration.scope
                );
            })
            .catch(error => {
                console.error(
                    'Erro ao registrar Service Worker:',
                    error
                );
            });
        }
    </script>
    """,
    height=0
)


# ==========================================
# MENU DE NAVEGAÇÃO
# ==========================================

st.sidebar.title("🎀 Meu Acervo")
st.sidebar.caption("Seu cantinho especial de esmaltes ♡")

paginas = {
    "Minha coleção": "dashboard",
    "Cadastrar esmalte": "cadastro",
    "Meu catálogo": "catalogo",
    "Lista de desejos": "lista_desejos",
    "Sorteador": "sorteador",
    "Paleta de cores": "paleta",
    "Configurações": "configuracoes"
}

pagina_selecionada = st.sidebar.radio(
    "Navegação",
    list(paginas.keys())
)


# ==========================================
# CARREGAMENTO DAS PÁGINAS
# ==========================================

def carregar_pagina(nome_modulo):

    try:
        modulo = importlib.import_module(
            f"modules.{nome_modulo}"
        )

        funcoes = [
            funcao
            for nome, funcao in inspect.getmembers(
                modulo,
                inspect.isfunction
            )
            if nome.startswith("render_")
            and funcao.__module__ == modulo.__name__
        ]

        if not funcoes:
            st.error(
                f"Nenhuma função render_ encontrada "
                f"em modules/{nome_modulo}.py"
            )
            return

        funcoes[0]()

    except Exception as erro:
        st.error(
            f"Não foi possível carregar a página: {erro}"
        )
        st.exception(erro)


# ==========================================
# EXIBIÇÃO DA PÁGINA SELECIONADA
# ==========================================

modulo_selecionado = paginas[pagina_selecionada]

carregar_pagina(modulo_selecionado)


# ==========================================
# RODAPÉ
# ==========================================

st.sidebar.divider()

st.sidebar.caption(
    "Feito com carinho ♡"
)

st.sidebar.caption(
    "Meu Acervo de Esmaltes 🎀"
)
