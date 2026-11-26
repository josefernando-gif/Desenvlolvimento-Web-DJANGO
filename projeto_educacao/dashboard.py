from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
CSV_FINAL = BASE_DIR / "escolas_brasil_ideb_completo.csv"
CENTROIDES_UF = {
    "AC": (-9.02, -70.81), "AL": (-9.57, -36.78), "AP": (1.41, -51.77),
    "AM": (-3.47, -65.10), "BA": (-12.96, -41.70), "CE": (-5.20, -39.53),
    "DF": (-15.80, -47.86), "ES": (-19.19, -40.34), "GO": (-15.98, -49.86),
    "MA": (-5.42, -45.44), "MT": (-12.64, -55.42), "MS": (-20.51, -54.54),
    "MG": (-18.51, -44.55), "PA": (-3.79, -52.48), "PB": (-7.24, -36.78),
    "PR": (-24.89, -51.55), "PE": (-8.38, -37.86), "PI": (-7.72, -42.73),
    "RJ": (-22.25, -42.66), "RN": (-5.81, -36.59), "RS": (-30.17, -53.50),
    "RO": (-10.83, -63.34), "RR": (2.05, -61.40), "SC": (-27.25, -50.43),
    "SP": (-22.19, -48.79), "SE": (-10.57, -37.45), "TO": (-10.25, -48.25),
}


@st.cache_data(show_spinner="Carregando dados educacionais...")
def carregar_dados() -> pd.DataFrame:
    arquivos = [CSV_FINAL, *BASE_DIR.parent.glob("*.csv")]
    arquivo = next((item for item in arquivos if item.exists()), None)
    if arquivo is None:
        raise FileNotFoundError(
            f"CSV não encontrado. Execute processar_dados.py primeiro. Esperado: {CSV_FINAL}"
        )
    return pd.read_csv(arquivo, sep=";", encoding="utf-8-sig", low_memory=False)


st.set_page_config(page_title="Ranking IDEB Brasil", page_icon="🇧🇷", layout="wide")
st.title("🇧🇷 Ranking IDEB – Escolas do Brasil")

try:
    dados = carregar_dados()
except (FileNotFoundError, pd.errors.EmptyDataError) as erro:
    st.error(str(erro))
    st.stop()

colunas_ideb = [coluna for coluna in dados.columns if coluna.startswith("IDEB_")]
if not colunas_ideb:
    st.warning("Nenhuma coluna IDEB foi carregada. Verifique os downloads e execute processar_dados.py.")
    st.stop()

with st.sidebar:
    st.header("Filtros")
    ufs = sorted(dados["SG_UF"].dropna().astype(str).unique()) if "SG_UF" in dados else []
    uf_selecionadas = st.multiselect("UF", ufs, default=ufs)
    municipios_base = dados[dados["SG_UF"].astype(str).isin(uf_selecionadas)] if uf_selecionadas else dados
    municipios = sorted(municipios_base["NO_MUNICIPIO"].dropna().astype(str).unique()) if "NO_MUNICIPIO" in dados else []
    municipio_selecionados = st.multiselect("Município", municipios)
    coluna_ideb = st.selectbox("Coluna IDEB", colunas_ideb, index=0)
    valores = pd.to_numeric(dados[coluna_ideb], errors="coerce").dropna()
    nota_minima = float(valores.min()) if not valores.empty else 0.0
    nota_maxima = float(valores.max()) if not valores.empty else 10.0
    if nota_maxima <= nota_minima:
        nota_maxima = nota_minima + 0.1
    nota_filtro = st.slider("Nota mínima", nota_minima, nota_maxima, nota_minima)

    filtros_extra = [
        coluna for coluna in ("TP_DEPENDENCIA", "TP_LOCALIZACAO")
        if coluna in dados.columns and dados[coluna].nunique(dropna=True) > 1
    ]
    valores_extra: dict[str, list[str]] = {}
    for coluna in filtros_extra:
        opcoes = sorted(dados[coluna].dropna().astype(str).unique())
        valores_extra[coluna] = st.multiselect(coluna.replace("_", " ").title(), opcoes)

filtrado = dados.copy()
if uf_selecionadas and "SG_UF" in filtrado:
    filtrado = filtrado[filtrado["SG_UF"].astype(str).isin(uf_selecionadas)]
if municipio_selecionados and "NO_MUNICIPIO" in filtrado:
    filtrado = filtrado[filtrado["NO_MUNICIPIO"].astype(str).isin(municipio_selecionados)]
for coluna, selecao in valores_extra.items():
    if selecao:
        filtrado = filtrado[filtrado[coluna].astype(str).isin(selecao)]
filtrado[coluna_ideb] = pd.to_numeric(filtrado[coluna_ideb], errors="coerce")
filtrado = filtrado[filtrado[coluna_ideb] >= nota_filtro]

abas = st.tabs(["Ranking", "Por Estado", "Distribuição", "Mapa", "Tabela Completa", "Explorar"])

with abas[0]:
    st.subheader(f"20 melhores escolas · {coluna_ideb}")
    top = filtrado.dropna(subset=[coluna_ideb]).nlargest(20, coluna_ideb)
    campos = [coluna for coluna in ("CO_ENTIDADE", "NO_ENTIDADE", "SG_UF", "NO_MUNICIPIO", coluna_ideb) if coluna in top]
    st.dataframe(top[campos], use_container_width=True, hide_index=True)
    if not top.empty:
        top = top.copy()
        top["ESCOLA"] = top["NO_ENTIDADE"].fillna(top["CO_ENTIDADE"]).astype(str)
        fig = px.bar(top, x=coluna_ideb, y="ESCOLA", color="SG_UF" if "SG_UF" in top else None,
                     orientation="h", hover_data=[c for c in ("NO_MUNICIPIO", "CO_ENTIDADE") if c in top])
        fig.update_layout(yaxis={"categoryorder": "total ascending"}, height=650)
        st.plotly_chart(fig, use_container_width=True)

