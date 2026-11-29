"""Scraping BeautifulSoup des 3 sites + lecture des bulletins météo (PDF).

Même logique que le notebook `Scraping code/Projet_d'examen_DC.ipynb`, organisée en
fonctions pour l'application. Chaque fonction accepte un `progression(fraction, message)`
optionnel pour afficher l'avancement dans Streamlit.
"""
import glob
import os
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import pdfplumber
from bs4 import BeautifulSoup as bs
from requests import get

NB_PAGES_LIMITE = 100  # consigne : 100 pages maximum
NB_REQUETES_SIMULTANEES = 8  # pages d'annonces téléchargées en parallèle


def get_page(url):
    """Récupérer une page ; on réessaie jusqu'à 5 fois si le serveur refuse ou ne répond pas."""
    for essai in range(5):
        try:
            reponse = get(url, timeout=30)
            if reponse.status_code == 200:
                return reponse
        except Exception:
            pass
        time.sleep(2)
    return get(url, timeout=30)


def _rien(fraction, message):
    pass


# ---------------------------------------------------------------------------
# Nombre de pages disponibles sur chaque site
# ---------------------------------------------------------------------------
def nb_pages_disponibles(source):
    """Nombre de pages disponibles (plafonné à 100)."""
    try:
        if source == "books":
            soup = bs(get_page("https://books.toscrape.com/catalogue/page-1.html").content, "html.parser")
            texte = soup.find("li", class_="current").text  # 'Page 1 of 50'
            nb = int(texte.split()[-1])
        elif source == "gaaraas":
            soup = bs(get_page("https://www.gaaraas.com/fr/users/dakar-auto?page=1").content, "html.parser")
            numeros = [int(a["href"].split("page=")[1]) for a in soup.find_all("a", href=True)
                       if "/fr/users/dakar-auto?page=" in a["href"]]
            nb = max(numeros) if numeros else 1
        elif source == "dakar_auto":
            soup = bs(get_page("https://dakar-auto.com/senegal/motos-and-scooters-3").content, "html.parser")
            numeros = [int(a["href"].split("page=")[1]) for a in soup.find_all("a", href=True)
                       if "motos-and-scooters-3?&page=" in a["href"]]
            nb = max(numeros) if numeros else 1
        else:
            return 1
    except Exception:
        nb = {"books": 50, "gaaraas": 13, "dakar_auto": 55}.get(source, 1)
    return min(nb, NB_PAGES_LIMITE)


# ---------------------------------------------------------------------------
# Source 1 : Books to Scrape
# ---------------------------------------------------------------------------
def _books_annonce(args):
    url1_container, nb_produits = args
    soup_container = bs(get_page(url1_container).content, "html.parser")
    try:
        bloc_description = soup_container.find("div", id="product_description")
        tableau = soup_container.find("table", class_="table-striped")
        infos = {}
        for ligne in tableau.find_all("tr"):
            infos[ligne.find("th").text] = ligne.find("td").text.strip("£")
        return {
            "titre": soup_container.find("h1").text,
            "prix": soup_container.find("p", class_="price_color").text,
            "disponibilite": soup_container.find("p", class_="instock availability").text.strip(),
            "warning": soup_container.find("div", class_="alert alert-warning").text.strip(),
            "note_prod": soup_container.find("p", class_="star-rating")["class"][1],
            "nb_produits": nb_produits,
            "categorie": soup_container.find("ul", class_="breadcrumb").find_all("li")[2].text.strip(),
            "description": bloc_description.find_next_sibling("p").text if bloc_description else None,
            "upc": infos.get("UPC"),
            "type_produit": infos.get("Product Type"),
            "prix_ht": infos.get("Price (excl. tax)"),
            "prix_ttc": infos.get("Price (incl. tax)"),
            "tax": infos.get("Tax"),
            "stock": infos.get("Availability"),
            "nb_reviews": infos.get("Number of reviews"),
            "image": "https://books.toscrape.com/" + soup_container.find("div", class_="item active")
            .find("img")["src"].replace("../", ""),
            "lien": url1_container,
        }
    except Exception:
        return None


