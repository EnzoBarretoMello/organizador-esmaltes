import streamlit as st
import pandas as pd
from database.db import fetch_all, execute, DB_PATH
from pathlib import Path
import shutil

def render_configuracoes():
    st.title("Configurações 🎀")
    st.write("Deixe seu acervo organizado do jeitinho que você gosta. ♡")
    for tabela, titulo, tem_cor in [("marcas","Marcas",False),("cores","Cores",True),("acabamentos","Acabamentos",False)]:
        with st.expander(titulo, expanded=(tabela=="marcas")):
            with st.form(f"form_{tabela}"):
                nome = st.text_input(f"Nome de {titulo.lower()}", key=f"nome_{tabela}")
                hex_cor = st.color_picker("Cor de referência", "#D889A8") if tem_cor else None
                enviar = st.form_submit_button("Adicionar")
            if enviar:
                if not nome.strip():
                    st.error("Digite um nome.")
                else:
                    try:
                        if tem_cor:
                            execute("INSERT INTO cores(nome,codigo_hex) VALUES (?,?)",(nome.strip(),hex_cor))
                        else:
                            execute(f"INSERT INTO {tabela}(nome) VALUES (?)",(nome.strip(),))
                        st.success(f"{titulo[:-1] if titulo.endswith('s') else titulo} adicionada.")
                        st.rerun()
                    except Exception:
                        st.warning("Esse nome já existe ou não pôde ser cadastrado.")
            itens = fetch_all(f"SELECT id,nome FROM {tabela} ORDER BY nome")
            for item in itens:
                st.write(f"• {item['nome']}")
    st.divider()