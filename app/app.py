"""Application Streamlit — Projet d'examen Data Collection.

Lancer en local (depuis la racine du projet) :
    streamlit run app/app.py
"""
import os
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent))
import base  # noqa: E402
import nettoyage  # noqa: E402
import scraping  # noqa: E402

# ===========================================================================
# LIENS DES FORMULAIRES D'ÉVALUATION
# ===========================================================================
FORMULAIRES = {
    "kobo": "https://ee.kobotoolbox.org/x/pMbsQN5f",
    "google_forms": "https://docs.google.com/forms/d/e/1FAIpQLSf7UgWbSQcas0oXIMUkYMZDs6KRsVNFFKfsyrrcdSUh1sbYuA/viewform",
}

# ===========================================================================
# THÈME : rose + noir
# ===========================================================================
ROSE = "#E0218A"
ROSE_FONCE = "#B0136A"
ROSE_CLAIR = "#FFB8D9"
ROSE_PALE = "#FFF6FA"
BORD = "#F2D5E4"
NOIR = "#141014"
GRIS = "#6B5A64"
# ordre fixe des couleurs pour les catégories (jamais recyclé)
PALETTE = [ROSE, NOIR, "#9D4EDD", "#F78FC0", "#5A189A"]
ECHELLE_ROSE = ["#FFE6F2", "#FFB3D6", "#F06BAE", ROSE, "#7A0B43"]

# Thème appliqué par l'application elle-même : il ne dépend ni d'un fichier .streamlit/config.toml
# ni du dossier depuis lequel on lance « streamlit run » (local ou Streamlit Cloud).
THEME = {
    "theme.base": "light",
    "theme.primaryColor": ROSE,
    "theme.backgroundColor": ROSE_PALE,
    "theme.secondaryBackgroundColor": "#FBEEF4",
    "theme.textColor": NOIR,
    "theme.font": "DM Sans:https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;"
                  "9..40,700&display=swap, sans-serif",
    "theme.headingFont": "DM Serif Display:https://fonts.googleapis.com/css2?family=DM+Serif+Display"
                         "&display=swap, serif",
    "theme.baseRadius": "8px",
    "theme.borderColor": BORD,
    "theme.showWidgetBorder": True,
    "theme.sidebar.backgroundColor": NOIR,
    "theme.sidebar.secondaryBackgroundColor": "#241B21",
    "theme.sidebar.textColor": "#EDE3E8",
    "theme.sidebar.borderColor": "#3A2E35",
    "client.toolbarMode": "viewer",
}


def appliquer_theme():
    """Charge le thème une seule fois par serveur, puis recharge la page pour l'afficher."""
    from streamlit import config
    import streamlit.components.v1 as components
    manquants = {cle: val for cle, val in THEME.items() if config.get_option(cle) != val}
    if manquants:
        for cle, val in manquants.items():
            config.set_option(cle, val)
        # le navigateur ne lit le thème qu'à l'ouverture de la page : on la recharge une fois
        components.html("<script>window.parent.location.reload()</script>", height=0)
        st.stop()


appliquer_theme()

st.set_page_config(page_title="Data Collection", page_icon="🌸", layout="wide")

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&family=DM+Serif+Display&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, select, textarea {{ font-family: 'DM Sans', sans-serif; }}
.stApp {{ background: {ROSE_PALE}; }}
.block-container {{ padding-top: 2.4rem; max-width: 1250px; }}
h1, h2, h3 {{ color: {NOIR}; }}