def scraper_books(nb_pages, progression=_rien):
    data = []
    for index_page in range(1, nb_pages + 1):
        progression((index_page - 1) / nb_pages, f"Books to Scrape — page {index_page}/{nb_pages}")
        soup_page = bs(get_page(f"https://books.toscrape.com/catalogue/page-{index_page}.html").content, "html.parser")
        containers = soup_page.find_all("li", "col-xs-6 col-sm-4 col-md-3 col-lg-3")
        liens = [("https://books.toscrape.com/catalogue/" + c.find("a")["href"], len(containers)) for c in containers]
        with ThreadPoolExecutor(NB_REQUETES_SIMULTANEES) as pool:
            data += [d for d in pool.map(_books_annonce, liens) if d]
    progression(1.0, "Books to Scrape — terminé")
    return pd.DataFrame(data)


# ---------------------------------------------------------------------------
# Source 2 : Gaaraas (voitures et motos uniquement)
# ---------------------------------------------------------------------------
def _gaaraas_annonce(container):
    url2_container = "https://www.gaaraas.com" + container["href"]
    soup_container = bs(get_page(url2_container).content, "html.parser")
    try:
        type_vehicule = soup_container.find("ol", class_="breadcrumb").find_all("li")[1].text.strip()
        infos_json = soup_container.find("script", type="application/ld+json").string
        infos = {}
        for prop in soup_container.find_all("div", class_="prop"):
            spans = prop.find_all("span")
            infos[spans[0].text.strip()] = spans[1].text.strip()
        blocs = soup_container.find("div", class_="ad-information").find_all("strong")
        ruban = container.find("div", class_="ribbon")
        compteur = container.find("div", class_="image-counter")
        commentaire = soup_container.find("div", class_="ad-seller-comment")
        dic = {
            "type_vehicule": type_vehicule,
            "titre": container.find("h4").text.strip(),
            "marque": infos_json.split('"brand":{"@type":"Brand","name":"')[1].split('"')[0],
            "modele": infos_json.split('"model":"')[1].split('"')[0],
            "annee": infos.get("Année"),
            "prix": infos_json.split('"price":')[1].split(",")[0],
            "kilometrage": infos.get("Kilométrage"),
            "boite_vitesses": infos.get("Boîte de vitesses"),
            "carburant": infos.get("Carburant"),
            "moteur": infos.get("Moteur"),
            "couleur": infos.get("Couleur"),
            "carrosserie": infos.get("Carrosserie"),
            "climatisation": infos.get("Climatisation"),
            "volant": infos.get("Volant"),
            "condition": infos.get("Condition"),
            "region": container.find("div", class_="location").text.strip(),
            "statut": ruban.text.strip() if ruban else "Disponible",
            "date_creation": blocs[0].text.strip(),
            "nb_vues": blocs[1].text.strip(),
            "nb_photos": compteur.find("span").text.strip() if compteur else "0",
            "description": commentaire.find("p").text.strip() if commentaire and commentaire.find("p") else None,
            "lien": url2_container,
        }
        return dic if type_vehicule in ["Voiture", "Moto"] else None
    except Exception:
        return None


def scraper_gaaraas(nb_pages, progression=_rien):
    data = []
    for index_page in range(1, nb_pages + 1):
        progression((index_page - 1) / nb_pages, f"Gaaraas — page {index_page}/{nb_pages}")
        soup_page = bs(get_page(f"https://www.gaaraas.com/fr/users/dakar-auto?page={index_page}").content, "html.parser")
        containers = soup_page.find_all("a", "common-ad-card")
        with ThreadPoolExecutor(NB_REQUETES_SIMULTANEES) as pool:
            data += [d for d in pool.map(_gaaraas_annonce, containers) if d]
    progression(1.0, "Gaaraas — terminé")
    return pd.DataFrame(data)


