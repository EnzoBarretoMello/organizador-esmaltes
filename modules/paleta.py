import streamlit as st
from database.db import fetch_all

def render_paleta():
    st.title("Paleta de cores 🎀")
    cores = fetch_all("""SELECT c.nome, c.codigo_hex, COUNT(e.id) quantidade
                         FROM cores c LEFT JOIN esmaltes e ON e.cor_id=c.id
                         GROUP BY c.id ORDER BY c.nome""")
    if not cores:
        st.info("Cadastre algumas cores nas Configurações para montar sua paleta. ♡")
        return
    cols = st.columns(4)
    for i, cor in enumerate(cores):
        with cols[i % 4]:
            with st.container(border=True):
                if cor["codigo_hex"]:
                    st.markdown(f'<div style="height:65px;border-radius:10px;background:{cor["codigo_hex"]};border:1px solid #ddd"></div>', unsafe_allow_html=True)
                st.write(f"**{cor['nome']}**")
                st.caption(f"{cor['quantidade']} esmalte(s)")
