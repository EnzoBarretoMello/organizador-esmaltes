import streamlit as st
from database.db import fetch_all

def render_dashboard():
    st.title("Minha coleção ♡")
    st.caption("Todas as suas cores favoritas reunidas em um só lugar.")
    dados = fetch_all("""SELECT COUNT(*) total,
                         SUM(CASE WHEN favorito=1 THEN 1 ELSE 0 END) favoritos,
                         SUM(CASE WHEN status='Está acabando' THEN 1 ELSE 0 END) acabando
                         FROM esmaltes""")[0]
    a,b,c = st.columns(3)
    a.metric("Esmaltes cadastrados", dados["total"] or 0)
    b.metric("Favoritos", dados["favoritos"] or 0)
    c.metric("Estão acabando", dados["acabando"] or 0)
    st.subheader("Coleção por marca")
    marcas = fetch_all("""SELECT COALESCE(m.nome, 'Sem marca') marca, COUNT(*) quantidade
                          FROM esmaltes e LEFT JOIN marcas m ON m.id=e.marca_id
                          GROUP BY marca ORDER BY quantidade DESC""")
    if marcas:
        st.bar_chart({r["marca"]: r["quantidade"] for r in marcas})
    else:
        st.info("Sua coleção ainda está vazia. Cadastre seu primeiro esmalte!")
    recentes = fetch_all("SELECT nome, criado_em FROM esmaltes ORDER BY id DESC LIMIT 5")
    if recentes:
        st.subheader("Adicionados recentemente")
        for item in recentes:
            st.write(f"• **{item['nome']}** — {item['criado_em']}")