# ---------------------------------------------------------------------------
# Source 3 : Dakar-Auto (motos & scooters)
# ---------------------------------------------------------------------------
def _dakar_annonce(container):
    url3_container = "https://dakar-auto.com" + container.find("a")["href"]
    soup_container = bs(get_page(url3_container).content, "html.parser")
    try:
        kilometrage, annee = None, None
        for attribut in soup_container.find_all("li", class_="listing-item__attribute"):
            if "Année" in attribut.text:
                annee = attribut.text.strip()
            elif "km" in attribut.text:
                kilometrage = attribut.text.strip()
        compteur = container.find("span", class_="listing-card__images-count")
        morceaux = url3_container.split("/")
        return {
            "titre": soup_container.find("h1", class_="listing-item__title").text.strip(),
            "categorie": soup_container.find("h5", class_="listing-item__category").text.split("/")[-1].strip(),
            "etat": morceaux[5],
            "marque": morceaux[7],
            "modele": morceaux[8],
            "annee": annee,
            "prix": soup_container.find("h4", class_="listing-item__price").text.strip(),
            "kilometrage": kilometrage,
            "reference": soup_container.find("span", class_="listing-item__details__ad-id").text.strip(),
            "quartier": soup_container.find("span", class_="town-suburb").text.strip(),
            "ville": soup_container.find("span", class_="province").text.strip(),
            "date_publication": soup_container.find("span", class_="listing-item__details__date").text.strip(),
            "vendeur": soup_container.find("h4", class_="listing-item-sidebar__author-name").text.strip(),
            "type_vendeur": soup_container.find("div", class_="listing-item-sidebar__author").find("p").text.strip(),
            "nb_photos": compteur.text.strip() if compteur else "0",
            "description": soup_container.find("div", class_="listing-item__description").text.strip(),
            "lien": url3_container,
        }
    except Exception:
        return None


def scraper_dakar_auto(nb_pages, progression=_rien):
    data = []
    for index_page in range(1, nb_pages + 1):
        progression((index_page - 1) / nb_pages, f"Dakar-Auto — page {index_page}/{nb_pages}")
        soup_page = bs(get_page(f"https://dakar-auto.com/senegal/motos-and-scooters-3?&page={index_page}").content,
                       "html.parser")
        containers = soup_page.find_all("div", "listings-cards__list-item mb-md-3 mb-3")
        with ThreadPoolExecutor(NB_REQUETES_SIMULTANEES) as pool:
            data += [d for d in pool.map(_dakar_annonce, containers) if d]
    progression(1.0, "Dakar-Auto — terminé")
    return pd.DataFrame(data)


# ---------------------------------------------------------------------------
# Source 4 : Bulletins météo (PDF)
# ---------------------------------------------------------------------------
def lister_bulletins(dossier_import):
    return sorted(glob.glob(os.path.join(dossier_import, "Bulletins_*", "*.pdf")))


def lire_bulletins(dossier_import, progression=_rien):
    """Relire tous les PDF des dossiers Bulletins_* et extraire le tableau des températures."""
    fichiers = lister_bulletins(dossier_import)
    data = []
    for i, fichier in enumerate(fichiers):
        progression(i / max(len(fichiers), 1), f"Bulletin {i + 1}/{len(fichiers)} : {os.path.basename(fichier)}")
        with pdfplumber.open(fichier) as pdf:
            entete = pdf.pages[0].extract_tables()[0][0][2]  # 'N° 1\nJanvier 2020'
            mots = entete.replace("\n", " ").split()
            mois, annee = mots[-2], mots[-1]
            tableau_temp = None
            for page in pdf.pages:
                for tableau in page.extract_tables():
                    if tableau and tableau[0][0] == "Stations":
                        tableau_temp = tableau
            if tableau_temp is None:
                continue
            for ligne in tableau_temp[2:]:
                if not ligne or not ligne[0]:
                    continue
                data.append({
                    "annee": annee,
                    "mois": mois,
                    "station": ligne[0],
                    "tmax_maxmax": ligne[1],
                    "tmax_minmax": ligne[2],
                    "tmin_maxmin": ligne[3],
                    "tmin_minmin": ligne[4],
                    "fichier": os.path.basename(fichier),
                })
    progression(1.0, "Bulletins météo — terminé")
    return pd.DataFrame(data)
