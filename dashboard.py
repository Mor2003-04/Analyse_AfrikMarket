# -*- coding: utf-8 -*-
"""
Dashboard interactif Streamlit - Projet AfriMarket
Lancement : streamlit run dashboard.py
"""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from data_pipeline import load_clean_dataset

st.set_page_config(
    page_title="AfriMarket — Dashboard Direction",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def get_data():
    return load_clean_dataset()


df = get_data()

# ----------------------------------------------------------------------------
# Sidebar : filtres
# ----------------------------------------------------------------------------
st.sidebar.title("🔎 Filtres")

date_min, date_max = df["date_commande"].min(), df["date_commande"].max()
date_range = st.sidebar.date_input(
    "Période", value=(date_min, date_max), min_value=date_min, max_value=date_max
)

villes = st.sidebar.multiselect("Ville", sorted(df["ville"].unique()), default=list(df["ville"].unique()))
categories = st.sidebar.multiselect("Catégorie", sorted(df["categorie"].unique()), default=list(df["categorie"].unique()))
canaux = st.sidebar.multiselect("Canal marketing", sorted(df["canal_marketing"].unique()), default=list(df["canal_marketing"].unique()))
statuts = st.sidebar.multiselect("Statut commande", sorted(df["statut_commande"].unique()), default=list(df["statut_commande"].unique()))

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    start_date, end_date = date_min, date_max

mask = (
    df["ville"].isin(villes)
    & df["categorie"].isin(categories)
    & df["canal_marketing"].isin(canaux)
    & df["statut_commande"].isin(statuts)
    & df["date_commande"].between(start_date, end_date)
)
dff = df[mask]

st.sidebar.markdown("---")
st.sidebar.caption(f"{len(dff):,} commandes sélectionnées sur {len(df):,}")

# ----------------------------------------------------------------------------
# En-tête et KPI
# ----------------------------------------------------------------------------
st.title("📊 AfriMarket — Dashboard Stratégique")
st.caption("Analyse du chiffre d'affaires, de la rentabilité, des villes, du marketing et des clients")

if dff.empty:
    st.warning("Aucune commande ne correspond aux filtres sélectionnés.")
    st.stop()

ca_total = dff["chiffre_affaires"].sum()
profit_total = dff["profit_net"].sum()
panier_moyen = dff.loc[dff["statut_commande"] != "Annulée", "chiffre_affaires"].mean()
taux_annulation = dff["indicateur_annulation"].mean()
taux_retour = dff["indicateur_retour"].mean()
nb_clients = dff["id_client"].nunique()

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Chiffre d'affaires", f"{ca_total:,.0f} €")
k2.metric("Profit net estimé", f"{profit_total:,.0f} €")
k3.metric("Panier moyen", f"{panier_moyen:,.2f} €")
k4.metric("Taux d'annulation", f"{taux_annulation:.1%}")
k5.metric("Taux de retour", f"{taux_retour:.1%}")
k6.metric("Clients actifs", f"{nb_clients:,}")

st.markdown("---")

tab_perf, tab_cat, tab_geo, tab_mkt, tab_clients = st.tabs(
    ["📈 Performance globale", "🏷️ Catégories", "🌍 Villes", "📣 Marketing", "🧑‍🤝‍🧑 Clients"]
)

# ----------------------------------------------------------------------------
# Onglet 1 : Performance globale
# ----------------------------------------------------------------------------
with tab_perf:
    mensuel = dff.groupby("mois_nom")[["chiffre_affaires", "profit_net"]].sum().reset_index()
    fig = px.line(
        mensuel, x="mois_nom", y=["chiffre_affaires", "profit_net"], markers=True,
        labels={"mois_nom": "Mois", "value": "Montant (€)", "variable": "Indicateur"},
        title="Évolution mensuelle du CA et du profit net",
    )
    st.plotly_chart(fig, width='stretch')

    col1, col2 = st.columns(2)
    with col1:
        statut_counts = dff["statut_commande"].value_counts().reset_index()
        statut_counts.columns = ["statut_commande", "nb_commandes"]
        fig2 = px.pie(statut_counts, names="statut_commande", values="nb_commandes",
                      title="Répartition des commandes par statut", hole=0.4)
        st.plotly_chart(fig2, width='stretch')
    with col2:
        fig3 = px.histogram(dff, x="chiffre_affaires", nbins=40,
                             title="Distribution du chiffre d'affaires par commande")
        st.plotly_chart(fig3, width='stretch')

# ----------------------------------------------------------------------------
# Onglet 2 : Catégories
# ----------------------------------------------------------------------------
with tab_cat:
    cat_stats = dff.groupby("categorie").agg(
        CA=("chiffre_affaires", "sum"),
        marge_brute=("marge_brute", "sum"),
        taux_retour=("indicateur_retour", "mean"),
        nb_commandes=("id_commande", "count"),
    ).reset_index().sort_values("CA", ascending=False)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(cat_stats, x="CA", y="categorie", orientation="h", title="CA par catégorie", color="categorie")
        st.plotly_chart(fig, width='stretch')
    with col2:
        fig = px.bar(cat_stats, x="taux_retour", y="categorie", orientation="h",
                     title="Taux de retour par catégorie", color="categorie")
        fig.update_xaxes(tickformat=".0%")
        st.plotly_chart(fig, width='stretch')

    evo_cat = dff.groupby(["mois_nom", "categorie"])["chiffre_affaires"].sum().reset_index()
    fig = px.line(evo_cat, x="mois_nom", y="chiffre_affaires", color="categorie", markers=True,
                  title="Évolution mensuelle du CA par catégorie")
    st.plotly_chart(fig, width='stretch')

    st.dataframe(cat_stats.style.format({"CA": "{:,.0f}", "marge_brute": "{:,.0f}", "taux_retour": "{:.1%}"}),
                 width='stretch')

# ----------------------------------------------------------------------------
# Onglet 3 : Villes
# ----------------------------------------------------------------------------
with tab_geo:
    geo_stats = dff.groupby("ville").agg(
        CA=("chiffre_affaires", "sum"),
        profit=("profit_net", "sum"),
        taux_annulation=("indicateur_annulation", "mean"),
        nb_commandes=("id_commande", "count"),
    ).reset_index().sort_values("CA", ascending=False)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(geo_stats, x="CA", y="ville", orientation="h", title="CA par ville", color="ville")
        st.plotly_chart(fig, width='stretch')
    with col2:
        fig = px.bar(geo_stats, x="taux_annulation", y="ville", orientation="h",
                     title="Taux d'annulation par ville", color="ville")
        fig.update_xaxes(tickformat=".0%")
        st.plotly_chart(fig, width='stretch')

    evo_ville = dff.groupby(["mois_nom", "ville"])["chiffre_affaires"].sum().reset_index()
    fig = px.line(evo_ville, x="mois_nom", y="chiffre_affaires", color="ville", markers=True,
                  title="Croissance mensuelle du CA par ville")
    st.plotly_chart(fig, width='stretch')

    st.dataframe(geo_stats.style.format({"CA": "{:,.0f}", "profit": "{:,.0f}", "taux_annulation": "{:.1%}"}),
                 width='stretch')

# ----------------------------------------------------------------------------
# Onglet 4 : Marketing
# ----------------------------------------------------------------------------
with tab_mkt:
    canal_stats = dff.groupby("canal_marketing").agg(
        CA=("chiffre_affaires", "sum"),
        cout_marketing_total=("cout_marketing", "sum"),
        nb_commandes=("id_commande", "count"),
    )
    canal_stats["ROI"] = (canal_stats["CA"] - canal_stats["cout_marketing_total"]) / canal_stats["cout_marketing_total"]

    nb_cmd_client = dff.groupby("id_client")["id_commande"].count()
    canal_principal = (
        dff.groupby(["id_client", "canal_marketing"])["id_commande"].count()
        .reset_index().sort_values("id_commande", ascending=False)
        .drop_duplicates("id_client").set_index("id_client")
    )
    canal_principal["recurrent"] = canal_principal.index.map(lambda c: nb_cmd_client[c] > 1)
    canal_stats["taux_retention"] = canal_principal.groupby("canal_marketing")["recurrent"].mean()
    canal_stats = canal_stats.reset_index().sort_values("ROI", ascending=False)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(canal_stats, x="canal_marketing", y="ROI", title="ROI par canal marketing", color="canal_marketing")
        st.plotly_chart(fig, width='stretch')
    with col2:
        fig = px.bar(canal_stats, x="canal_marketing", y="taux_retention",
                     title="Taux de rétention par canal", color="canal_marketing")
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig, width='stretch')

    st.dataframe(
        canal_stats.style.format({"CA": "{:,.0f}", "cout_marketing_total": "{:,.0f}", "ROI": "{:,.1f}", "taux_retention": "{:.1%}"}),
        width='stretch',
    )

