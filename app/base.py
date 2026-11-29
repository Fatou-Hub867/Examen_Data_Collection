"""Chemins du projet, description des sources et accès à la base SQLite."""
import glob
import os
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_CLEAN = RACINE / "data_clean"
DOSSIER_BRUT = RACINE / "data_unclean_web-scraper"
DOSSIER_IMPORT = RACINE / "import"
BASE = DOSSIER_CLEAN / "examen_dc.db"

SOURCES = {
    "books": {
        "nom": "Books to Scrape",
        "icone": "📚",
        "type": "web",
        "url": "https://books.toscrape.com/catalogue/page-1.html",
        "csv": "books_clean.csv",
        "description": "Catalogue de livres : prix, note, stock, catégorie…",
    },
    "gaaraas": {
        "nom": "Gaaraas",
        "icone": "🚗",
        "type": "web",
        "url": "https://www.gaaraas.com/fr/users/dakar-auto?page=1",
        "csv": "gaaraas_clean.csv",
        "description": "Annonces auto du vendeur Dakar-Auto (voitures et motos).",
    },
    "dakar_auto": {
        "nom": "Dakar-Auto",
        "icone": "🛵",
        "type": "web",
        "url": "https://dakar-auto.com/senegal/motos-and-scooters-3",
        "csv": "dakar_auto_clean.csv",
        "description": "Annonces motos & scooters au Sénégal.",
    },
    "meteo": {
        "nom": "Bulletins météo",
        "icone": "🌤️",
        "type": "pdf",
        "url": None,
        "csv": "meteo_clean.csv",
        "description": "Bulletins climatologiques ANACIM 2020 et 2021 (PDF).",
    },
}


def _connexion():
    DOSSIER_CLEAN.mkdir(exist_ok=True)
    return sqlite3.connect(BASE)


def enregistrer(df, source):
    """Enregistrer les données nettoyées : table SQLite (une par source) + fichier CSV."""
    df.to_csv(DOSSIER_CLEAN / SOURCES[source]["csv"], index=False)
    conn = _connexion()
    df.to_sql(source, conn, if_exists="replace", index=False)
    pd.DataFrame([{"source": source, "date": datetime.now().strftime("%d/%m/%Y %H:%M"), "nb_lignes": len(df)}]) \
        .to_sql("historique", conn, if_exists="append", index=False)
    conn.close()


def charger(source):
    """Lire une table de la base SQLite (ou le CSV si la table n'existe pas encore)."""
    if BASE.exists():
        conn = _connexion()
        try:
            return pd.read_sql(f"SELECT * FROM {source}", conn)
        except Exception:
            pass
        finally:
            conn.close()
    chemin = DOSSIER_CLEAN / SOURCES[source]["csv"]
    return pd.read_csv(chemin) if chemin.exists() else pd.DataFrame()


def nb_lignes(source):
    if not BASE.exists():
        return 0
    conn = _connexion()
    try:
        return int(pd.read_sql(f"SELECT COUNT(*) AS n FROM {source}", conn)["n"][0])
    except Exception:
        return 0
    finally:
        conn.close()


def derniere_maj(source):
    if not BASE.exists():
        return None
    conn = _connexion()
    try:
        h = pd.read_sql("SELECT date FROM historique WHERE source = ? ORDER BY rowid DESC LIMIT 1", conn,
                        params=(source,))
        return h["date"][0] if len(h) else None
    except Exception:
        return None
    finally:
        conn.close()


def fichiers_bruts():
    """Fichiers déposés dans data_unclean_web-scraper (scraping no-code Web Scraper)."""
    DOSSIER_BRUT.mkdir(exist_ok=True)
    fichiers = []
    for ext in ("*.csv", "*.xlsx", "*.xls"):
        fichiers += glob.glob(str(DOSSIER_BRUT / "**" / ext), recursive=True)
    return sorted(fichiers, key=lambda f: os.path.basename(f).lower())


def lire_fichier_brut(chemin):
    if chemin.lower().endswith(".csv"):
        try:
            return pd.read_csv(chemin)
        except UnicodeDecodeError:
            return pd.read_csv(chemin, encoding="latin-1")
    return pd.read_excel(chemin)
