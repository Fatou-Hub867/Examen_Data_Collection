# Examen Data Collection

Projet d'examen du cours **Data Collection**. Il comprend :
- la collecte de données sur le web avec **BeautifulSoup** et l'extraction de bulletins météo au format PDF ;
- le nettoyage de ces données et leur stockage dans une base **SQLite** ;
- une application **Streamlit** pour scraper en direct, explorer les données dans un tableau de bord et évaluer l'application.

## Les sources de données

| Source | Contenu | Méthode |
|---|---|---|
| [Books to Scrape](https://books.toscrape.com) | 1 000 livres sur 50 pages (prix, note, stock, catégorie, description, UPC…) | BeautifulSoup |
| [Gaaraas – vendeur Dakar-Auto](https://www.gaaraas.com/fr/users/dakar-auto?page=1) | Annonces de **voitures et motos** (marque, modèle, année, prix, kilométrage, boîte, carburant…) | BeautifulSoup |
| [Dakar-Auto – motos & scooters](https://dakar-auto.com/senegal/motos-and-scooters-3) | Annonces de motos et scooters (marque, modèle, prix, quartier, vendeur…) | BeautifulSoup |
| Bulletins climatologiques ANACIM 2020 et 2021 | Températures extrêmes par station, avec l'**année** et le **mois** du bulletin | pdfplumber |

Pour les trois sites, le scraping suit chaque annonce jusqu'à sa page de détail, ce qui permet de récupérer toutes les variables disponibles.

## Organisation du projet

```
Examen_data_collection/
├── Scraping code/
│   └── Projet_d'examen_DC.ipynb    # notebook principal : scraping, nettoyage, SQLite
├── app/
│   ├── app.py                      # application Streamlit (point d'entrée)
│   ├── scraping.py                 # fonctions de scraping (même logique que le notebook)
│   ├── nettoyage.py                # règles de nettoyage de chaque source
│   └── base.py                     # chemins, description des sources, accès SQLite
├── data_clean/                     # données nettoyées
│   ├── examen_dc.db                # base SQLite : une table par source
│   └── *_clean.csv                 # les mêmes données au format CSV
├── data_unclean_web-scraper/       # données brutes (non nettoyées) exportées par l'extension Web Scraper
├── import/
│   ├── Bulletins_2020/             # bulletins météo PDF de 2020
│   ├── Bulletins_2021/             # bulletins météo PDF de 2021
│   └── *.pdf                       # sujet de l'examen et questions des formulaires
├── .streamlit/config.toml          # thème de l'application (rose et noir)
└── requirements.txt                # dépendances Python
```

## Installation

Prérequis : **Python 3.10 ou plus récent** (le projet a été développé avec Python 3.14) et **Git**.

```bash
# 1. Récupérer le projet
git clone https://github.com/Fatou-Hub867/Examen_Data_Collection.git
cd Examen_Data_Collection

# 2. Créer un environnement virtuel
python -m venv venv

# 3. Activer l'environnement
source venv/Scripts/activate      # Windows (Git Bash)
venv\Scripts\Activate.ps1         # Windows (PowerShell)
source venv/bin/activate          # macOS / Linux

# 4. Installer les dépendances
pip install -r requirements.txt
```

## Lancer l'application

Depuis la racine du projet, avec l'environnement activé :

```bash
streamlit run app/app.py
```

L'application s'ouvre à l'adresse **http://localhost:8501**. Elle contient cinq pages :

- **Accueil** : nombre de lignes et date de mise à jour de chaque source.
- **Scraper les données** :
  - choisir un site et un nombre de pages (au maximum le nombre de pages disponibles, plafonné à 100) ;
  - le scraping se fait en direct, puis les données sont nettoyées et enregistrées dans `data_clean/` et dans la base SQLite ;
  - pour la source météo, un bouton relit tous les PDF du dossier `import/`.
- **Dashboard** : graphiques et indicateurs pour chaque source, avec des filtres, et téléchargement des données nettoyées.
- **Données brutes (Web Scraper)** : affichage et téléchargement des fichiers placés dans `data_unclean_web-scraper/`.
- **Évaluer l'application** : formulaires d'évaluation KoboToolbox et Google Forms, également accessibles depuis la barre latérale.

> Attention : lancer un scraping **remplace** la table de cette source dans la base. Pour retrouver toutes les données d'un site, scrapez toutes ses pages.

## Exécuter le notebook

Le notebook `Scraping code/Projet_d'examen_DC.ipynb` reprend toute la démarche, source par source :
1. récupération de la page avec `requests` ;
2. analyse avec BeautifulSoup ;
3. test sur la première annonce ;
4. boucle sur toutes les pages ;
5. nettoyage ;
6. enregistrement en CSV et dans SQLite.

Pour l'ouvrir dans VS Code ou Jupyter, choisissez le noyau Python de l'environnement `venv`. Pour le réexécuter entièrement en ligne de commande :

```bash
pip install notebook ipykernel
jupyter nbconvert --to notebook --execute --inplace "Scraping code/Projet_d'examen_DC.ipynb"
```

L'exécution complète prend plusieurs minutes, car elle scrape toutes les pages des trois sites.

## Interroger la base SQLite

La base `data_clean/examen_dc.db` contient une table par source : `books`, `gaaraas`, `dakar_auto` et `meteo`. Elle contient aussi la table `historique`, qui garde une trace de chaque enregistrement fait depuis l'application.

```python
import sqlite3
import pandas as pd

conn = sqlite3.connect("data_clean/examen_dc.db")
pd.read_sql("SELECT station, AVG(tmax_maxmax) AS tmax FROM meteo GROUP BY station", conn)
```

## Nettoyage des données

Toutes les tables nettoyées ont **0 valeur manquante** et **0 doublon**. Règles principales :

- **Formats :**
  - prix, kilométrages et compteurs convertis en nombres ;
  - notes en étoiles converties en chiffres de 1 à 5 ;
  - noms de stations harmonisés (Thies → Thiès, Stlouis → Saint Louis…).
- **Doublons :** suppression par identifiant (UPC, lien, référence), puis par contenu identique, pour écarter les annonces republiées.
- **Valeurs manquantes :**
  - remplacées par la médiane d'un groupe proche (par exemple, même marque et même modèle) ;
  - des colonnes `prix_communique`, `kilometrage_communique` et `donnees_completes` indiquent les valeurs qui ont été complétées.
- **Bulletins météo :** les valeurs incohérentes (température maximale inférieure à la minimale) sont considérées comme des erreurs de saisie et corrigées.

## Technologies

Python · requests · BeautifulSoup · pdfplumber · pandas · SQLite · Streamlit · Plotly
