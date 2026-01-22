import streamlit as st
import requests
import pandas as pd
import os
import pydeck as pdk

API_BASE = os.getenv("BACKEND_BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="KávéSpot", layout="wide")
st.title("☕ KávéSpot – Olcsó Kávé Figyelő")

tab1, tab2, tab3 = st.tabs(["Új észlelés", "Térkép & Lista", "Statisztikák"])

# --- TAB 1: ÚJ ÉSZLELÉS ---
with tab1:
    col1, col2 = st.columns(2)
    scity = col1.text_input("Város", value="Eger", key="input_city")
    sq = col2.text_input("Bolt/Kávézó neve", value="", key="input_shop")

    if st.button("Keresés"):
        r = requests.get(f"{API_BASE}/search-shops", params={"city": scity, "query": sq})
        if r.status_code == 200:
            st.session_state["results"] = r.json().get("results", [])

    for s in st.session_state.get("results", []):
        with st.expander(f"{s['name']} ({s['address']})"):
            c_brand = st.text_input("Márka (pl. Tchibo)", key=f"brand_{s['poi_id']}")
            ctype = st.selectbox("Típus", ["Szemes", "Őrölt", "Kapszulás"], key=f"t_{s['poi_id']}")
            p = st.number_input("Ár (Ft)", min_value=100, step=100, key=f"p_{s['poi_id']}")
            w = st.selectbox("Gramm", [250, 500, 1000], index=2, key=f"w_{s['poi_id']}")
            if st.button("Rögzítés", key=f"b_{s['poi_id']}"):
                payload = {
                    "city": scity, "shop_name": s['name'], "address": s['address'],
                    "coffee_brand": c_brand, "coffee_type": ctype,
                    "price": p, "weight_gram": w, "lat": s['lat'], "lon": s['lon']
                }
                requests.post(f"{API_BASE}/observations", json=payload)
                st.success("Mentve!")

# --- TAB 2: TÉRKÉP ÉS LISTA (SZINKRONIZÁLT SZŰRÉS) ---
with tab2:
    st.subheader("📍 Kávé-Térkép")
    col_f1, col_f2 = st.columns(2)
    filter_city = col_f1.text_input("Szűrés városra", value="")
    only_favs = col_f2.checkbox("Csak a kedvencek ⭐")

    # Lapozás kezelése session_state-el
    if "list_limit" not in st.session_state:
        st.session_state.list_limit = 20

    # Adatok lekérése
    params = {"city": filter_city} if filter_city else {}
    obs_res = requests.get(f"{API_BASE}/observations", params=params)

    if obs_res.status_code == 200:
        obs_list = obs_res.json()
        if only_favs:
            obs_list = [o for o in obs_list if o.get("is_favorite")]

        if obs_list:

            df = pd.DataFrame(obs_list)
            view = pdk.ViewState(latitude=47.16, longitude=19.50, zoom=7)
            layer = pdk.Layer("ScatterplotLayer", data=df, get_position="[lon, lat]",
                              get_color="[200, 30, 0, 160]", get_radius=2500, pickable=True)
            st.pydeck_chart(pdk.Deck(map_provider="carto", map_style="dark", initial_view_state=view,
                                     layers=[layer], tooltip={"text": "{shop_name}\n{price} Ft"}))

            st.divider()

            current_obs = obs_list[:st.session_state.list_limit]

            for o in current_obs:
                brand = o.get('coffee_brand') or "Kávé"
                up = int((o['price'] / o['weight_gram']) * 1000)
                fav = "⭐" if o['is_favorite'] else "☆"

                with st.expander(f"{fav} {o['city']} | {brand} - {o['shop_name']} ({up} Ft/kg)"):
                    st.write(f"📍 Cím: {o['address']} | 📅 Dátum: {o['observed_at'][:10]}")
                    c1, c2 = st.columns(2)
                    if c1.button("⭐" if o['is_favorite'] else "☆", key=f"f_{o['id']}"):
                        requests.patch(f"{API_BASE}/observations/{o['id']}/favorite")
                        st.rerun()
                    if c2.button("🗑️", key=f"d_{o['id']}"):
                        requests.delete(f"{API_BASE}/observations/{o['id']}")
                        st.rerun()

            if len(obs_list) > st.session_state.list_limit:
                if st.button(f"További 20 betöltése"):
                    st.session_state.list_limit += 20
                    st.rerun()

with tab3:
    st.subheader("📊 Statisztikák")
    stat_city = st.text_input("Város szűrése (Hagyd üresen az Országoshoz)", value="", key="stat_city_input")

    t_res = requests.get(f"{API_BASE}/stats/top-5", params={"city": stat_city} if stat_city else {})
    if t_res.status_code == 200:
        top_data = t_res.json()
        if top_data:
            st.write(f"### 🏆 Top 5 ajánlat {f'({stat_city})' if stat_city else 'Országosan'}")
            st.dataframe(pd.DataFrame(top_data), hide_index=True, use_container_width=True)

    st.divider()
    cl, cr = st.columns(2)

    if stat_city:
        s_res = requests.get(f"{API_BASE}/stats/shop-averages", params={"city": stat_city})
        if s_res.status_code == 200:
            df_s = pd.DataFrame(s_res.json())
            if not df_s.empty:
                cl.write(f"**Átlagár boltonként: {stat_city}**")
                cl.bar_chart(df_s.set_index("name"))
            else:
                cl.info("Nincs adat a boltokhoz.")
        cr.info(f"Városi szűrés aktív: {stat_city}\n"
                f"Országos szűréshez töröld a várost és nyomj egy Entert!")
    else:
        c_res = requests.get(f"{API_BASE}/stats/city-averages")
        if c_res.status_code == 200:
            df_c = pd.DataFrame(c_res.json())
            if not df_c.empty:
                cl.write("**Átlagár városonként**")
                cl.bar_chart(df_c.set_index("name"))

        b_res = requests.get(f"{API_BASE}/stats/brand-averages")
        if b_res.status_code == 200:
            df_b = pd.DataFrame(b_res.json())
            if not df_b.empty:
                cr.write("**Átlagár márkánként**")
                cr.bar_chart(df_b.set_index("name"))

    st.divider()
    tr_res = requests.get(f"{API_BASE}/stats/price-trend")
    if tr_res.status_code == 200:
        df_tr = pd.DataFrame(tr_res.json())
        if not df_tr.empty:
            st.write("### 📈 Áralakulás trendje")
            st.line_chart(df_tr.set_index("date"))