with abas[1]:
    st.subheader("Média do IDEB por estado")
    por_uf = filtrado.dropna(subset=[coluna_ideb]).groupby("SG_UF", as_index=False)[coluna_ideb].mean().sort_values(coluna_ideb, ascending=False) if "SG_UF" in filtrado else pd.DataFrame()
    if not por_uf.empty:
        st.plotly_chart(px.bar(por_uf, x="SG_UF", y=coluna_ideb, color=coluna_ideb, color_continuous_scale="Tealgrn"), use_container_width=True)
    else:
        st.info("Não há dados estaduais para os filtros atuais.")

with abas[2]:
    st.subheader("Distribuição das notas")
    notas = filtrado.dropna(subset=[coluna_ideb])
    if not notas.empty:
        hist, box = st.columns(2)
        hist.plotly_chart(px.histogram(notas, x=coluna_ideb, nbins=20, color_discrete_sequence=["#167d8d"]), use_container_width=True)
        if "SG_UF" in notas:
            box.plotly_chart(px.box(notas, x="SG_UF", y=coluna_ideb, color="SG_UF"), use_container_width=True)
        else:
            box.info("A coluna UF não está disponível nesta base.")
    else:
        st.info("Não há notas para os filtros atuais.")

with abas[3]:
    st.subheader("Média do IDEB por UF")
    por_uf = filtrado.dropna(subset=[coluna_ideb]).groupby("SG_UF", as_index=False)[coluna_ideb].mean() if "SG_UF" in filtrado else pd.DataFrame()
    if not por_uf.empty:
        por_uf["latitude"] = por_uf["SG_UF"].map(lambda uf: CENTROIDES_UF.get(uf, (None, None))[0])
        por_uf["longitude"] = por_uf["SG_UF"].map(lambda uf: CENTROIDES_UF.get(uf, (None, None))[1])
        por_uf = por_uf.dropna(subset=["latitude", "longitude"])
        fig = px.scatter_geo(por_uf, lat="latitude", lon="longitude", color=coluna_ideb,
                             size=coluna_ideb, hover_name="SG_UF", hover_data={"latitude": False, "longitude": False},
                             color_continuous_scale="Tealgrn", scope="south america")
        fig.update_geos(fitbounds="locations", visible=False, showcountries=True, countrycolor="#89939b")
        fig.update_layout(height=600, margin={"l": 0, "r": 0, "t": 20, "b": 0})
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Visualização geográfica por ponto central de cada UF; o tamanho e a cor representam a média do IDEB.")
    else:
        st.info("Não há dados geográficos para os filtros atuais.")

with abas[4]:
    st.subheader(f"{len(filtrado):,} escolas nos filtros atuais")
    st.dataframe(filtrado, use_container_width=True, hide_index=True)
    st.download_button("Baixar CSV filtrado", filtrado.to_csv(index=False, sep=";", encoding="utf-8-sig"),
                       file_name="escolas_brasil_ideb_filtrado.csv", mime="text/csv")

with abas[5]:
    st.subheader("Exploração combinada")
    dimensoes = [coluna for coluna in dados.columns if coluna not in colunas_ideb + ["RANKING_GERAL"] and dados[coluna].nunique(dropna=True) <= 500]
    if not dimensoes:
        st.info("Não há dimensões categóricas disponíveis para explorar.")
    else:
        controles = st.columns(3)
        tipo_grafico = controles[0].selectbox("Gráfico", ["Barras", "Pizza", "Linhas"])
        eixo = controles[1].selectbox("Agrupar por", dimensoes, index=dimensoes.index("SG_UF") if "SG_UF" in dimensoes else 0)
        cor = controles[2].selectbox("Separar por (opcional)", ["Nenhum", *[d for d in dimensoes if d != eixo]])
        medida = st.selectbox("Medida", ["Média da nota", "Quantidade de escolas"])
        exploracao = filtrado.copy()
        exploracao[coluna_ideb] = pd.to_numeric(exploracao[coluna_ideb], errors="coerce")
        agrupadores = [eixo] + ([cor] if cor != "Nenhum" else [])
        if medida == "Média da nota":
            resumo = exploracao.groupby(agrupadores, dropna=False)[coluna_ideb].mean().reset_index(name="Valor")
            resumo = resumo.dropna(subset=["Valor"])
        else:
            resumo = exploracao.groupby(agrupadores, dropna=False).size().reset_index(name="Valor")
        if resumo.empty:
            st.info("Não há dados para a combinação selecionada.")
        else:
            if tipo_grafico == "Barras":
                fig = px.bar(resumo, x=eixo, y="Valor", color=None if cor == "Nenhum" else cor, barmode="group")
            elif tipo_grafico == "Pizza":
                fig = px.pie(resumo, names=eixo, values="Valor", color=None if cor == "Nenhum" else cor)
            else:
                fig = px.line(resumo, x=eixo, y="Valor", color=None if cor == "Nenhum" else cor, markers=True)
            st.plotly_chart(fig, use_container_width=True)