/* ---------- lisibilité : couleurs fixées, quel que soit le thème (clair ou sombre) ---------- */
.stApp, [data-testid="stMain"] {{ color: {NOIR}; color-scheme: light; }}
[data-testid="stHeader"] {{ background: {ROSE_PALE}; }}
[data-testid="stMain"] :is(h1, h2, h3, h4, h5, h6, p, li, label, summary, small) {{ color: {NOIR}; }}
[data-testid="stMain"] [data-testid="stWidgetLabel"] p {{ color: {NOIR}; }}
[data-testid="stMain"] button[role="tab"] p {{ color: {NOIR}; }}
[data-testid="stMain"] button[role="tab"][aria-selected="true"] p {{ color: {ROSE}; }}
[data-testid="stMain"] [data-baseweb="select"] > div,
[data-testid="stMain"] [data-baseweb="input"], [data-testid="stMain"] [data-baseweb="input"] > div,
[data-testid="stMain"] input, [data-testid="stMain"] textarea {{ background: white; color: {NOIR}; border-color: {BORD}; }}
[data-testid="stMain"] [data-baseweb="select"] div {{ background-color: white; color: {NOIR}; border-color: {BORD}; }}
[data-testid="stMain"] [data-baseweb="select"] :is(span, input) {{ color: {NOIR}; -webkit-text-fill-color: {NOIR}; }}
[data-testid="stMain"] [data-baseweb="select"] input::placeholder {{ color: {GRIS}; -webkit-text-fill-color: {GRIS}; }}
[data-testid="stMain"] [data-baseweb="select"] [aria-hidden="true"], [data-testid="stMain"] [data-baseweb="select"] div[value] {{ color: {GRIS}; }}
[data-testid="stMain"] [data-baseweb="select"] svg {{ fill: {NOIR}; color: {NOIR}; }}
[data-testid="stMain"] [data-baseweb="select"] [data-baseweb="tag"] {{ background-color: {ROSE}; }}
[data-testid="stMain"] [data-baseweb="select"] [data-baseweb="tag"] :is(span, div, svg) {{ background-color: transparent; color: white; fill: white; -webkit-text-fill-color: white; }}
/* couleur principale rose même sans fichier de thème */
[data-testid="stMain"] [data-baseweb="tab-highlight"] {{ background-color: {ROSE}; }}
[data-testid="stMain"] [data-testid="stRadioOption"] > div > div:not([data-testid]) {{ background: white; box-shadow: inset 0 0 0 1px #B9A6B0; }}
[data-testid="stMain"] [data-testid="stRadioOption"]:has(input:checked) > div > div:not([data-testid]) {{ background: {ROSE}; box-shadow: none; }}
[data-testid="stMain"] [data-testid="stRadioOption"]:has(input:checked) > div > div:not([data-testid]) > div {{ background: white; }}
[data-testid="stMain"] [data-testid="stSlider"] [role="slider"] {{ background-color: {ROSE}; }}
[data-testid="stMain"] [data-testid="stSliderThumbValue"] {{ color: {ROSE}; }}
[data-testid="stMain"] [data-testid="stCheckbox"] label:has(input:checked) > div:first-child {{ background-color: {ROSE}; }}
[data-testid="stMain"] [data-testid="stProgress"] [role="progressbar"] > div > div > div {{ background-color: {ROSE}; }}
[data-baseweb="popover"] ul, [data-baseweb="popover"] li {{ background: white; color: {NOIR}; }}
[data-baseweb="popover"] li:hover {{ background: #FBEEF4; }}
[data-testid="stMain"] [data-testid="stSliderThumbValue"], [data-testid="stMain"] [data-testid="stSliderTickBar"] * {{ color: {NOIR}; }}
[data-testid="stMain"] [data-testid="stAlert"] :is(p, li) {{ color: {NOIR}; }}
[data-testid="stMain"] [data-testid="stTooltipIcon"] svg {{ color: {GRIS}; stroke: {GRIS}; }}
[data-testid="stMain"] a[data-testid^="stBaseLinkButton"] {{ background: white; border: 1px solid {BORD}; }}
[data-testid="stMain"] a[data-testid^="stBaseLinkButton"] p {{ color: {NOIR}; }}
[data-testid="stMain"] a[data-testid^="stBaseLinkButton"]:hover {{ border-color: {ROSE}; }}
[data-testid="stMain"] [data-testid="stExpander"] summary :is(p, span, svg) {{ color: {NOIR}; }}
[data-testid="stMain"] code {{ background: #FBEEF4; color: {ROSE_FONCE}; }}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] {{ background: {NOIR}; }}
section[data-testid="stSidebar"] * {{ color: #EDE3E8; }}
section[data-testid="stSidebar"] .stRadio label {{
    padding: .5rem .75rem; border-radius: 6px; margin-bottom: 2px; border-left: 3px solid transparent;
}}
section[data-testid="stSidebar"] .stRadio label:hover {{ background: rgba(255,255,255,.05); }}
section[data-testid="stSidebar"] .stRadio label:has(input:checked) {{
    background: rgba(224,33,138,.14); border-left-color: {ROSE};
}}
section[data-testid="stSidebar"] .stRadio label:has(input:checked) p {{ color: {ROSE_CLAIR}; font-weight: 700; }}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:not([data-testid]) {{ display: none; }}
section[data-testid="stSidebar"] [data-testid="stRadio"], section[data-testid="stSidebar"] [role="radiogroup"],
section[data-testid="stSidebar"] [role="radiogroup"] > div,section[data-testid="stSidebar"] [data-testid="stRadioOption"] {{ width: 100%; }}
section[data-testid="stSidebar"] a[data-testid^="stBaseLinkButton"] {{
    background: transparent; border: 1px solid #4A3A43; border-radius: 6px; justify-content: flex-start;
}}
section[data-testid="stSidebar"] a[data-testid^="stBaseLinkButton"]:hover {{ border-color: {ROSE}; }}
section[data-testid="stSidebar"] a[data-testid^="stBaseLinkButton"]:hover p {{ color: {ROSE_CLAIR}; }}
.marque {{ font-family: 'DM Serif Display', serif; font-size: 1.6rem; margin: 0 0 .1rem; line-height: 1.1; }}
.marque span {{ color: {ROSE}; }}
.marque-sous {{ font-size: .8rem; color: #A8969F !important; margin-bottom: 1.4rem; }}
.sb-section {{ font-size: .8rem; color: #A8969F !important; margin: 1.6rem 0 .5rem; }}

/* ---------- en-tête de page ---------- */
.entete {{ border-bottom: 1px solid {BORD}; padding-bottom: 1rem; margin-bottom: 1.6rem; }}
.entete .surtitre {{ color: {ROSE}; font-size: .85rem; font-weight: 700; margin-bottom: .2rem; }}
.entete h1 {{ font-family: 'DM Serif Display', serif; font-weight: 400; font-size: 2.4rem; margin: 0; padding: 0; }}
.entete h1 .fleur {{ color: {ROSE}; font-size: 1.6rem; vertical-align: middle; }}
.entete p {{ color: {GRIS}; margin: .35rem 0 0; font-size: .98rem; max-width: 720px; }}

/* ---------- cartes ---------- */
.carte {{ background: white; border: 1px solid {BORD}; border-radius: 10px; padding: 1.1rem 1.2rem; height: 100%; }}
.carte h3 {{ margin: 0 0 .25rem; font-size: 1rem; font-weight: 700; color: {NOIR}; padding: 0; }}
.carte p {{ margin: 0; color: {GRIS}; font-size: .88rem; }}
.carte .chiffre {{ font-family: 'DM Serif Display', serif; font-size: 2.2rem; color: {ROSE}; line-height: 1.15; }}
.carte .petit {{ font-size: .78rem; color: #7D6B75; margin-top: .6rem; }}
.carte a {{ color: {ROSE}; }}
.etape {{ display: flex; gap: .9rem; padding: .9rem 0; border-bottom: 1px solid {BORD}; }}
.etape:last-child {{ border-bottom: none; }}
.etape b {{ color: {NOIR}; min-width: 110px; }}
.etape span {{ color: {GRIS}; }}
div[data-testid="stMetric"] {{ background: white; border: 1px solid {BORD}; border-radius: 10px; padding: .9rem 1.1rem; }}
div[data-testid="stMetricValue"] {{ color: {NOIR}; font-weight: 700; }}
div[data-testid="stMetricLabel"] p {{ color: {GRIS}; }}

/* ---------- boutons ---------- */
.stButton > button, .stDownloadButton > button {{
    background: {ROSE}; color: white; border: 1px solid {ROSE}; border-radius: 8px; padding: .5rem 1.3rem;
    font-weight: 600;
}}
.stButton > button:hover, .stDownloadButton > button:hover {{ background: {ROSE_FONCE}; border-color: {ROSE_FONCE}; color: white; }}
.stButton > button p, .stDownloadButton > button p {{ color: white; }}
.titre-section {{ font-family: 'DM Serif Display', serif; font-size: 1.45rem; color: {NOIR}; margin: 2rem 0 .4rem; }}
div[data-testid="stExpander"] details {{ background: white; border-radius: 10px; border-color: {BORD}; }}
</style>
""", unsafe_allow_html=True)


# ===========================================================================
# OUTILS
# ===========================================================================
def entete(surtitre, titre, texte):
    st.markdown(f'<div class="entete"><div class="surtitre">{surtitre}</div>'
                f'<h1>{titre} <span class="fleur">✿</span></h1><p>{texte}</p></div>', unsafe_allow_html=True)


def titre_section(texte):
    st.markdown(f'<div class="titre-section">{texte}</div>', unsafe_allow_html=True)


def style(fig, hauteur=380):
    fig.update_layout(
        template="plotly_white", height=hauteur, margin=dict(l=20, r=20, t=60, b=20),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="DM Sans, sans-serif", color=NOIR, size=12),
        title=dict(font=dict(family="DM Serif Display, serif", size=17, color=NOIR), x=0.02),
        hoverlabel=dict(bgcolor=NOIR, font_color="white", bordercolor=NOIR),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1, title=None),
        colorway=PALETTE,
    )
    axes = dict(gridcolor="#F7E6EF", zerolinecolor=BORD, linecolor=BORD, automargin=True,
                tickfont=dict(color=GRIS), title_font=dict(color=GRIS), title_standoff=12)
    fig.update_xaxes(**axes)
    fig.update_yaxes(**axes)
    return fig


def afficher(fig, hauteur=380):
    st.plotly_chart(style(fig, hauteur), width="stretch", theme=None, config={"displaylogo": False})


def fcfa(x):
    return f"{x:,.0f} F".replace(",", " ")


def csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8-sig")


@st.cache_data(show_spinner=False)
def charger(source, _version):
    return base.charger(source)


def version_donnees():
    """Change à chaque nouvel enregistrement → recharge le cache."""
    return os.path.getmtime(base.BASE) if base.BASE.exists() else 0


@st.cache_data(ttl=3600, show_spinner=False)
def pages_disponibles(source):
    return scraping.nb_pages_disponibles(source)


# ===========================================================================
# SIDEBAR : navigation + formulaires
# ===========================================================================
PAGES = ["Accueil", "Scraper les données", "Dashboard", "Données brutes (Web Scraper)", "Évaluer l'application"]

with st.sidebar:
    st.markdown('<p class="marque">Data<span>✿</span>Collect</p>'
                '<div class="marque-sous">Projet d\'examen · Data Collection</div>', unsafe_allow_html=True)
    if "page" not in st.session_state:
        # ?page=2 ouvre directement la 3e page (lien partageable)
        demande = st.query_params.get("page", "0")
        st.session_state.page = PAGES[int(demande)] if demande.isdigit() and int(demande) < len(PAGES) else PAGES[0]
    page = st.radio("Navigation", PAGES, key="page", label_visibility="collapsed")

    st.markdown('<div class="sb-section">Formulaires d\'évaluation</div>', unsafe_allow_html=True)
    for cle, nom in [("kobo", "KoboToolbox"), ("google_forms", "Google Forms")]:
        if FORMULAIRES[cle]:
            st.link_button(f"✿  {nom}", FORMULAIRES[cle], width="stretch")


# ===========================================================================
# PAGE : ACCUEIL
# ===========================================================================
def page_accueil():
    entete("Projet d'examen · Data Collection", "Collecte de données au Sénégal",
           "Trois sites scrapés avec BeautifulSoup et les bulletins climatologiques 2020-2021, "
           "nettoyés puis réunis dans une base SQLite.")
    for col, (cle, src) in zip(st.columns(4), base.SOURCES.items()):
        maj = base.derniere_maj(cle)
        with col:
            st.markdown(f"""<div class="carte"><h3>{src['nom']}</h3>
                <div class="chiffre">{base.nb_lignes(cle)}</div><p>{src['description']}</p>
                <div class="petit">{'Mis à jour le ' + maj if maj else 'Données issues du notebook'}</div>
                </div>""", unsafe_allow_html=True)

    titre_section("Ce que vous pouvez faire")
    etapes = [
        ("Scraper", "choisir une source et un nombre de pages ; les données sont nettoyées et enregistrées."),
        ("Dashboard", "explorer les données nettoyées : répartitions, prix, températures."),
        ("Données brutes", "consulter et télécharger les exports Web Scraper non nettoyés."),
        ("Évaluer", "donner votre avis avec le formulaire KoboToolbox ou Google Forms."),
    ]
    st.markdown('<div class="carte">' + "".join(
        f'<div class="etape"><b>{t}</b><span>{x}</span></div>' for t, x in etapes) + "</div>",
        unsafe_allow_html=True)


# ===========================================================================
# PAGE : SCRAPING
# ===========================================================================
SCRAPERS = {"books": scraping.scraper_books, "gaaraas": scraping.scraper_gaaraas,
            "dakar_auto": scraping.scraper_dakar_auto}


def page_scraping():
    entete("Scraping", "Scraper les données",
           "BeautifulSoup parcourt les pages choisies ; les données sont ensuite nettoyées et enregistrées "
           "dans le dossier data_clean et dans la base SQLite.")
    choix = st.radio("Source", list(base.SOURCES), horizontal=True,
                     format_func=lambda c: base.SOURCES[c]["nom"])
    src = base.SOURCES[choix]

    if src["type"] == "web":
        with st.spinner("Recherche du nombre de pages disponibles…"):
            nb_max = pages_disponibles(choix)
        c1, c2 = st.columns([2, 1])
        with c1:
            nb_pages = st.slider("Nombre de pages à scraper", 1, nb_max, min(3, nb_max),
                                 help=f"{nb_max} page(s) disponible(s) sur le site (maximum 100).")
        with c2:
            st.markdown(f'<div class="carte"><p>Site</p><div style="word-break:break-all;font-size:.88rem;font-weight:600;margin:.2rem 0">'
                        f'<a href="{src["url"]}" target="_blank">{src["url"]}</a></div>'
                        f'<div class="petit">{nb_max} pages disponibles</div></div>', unsafe_allow_html=True)
        lancer = st.button(f"Lancer le scraping ({nb_pages} page{'s' if nb_pages > 1 else ''})")
    else:
        fichiers = scraping.lister_bulletins(str(base.DOSSIER_IMPORT))
        st.markdown(f'<div class="carte"><h3>Dossier <code>import/Bulletins_*</code></h3>'
                    f'<p>{len(fichiers)} bulletins PDF trouvés. Le bouton relit tous les PDF, extrait le tableau '
                    f'des températures par station et ajoute l\'année et le mois.</p></div>', unsafe_allow_html=True)
        with st.expander(f"Voir les {len(fichiers)} fichiers"):
            st.dataframe(pd.DataFrame({"dossier": [Path(f).parent.name for f in fichiers],
                                       "fichier": [Path(f).name for f in fichiers]}),
                         hide_index=True, width="stretch")
        st.write("")
        lancer = st.button("Relire les PDF du dossier", disabled=not fichiers)

    if lancer:
        barre = st.progress(0.0, text="Démarrage…")

        def progression(fraction, message):
            barre.progress(min(fraction, 1.0), text=message)

        if src["type"] == "web":
            brut = SCRAPERS[choix](nb_pages, progression)
        else:
            brut = scraping.lire_bulletins(str(base.DOSSIER_IMPORT), progression)
        barre.progress(1.0, text="Nettoyage des données…")
        propre = nettoyage.NETTOYAGE[choix](brut)
        if propre.empty:
            barre.empty()
            st.error("Aucune donnée récupérée. Le site est peut-être indisponible, réessayez dans un instant.")
            return
        base.enregistrer(propre, choix)
        st.cache_data.clear()
        barre.empty()
        st.session_state["dernier_scraping"] = (choix, brut, propre)

    if st.session_state.get("dernier_scraping") and st.session_state["dernier_scraping"][0] == choix:
        _, brut, propre = st.session_state["dernier_scraping"]
        st.success(f"Scraping terminé : {len(brut)} lignes récupérées, {len(propre)} après nettoyage, "
                   f"enregistrées dans la table « {choix} ».", icon="🌸")
        c1, c2, c3 = st.columns(3)
        c1.metric("Lignes brutes", len(brut))
        c2.metric("Lignes nettoyées", len(propre))
        c3.metric("Colonnes", propre.shape[1])
        onglet1, onglet2 = st.tabs(["Données nettoyées", "Données brutes"])
        with onglet1:
            st.dataframe(propre, width="stretch", height=380)
            st.download_button("Télécharger le CSV nettoyé", csv_bytes(propre), f"{choix}_clean.csv", "text/csv")
        with onglet2:
            st.dataframe(brut, width="stretch", height=380)
            st.download_button("Télécharger le CSV brut", csv_bytes(brut), f"{choix}_brut.csv", "text/csv")


# ===========================================================================
# PAGE : DASHBOARD
# ===========================================================================
def dashboard_books(df):
    categories = sorted(df["categorie"].unique())
    choix = st.multiselect("Catégories", categories, placeholder="Toutes les catégories")
    if choix:
        df = df[df["categorie"].isin(choix)]
    c = st.columns(4)
    c[0].metric("Livres", len(df))
    c[1].metric("Prix moyen", f"£{df['prix'].mean():.2f}")
    c[2].metric("Note moyenne", f"{df['note_prod'].mean():.2f} / 5")
    c[3].metric("Exemplaires en stock", f"{df['stock'].sum():,}".replace(",", " "))

    g1, g2 = st.columns(2)
    with g1:
        fig = px.histogram(df, x="prix", nbins=25, title="Répartition des prix (£)", color_discrete_sequence=[ROSE])
        fig.update_traces(marker_line_color="white", marker_line_width=2,
                          hovertemplate="Prix : %{x}<br>Livres : %{y}<extra></extra>")
        fig.update_layout(bargap=0.05, xaxis_title="Prix (£)", yaxis_title="Nombre de livres")
        afficher(fig)
    with g2:
        notes = df["note_prod"].value_counts().reindex(range(1, 6), fill_value=0).reset_index()
        notes.columns = ["note", "livres"]
        notes["etoiles"] = notes["note"].map(lambda n: "★" * n)
        fig = px.bar(notes, x="etoiles", y="livres", title="Répartition des notes", text="livres",
                     color_discrete_sequence=[NOIR])
        fig.update_traces(textposition="outside", hovertemplate="%{x}<br>%{y} livres<extra></extra>")
        fig.update_layout(xaxis_title=None, yaxis_title="Nombre de livres")
        afficher(fig)

    g1, g2 = st.columns([3, 2])
    with g1:
        top = df["categorie"].value_counts().head(12).sort_values().reset_index()
        top.columns = ["categorie", "livres"]
        fig = px.bar(top, x="livres", y="categorie", orientation="h", title="Les 12 catégories les plus fournies",
                     color_discrete_sequence=[ROSE], text="livres")
        fig.update_traces(textposition="outside", hovertemplate="%{y} : %{x} livres<extra></extra>")
        fig.update_layout(xaxis_title="Nombre de livres", yaxis_title=None)
        afficher(fig, 430)
    with g2:
        prix_note = df.groupby("note_prod")["prix"].mean().reset_index()
        fig = px.line(prix_note, x="note_prod", y="prix", markers=True, title="Prix moyen selon la note",
                      color_discrete_sequence=[ROSE])
        fig.update_traces(line_width=2, marker_size=9, hovertemplate="%{x} ★<br>£%{y:.2f}<extra></extra>")
        fig.update_layout(xaxis_title="Note (étoiles)", yaxis_title="Prix moyen (£)", xaxis_dtick=1)
        afficher(fig, 430)
    return df


def dashboard_gaaraas(df):
    marques = sorted(df["marque"].unique())
    choix = st.multiselect("Marques", marques, placeholder="Toutes les marques")
    if choix:
        df = df[df["marque"].isin(choix)]
    c = st.columns(4)
    c[0].metric("Annonces", len(df))
    c[1].metric("Prix médian", fcfa(df["prix"].median()))
    c[2].metric("Kilométrage médian", f"{df['kilometrage'].median():,.0f} km".replace(",", " "))
    c[3].metric("Année médiane", int(df["annee"].median()))

    g1, g2 = st.columns([3, 2])
    with g1:
        top = df["marque"].value_counts().head(10).sort_values().reset_index()
        top.columns = ["marque", "annonces"]
        fig = px.bar(top, x="annonces", y="marque", orientation="h", title="Les 10 marques les plus présentes",
                     color_discrete_sequence=[ROSE], text="annonces")
        fig.update_traces(textposition="outside", hovertemplate="%{y} : %{x} annonces<extra></extra>")
        fig.update_layout(xaxis_title="Nombre d'annonces", yaxis_title=None)
        afficher(fig, 420)
    with g2:
        boite = df["boite_vitesses"].value_counts().reset_index()
        boite.columns = ["boite", "annonces"]
        fig = px.pie(boite, names="boite", values="annonces", hole=0.6, title="Boîte de vitesses",
                     color_discrete_sequence=PALETTE)
        fig.update_traces(marker_line_color="white", marker_line_width=2, textinfo="percent+label",
                          hovertemplate="%{label} : %{value} annonces<extra></extra>")
        fig.update_layout(showlegend=False)
        afficher(fig, 420)

    g1, g2 = st.columns(2)
    with g1:
        fig = px.scatter(df, x="annee", y="prix", title="Prix selon l'année",
                         color_discrete_sequence=[ROSE], hover_data=["titre", "kilometrage"])
        fig.update_traces(marker=dict(size=9, opacity=.75, line=dict(width=1.5, color="white")))
        fig.update_layout(xaxis_title="Année", yaxis_title="Prix (FCFA)")
        afficher(fig)
    with g2:
        carbu = df["carburant"].value_counts().reset_index()
        carbu.columns = ["carburant", "annonces"]
        fig = px.bar(carbu, x="carburant", y="annonces", title="Carburant", text="annonces",
                     color_discrete_sequence=[NOIR])
        fig.update_traces(textposition="outside", hovertemplate="%{x} : %{y} annonces<extra></extra>")
        fig.update_layout(xaxis_title=None, yaxis_title="Nombre d'annonces")
        afficher(fig)
    return df


def dashboard_dakar(df):
    f1, f2 = st.columns(2)
    with f1:
        cat = st.multiselect("Catégorie", sorted(df["categorie"].unique()), placeholder="Motos et scooters")
    with f2:
        st.write("")
        seulement_prix = st.toggle("Seulement les prix communiqués par le vendeur", value=True)
    if cat:
        df = df[df["categorie"].isin(cat)]
    if seulement_prix:
        df = df[df["prix_communique"] == "Oui"]
    c = st.columns(4)
    c[0].metric("Annonces", len(df))
    c[1].metric("Prix médian", fcfa(df["prix"].median()) if len(df) else "-")
    c[2].metric("Marques", df["marque"].nunique())
    c[3].metric("Année médiane", int(df["annee"].median()) if len(df) else "-")

    g1, g2 = st.columns([3, 2])
    with g1:
        top = df["marque"].value_counts().head(10).sort_values().reset_index()
        top.columns = ["marque", "annonces"]
        fig = px.bar(top, x="annonces", y="marque", orientation="h", title="Les 10 marques les plus présentes",
                     color_discrete_sequence=[ROSE], text="annonces")
        fig.update_traces(textposition="outside", hovertemplate="%{y} : %{x} annonces<extra></extra>")
        fig.update_layout(xaxis_title="Nombre d'annonces", yaxis_title=None)
        afficher(fig, 420)
    with g2:
        rep = df["categorie"].value_counts().reset_index()
        rep.columns = ["categorie", "annonces"]
        fig = px.pie(rep, names="categorie", values="annonces", hole=0.6, title="Motos et scooters",
                     color_discrete_sequence=PALETTE)
        fig.update_traces(marker_line_color="white", marker_line_width=2, textinfo="percent+label",
                          hovertemplate="%{label} : %{value} annonces<extra></extra>")
        fig.update_layout(showlegend=False)
        afficher(fig, 420)

    g1, g2 = st.columns(2)
    with g1:
        top_marques = df["marque"].value_counts().head(8).index
        prix = df[df["marque"].isin(top_marques)].groupby("marque")["prix"].median().sort_values().reset_index()
        fig = px.bar(prix, x="prix", y="marque", orientation="h", title="Prix médian des 8 marques principales",
                     color_discrete_sequence=[NOIR])
        fig.update_traces(hovertemplate="%{y} : %{x:,.0f} FCFA<extra></extra>")
        fig.update_layout(xaxis_title="Prix médian (FCFA)", yaxis_title=None)
        afficher(fig)
    with g2:
        quart = df["quartier"].value_counts().head(10).sort_values().reset_index()
        quart.columns = ["quartier", "annonces"]
        fig = px.bar(quart, x="annonces", y="quartier", orientation="h", title="Les 10 quartiers les plus actifs",
                     color_discrete_sequence=[ROSE], text="annonces")
        fig.update_traces(textposition="outside", hovertemplate="%{y} : %{x} annonces<extra></extra>")
        fig.update_layout(xaxis_title="Nombre d'annonces", yaxis_title=None)
        afficher(fig)
    return df


def dashboard_meteo(df):
    f1, f2 = st.columns(2)
    with f1:
        annees = st.multiselect("Année", sorted(df["annee"].unique()), placeholder="2020 et 2021")
    with f2:
        stations = st.multiselect("Stations", sorted(df["station"].unique()), placeholder="Toutes les stations")
    if annees:
        df = df[df["annee"].isin(annees)]
    if stations:
        df = df[df["station"].isin(stations)]
    c = st.columns(4)
    c[0].metric("Stations", df["station"].nunique())
    c[1].metric("Bulletins", df[["annee", "mois"]].drop_duplicates().shape[0])
    chaud = df.loc[df["tmax_maxmax"].idxmax()]
    froid = df.loc[df["tmin_minmin"].idxmin()]
    c[2].metric("Record de chaleur", f"{chaud['tmax_maxmax']:.1f} °C", f"{chaud['station']}, {chaud['mois']} {chaud['annee']}",
                delta_color="off")
    c[3].metric("Record de fraîcheur", f"{froid['tmin_minmin']:.1f} °C", f"{froid['station']}, {froid['mois']} {froid['annee']}",
                delta_color="off")

    df = df.copy()
    df["periode"] = df["mois"].str[:3] + " " + df["annee"].astype(str)
    df["ordre"] = df["annee"] * 100 + df["num_mois"]
    moy = df.groupby(["ordre", "periode"])[["tmax_maxmax", "tmin_minmin"]].mean().reset_index().sort_values("ordre")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=moy["periode"], y=moy["tmax_maxmax"], name="Maximale la plus haute (moyenne)",
                             mode="lines+markers", line=dict(color=ROSE, width=2), marker=dict(size=8),
                             hovertemplate="%{x}<br>%{y:.1f} °C<extra>Tmax</extra>"))
    fig.add_trace(go.Scatter(x=moy["periode"], y=moy["tmin_minmin"], name="Minimale la plus basse (moyenne)",
                             mode="lines+markers", line=dict(color=NOIR, width=2), marker=dict(size=8),
                             hovertemplate="%{x}<br>%{y:.1f} °C<extra>Tmin</extra>"))
    fig.update_layout(title="Températures extrêmes moyennes par bulletin (toutes stations)",
                      yaxis_title="Température (°C)", xaxis_title=None)
    afficher(fig, 400)

    g1, g2 = st.columns([3, 2])
    with g1:
        pivot = df.pivot_table(index="station", columns="ordre", values="tmax_maxmax", aggfunc="mean")
        noms = df.drop_duplicates("ordre").set_index("ordre")["periode"]
        pivot = pivot[sorted(pivot.columns)]
        fig = px.imshow(pivot.values, x=[noms[c] for c in pivot.columns], y=pivot.index,
                        color_continuous_scale=ECHELLE_ROSE, aspect="auto",
                        title="Température maximale la plus haute par station (°C)")
        fig.update_traces(xgap=2, ygap=2, hovertemplate="%{y}, %{x}<br>%{z:.1f} °C<extra></extra>")
        fig.update_layout(coloraxis_colorbar=dict(title="°C"))
        afficher(fig, 560)
    with g2:
        top = df.groupby("station")["tmax_maxmax"].mean().sort_values().tail(10).reset_index()
        fig = px.bar(top, x="tmax_maxmax", y="station", orientation="h", title="Les stations les plus chaudes",
                     color_discrete_sequence=[ROSE])
        fig.update_traces(hovertemplate="%{y} : %{x:.1f} °C<extra></extra>")
        fig.update_layout(xaxis_title="Tmax moyenne (°C)", yaxis_title=None)
        afficher(fig, 560)
    return df


DASHBOARDS = {"books": dashboard_books, "gaaraas": dashboard_gaaraas, "dakar_auto": dashboard_dakar,
              "meteo": dashboard_meteo}


def page_dashboard():
    entete("Dashboard", "Données nettoyées",
           "Données issues du scraping BeautifulSoup et des bulletins PDF, après nettoyage.")
    onglets = st.tabs([s["nom"] for s in base.SOURCES.values()])
    for onglet, cle in zip(onglets, base.SOURCES):
        with onglet:
            df = charger(cle, version_donnees())
            if df.empty:
                st.info("Pas encore de données pour cette source. Lancez un scraping depuis la page "
                        "« Scraper les données ».")
                continue
            df_filtre = DASHBOARDS[cle](df)
            with st.expander(f"Voir le tableau ({len(df_filtre)} lignes)"):
                st.dataframe(df_filtre, width="stretch", height=360)
                st.download_button("Télécharger ces données (CSV)", csv_bytes(df_filtre), f"{cle}_clean.csv",
                                   "text/csv", key=f"dl_{cle}")


# ===========================================================================
# PAGE : DONNÉES BRUTES (WEB SCRAPER)
# ===========================================================================
def page_brutes():
    entete("Web Scraper", "Données brutes",
           "Exports non nettoyés du scraping réalisé avec l'extension Chrome Web Scraper.")
    fichiers = base.fichiers_bruts()
    if not fichiers:
        st.markdown("""<div class="carte"><h3>Aucun fichier pour le moment</h3>
            <p>Les exports CSV ou Excel déposés dans le dossier <code>data_unclean_web-scraper/</code>
            apparaissent ici automatiquement.</p></div>""", unsafe_allow_html=True)
        return
    noms = {os.path.relpath(f, base.DOSSIER_BRUT): f for f in fichiers}
    choix = st.selectbox("Fichier", list(noms))
    df = base.lire_fichier_brut(noms[choix])
    c = st.columns(4)
    c[0].metric("Lignes", len(df))
    c[1].metric("Colonnes", df.shape[1])
    c[2].metric("Valeurs manquantes", int(df.isna().sum().sum()))
    c[3].metric("Doublons", int(df.duplicated().sum()))
    st.dataframe(df, width="stretch", height=460)
    with open(noms[choix], "rb") as f:
        st.download_button(f"Télécharger {os.path.basename(choix)}", f.read(), os.path.basename(choix))

    titre_section("Tous les fichiers")
    st.dataframe(pd.DataFrame({
        "fichier": list(noms),
        "taille (Ko)": [round(os.path.getsize(f) / 1024, 1) for f in noms.values()],
    }), width="stretch", hide_index=True)


# ===========================================================================
# PAGE : ÉVALUATION
# ===========================================================================
def page_evaluation():
    entete("Évaluation", "Évaluer l'application",
           "Deux versions du même formulaire : remplissez celle de votre choix.")
    onglet_kobo, onglet_google = st.tabs(["KoboToolbox", "Google Forms"])
    for onglet, cle, nom in [(onglet_kobo, "kobo", "KoboToolbox"), (onglet_google, "google_forms", "Google Forms")]:
        with onglet:
            url = FORMULAIRES[cle]
            st.link_button(f"Ouvrir le formulaire {nom} dans un nouvel onglet", url)
            if cle == "google_forms" and "embedded=true" not in url:
                url += ("&" if "?" in url else "?") + "embedded=true"
            st.iframe(url, height=900)


# ===========================================================================
ROUTES = {PAGES[0]: page_accueil, PAGES[1]: page_scraping, PAGES[2]: page_dashboard,
          PAGES[3]: page_brutes, PAGES[4]: page_evaluation}
ROUTES[page]()
