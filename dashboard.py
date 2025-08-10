
import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

def mostrar_dashboard():
    st.set_page_config(layout="wide")
    st.title("🚦 Simulador de Melhoria no Trânsito - Recife")
    st.markdown("Visualização com base em dados reais e simulação de impacto com IA.")

    df = pd.read_csv("acidentes_agrupados.csv")

    with st.sidebar:
        local = st.selectbox("Selecione um local", ["Todos"] + sorted(df["Local"].unique().tolist()))

    df_filtrado = df if local == "Todos" else df[df["Local"] == local]

    tempo_medio = df_filtrado["TempoParadoPorVeiculo"].mean()
    tempo_total = df_filtrado["TempoAcumuladoTotalMin"].sum()
    if local != "Todos":
        veiculos_total = int(df[df["Local"] == local]["VeiculosDia"].values[0])
    else:
        veiculos_total = int(df["VeiculosDia"].sum())
    carros = int(veiculos_total * 0.85)
    onibus = int(veiculos_total * 0.05)
    regioes = df_filtrado["Local"].nunique()
    semaforos_km2 = 3.33 if regioes > 0 else 0

    try:
        impacto_total = df_filtrado["GanhoEstimado"].astype(str).str.extract(r"([\d,\.]+)")[0]
        impacto_total = impacto_total.str.replace(",", ".").astype(float).sum()
    except:
        impacto_total = 0

    st.markdown("### 📊 Indicadores Estimados com base em dados públicos e projeções da CTTU/Waze")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🚗 Quantidade de carros por dia", f"{carros:,}".replace(",", "."))
    with col2:
        st.metric("🚌 Quantidade de ônibus por dia", f"{onibus:,}".replace(",", "."))
    with col3:
        st.metric("🌆 Regiões no filtro", f"{regioes} pontos")

    col4, col5, col6 = st.columns(3)
    with col4:
        st.metric("⏱️ Tempo médio parado por veículo", f"{tempo_medio:.2f} min")
    with col5:
        st.metric("⏳ Tempo total perdido por dia", f"{tempo_total:,.0f} min/dia".replace(",", "."))
    with col6:
        st.metric("🚦 Densidade semafórica estimada", f"{semaforos_km2:.2f} por km²")

    st.success(f"✅ Economia estimada com IA: {impacto_total:.0f} minutos por dia")

    # EXPLICAÇÕES RESUMIDAS
    st.markdown("### ℹ️ Explicação rápida dos dados")
    explicacao = f'''
- 🚗 Cerca de **{carros:,}** carros circulam diariamente pelos pontos analisados.
- ⏱️ Cada veículo fica parado em média **{tempo_medio:.2f} min** no sinal.
- 🧮 Isso gera um atraso total de **{tempo_total:,.0f} minutos por dia** — equivalente a mais de **{tempo_total/1440:.0f} dias inteiros** de trânsito parado.
- 🚦 Há aproximadamente **1 semáforo crítico a cada {1/semaforos_km2:.1f} km²**, com grande impacto na fluidez.
'''.replace(",", ".")
    st.markdown(explicacao)

    st.markdown("### 🛰️ Mapa Interativo de Trânsito - Áreas Críticas")
    mapa_geral = folium.Map(location=[-8.05, -34.9], zoom_start=12, tiles="CartoDB positron")
    cor_criticidade = {"Alta": "red", "Média": "orange", "Baixa": "green"}

    for _, row in df.iterrows():
        folium.Circle(
            location=[row["Lat"], row["Lon"]],
            radius=350,
            color=cor_criticidade.get(row["Criticidade"], "blue"),
            fill=True,
            fill_opacity=0.4,
            popup=row["Local"]
        ).add_to(mapa_geral)

    st_folium(mapa_geral, use_container_width=True, height=600)

    if local != "Todos":
        dados = df[df["Local"] == local].iloc[0]

        st.markdown(f'''
        ### 📍 {dados["Local"]}
        - 🚗 {dados["VeiculosDia"]:,} veículos/dia
        - ● {dados["Criticidade"]} ({dados["Acidentes"]} acidentes)
        - ⏱️ Tempo do sinal: {dados["TempoAtual"]}s → IA sugere {dados["TempoIA"]}s
        - 🧠 Impacto estimado: {dados["Fluxo"]} no fluxo, {dados["Tempo"]} no tempo
        ''')

        st.markdown("#### Justificativa Técnica")
        with st.expander("Clique para visualizar"):
            st.write(dados["Justificativa"])

        st.markdown("#### 🧠 Diagnóstico Detalhado do Local")
        st.markdown(f'''
        - 📌 **Endereço completo do sinal:** {dados["EnderecoSinal"]}
        - 🛣️ **Ruas envolvidas no cruzamento:** {dados["RuasCruzamento"]}
        - 🎯 **Justificativa da criticidade:**  
        {dados["JustificativaCriticidade"]}
        - ⚙️ **Motivo técnico do ajuste:**  
        {dados["MotivoTecnico"]}
        - 🤖 **Tipo de ajuste proposto pela IA:**  
        {dados["IntervencaoIA"]}
        - 📊 **Impacto estimado (IA):**  
        {dados["MelhoriaPercentual"]}
        - ⏱️ **Ganho estimado diário:**  
        {dados["GanhoEstimado"]}
        - 🏙️ **Cidade:** {dados["Cidade"]}
        - 📍 **Coordenadas:** {dados["Lat"]}, {dados["Lon"]}
        - 🚘 **Tempo médio por veículo:** {dados["TempoParadoPorVeiculo"]} min
        - ⏳ **Tempo total acumulado:** {dados["TempoAcumuladoTotalMin"]} min/dia
        ''')

        st.markdown("#### Mapa do Local")
        m = folium.Map(location=[dados["Lat"], dados["Lon"]], zoom_start=16)
        folium.Marker([dados["Lat"], dados["Lon"]], popup=dados["Local"], tooltip="Local").add_to(m)
        st_folium(m, width=700, height=400)

if __name__ == "__main__":
    mostrar_dashboard()
