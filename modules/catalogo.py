import streamlit as st
from pathlib import Path
from database.db import fetch_all, execute
from services.imagem_service import excluir_imagem

def render_catalogo():
    st.title("Meu catálogo ♡")
    marcas = fetch_all("SELECT id, nome FROM marcas ORDER BY nome")
    cores = fetch_all("SELECT id, nome FROM cores ORDER BY nome")
    c1, c2, c3 = st.columns(3)
    busca = c1.text_input("Pesquisar por nome")
    marca_id = c2.selectbox("Marca", [0] + [m["id"] for m in marcas],
                            format_func=lambda x: "Todas as marcas" if x == 0 else next(m["nome"] for m in marcas if m["id"] == x))
    cor_id = c3.selectbox("Cor", [0] + [c["id"] for c in cores],
                          format_func=lambda x: "Todas as cores" if x == 0 else next(c["nome"] for c in cores if c["id"] == x))
    query = """SELECT e.*, m.nome AS marca, c.nome AS cor, a.nome AS acabamento
               FROM esmaltes e LEFT JOIN marcas m ON m.id=e.marca_id
               LEFT JOIN cores c ON c.id=e.cor_id
               LEFT JOIN acabamentos a ON a.id=e.acabamento_id WHERE 1=1"""
    params = []
    if busca:
        query += " AND e.nome LIKE ?"; params.append(f"%{busca}%")
    if marca_id:
        query += " AND e.marca_id = ?"; params.append(marca_id)
    if cor_id:
        query += " AND e.cor_id = ?"; params.append(cor_id)
    query += " ORDER BY e.nome COLLATE NOCASE"
    itens = fetch_all(query, params)
    st.caption(f"🎀 {len(itens)} esmalte(s) na sua busca")
    if not itens:
        st.info("Nenhum esmalte encontrado. Use 'Cadastrar esmalte' para adicionar o primeiro.")
        return
    cols = st.columns(3)
    for i, item in enumerate(itens):
        with cols[i % 3]:
            with st.container(border=True):
                foto = Path(item["imagem"]) if item["imagem"] else None
                if foto and foto.exists():
                    st.image(str(foto), use_container_width=True)
                else:
                    st.markdown("### 💅")
                st.subheader(item["nome"])
                st.caption(" • ".join(x for x in [item["marca"], item["cor"], item["acabamento"]] if x) or "Sem detalhes")
                st.write(f"**Situação:** {item['status']}")
                if item["favorito"]:
                    st.caption("⭐ Favorito")
                with st.expander("Detalhes e edição"):
                    novo_status = st.selectbox("Situação", ["Tenho", "Está acabando", "Acabou", "Emprestado"],
                                               index=["Tenho", "Está acabando", "Acabou", "Emprestado"].index(item["status"]),
                                               key=f"status_{item['id']}")
                    novo_fav = st.checkbox("Favorito", value=bool(item["favorito"]), key=f"fav_{item['id']}")
                    novas_obs = st.text_area("Observações", value=item["observacoes"] or "", key=f"obs_{item['id']}")
                    if st.button("Salvar alterações", key=f"save_{item['id']}"):
                        execute("UPDATE esmaltes SET status=?, favorito=?, observacoes=? WHERE id=?",
                                (novo_status, int(novo_fav), novas_obs, item["id"]))
                        st.success("Alterações salvas.")
                        st.rerun()
                    confirmar = st.checkbox("Confirmo que quero excluir", key=f"confirm_{item['id']}")
                    if st.button("Excluir esmalte", key=f"del_{item['id']}", disabled=not confirmar):
                        execute("DELETE FROM esmaltes WHERE id=?", (item["id"],))
                        excluir_imagem(item["imagem"])
                        st.success("Esmalte excluído.")
                        st.rerun()