# ----------------------------------------------------------------------------
# Onglet 5 : Clients
# ----------------------------------------------------------------------------
with tab_clients:
    clients_summary = dff.groupby("id_client").agg(
        valeur_vie_client=("chiffre_affaires", "sum"),
        nombre_commandes=("id_commande", "count"),
    ).reset_index()

    nb_clients_total = clients_summary["id_client"].nunique()
    pct_recurrents = (clients_summary["nombre_commandes"] > 1).mean()

    ca_client = clients_summary.set_index("id_client")["valeur_vie_client"].sort_values(ascending=False)
    cum_pct = ca_client.cumsum() / ca_client.sum()
    n_clients_80 = (cum_pct <= 0.80).sum() + 1

    c1, c2, c3 = st.columns(3)
    c1.metric("Clients uniques", f"{nb_clients_total:,}")
    c2.metric("% clients récurrents", f"{pct_recurrents:.1%}")
    c3.metric("Clients générant 80% du CA", f"{n_clients_80} ({n_clients_80/nb_clients_total:.1%})")

    col1, col2 = st.columns(2)
    with col1:
        x = np.arange(1, len(ca_client) + 1) / len(ca_client) * 100
        fig = px.line(x=x, y=cum_pct.values * 100, title="Courbe de Pareto — concentration du CA par client",
                      labels={"x": "% des clients", "y": "% du CA cumulé"})
        st.plotly_chart(fig, width='stretch')
    with col2:
        top10 = ca_client.head(10).reset_index()
        top10.columns = ["id_client", "chiffre_affaires"]
        fig = px.bar(top10, x="chiffre_affaires", y="id_client", orientation="h", title="Top 10 clients par CA")
        st.plotly_chart(fig, width='stretch')

    try:
        clients_summary["segment"] = pd.qcut(
            clients_summary["valeur_vie_client"], q=4, labels=["Bronze", "Argent", "Or", "Platine"]
        )
        seg_counts = clients_summary["segment"].value_counts().reindex(["Bronze", "Argent", "Or", "Platine"]).reset_index()
        seg_counts.columns = ["segment", "nb_clients"]
        fig = px.bar(seg_counts, x="segment", y="nb_clients", title="Segmentation clients (quartiles de CLV)", color="segment")
        st.plotly_chart(fig, width='stretch')
    except ValueError:
        st.info("Pas assez de clients distincts dans la sélection pour calculer une segmentation par quartiles.")

st.markdown("---")
st.caption("Dashboard AfriMarket — données nettoyées automatiquement via `data_pipeline.py` (source : afrimarket_dataset_senior.csv)")
