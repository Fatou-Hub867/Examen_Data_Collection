"""Nettoyage des données — mêmes règles que le notebook."""
import pandas as pd


def _chiffres(serie):
    """Garder uniquement les chiffres d'une colonne texte et convertir en nombre."""
    return pd.to_numeric(serie.astype(str).str.replace(r"\D", "", regex=True), errors="coerce")


def _remplir_texte(df):
    for col in df.select_dtypes(exclude="number").columns:
        df[col] = df[col].replace("", None).fillna("Non renseigné")
    return df


# ---------------------------------------------------------------------------
def nettoyer_books(df1):
    df = df1.copy()
    if df.empty:
        return df
    df = df.drop(columns=["warning"], errors="ignore")
    for col in ["prix", "prix_ht", "prix_ttc", "tax"]:
        df[col] = df[col].astype(str).str.replace("£", "").str.replace("Â", "").astype(float)
    df["note_prod"] = df["note_prod"].map({"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5})
    df["disponibilite"] = df["disponibilite"].apply(lambda x: "En stock" if "In stock" in x else "Rupture de stock")
    df["stock"] = df["stock"].str.extract(r"(\d+)").astype(float).fillna(0).astype(int)
    df["nb_reviews"] = df["nb_reviews"].astype(int)
    df["nb_produits"] = df["nb_produits"].astype(int)
    df["description"] = (df["description"].fillna("Pas de description")
                         .str.replace("...more", "", regex=False).str.strip())
    df = df.drop_duplicates().drop_duplicates(subset=["upc"]).reset_index(drop=True)
    return _remplir_texte(df)


# ---------------------------------------------------------------------------
def nettoyer_gaaraas(df2):
    df = df2.copy()
    if df.empty:
        return df
    for col in ["titre", "marque", "modele", "carrosserie"]:
        df[col] = df[col].str.replace("‒", "-").str.strip()
    for col in ["prix", "kilometrage", "nb_vues", "nb_photos"]:
        df[col] = _chiffres(df[col])
    df["annee"] = pd.to_numeric(df["annee"], errors="coerce")
    df = df.replace("N/A", None)
    df["description"] = df["description"].str.replace("\n", " ").str.strip()
    # doublons
    df = df.drop_duplicates(subset=["lien"])
    colonnes = [c for c in df.columns if c not in ["lien", "date_creation", "nb_vues"]]
    df = df.drop_duplicates(subset=colonnes).reset_index(drop=True)
    # colonne moteur : supprimée si jamais renseignée
    if df["moteur"].isna().all():
        df = df.drop(columns=["moteur"])
    # valeurs manquantes
    df["annee"] = df["annee"].fillna(pd.to_numeric(df["titre"].str[:4], errors="coerce"))
    df["annee"] = df["annee"].fillna(df["annee"].median()).astype(int)
    for col in ["prix", "kilometrage"]:
        df[col] = df[col].fillna(df.groupby("marque")[col].transform("median"))
        df[col] = df[col].fillna(df[col].median()).astype(int)
    for col in ["nb_vues", "nb_photos"]:
        df[col] = df[col].fillna(0).astype(int)
    df["description"] = df["description"].fillna("Pas de description")
    return _remplir_texte(df)


# ---------------------------------------------------------------------------
def nettoyer_dakar_auto(df3):
    df = df3.copy()
    if df.empty:
        return df
    for col in ["prix", "kilometrage", "annee", "reference", "nb_photos"]:
        df[col] = _chiffres(df[col])
    for col in ["etat", "marque", "modele"]:
        df[col] = df[col].str.replace("-", " ").str.title()
    df["titre"] = df.apply(lambda x: x["titre"].replace(str(x["ville"]), "").strip(), axis=1)
    df["titre"] = df["titre"].str.split().str.join(" ").str.replace(r" 0$", "", regex=True)
    df.loc[df["annee"] == 0, "annee"] = None
    df["quartier"] = df["quartier"].str.replace(",", "").str.strip()
    df["date_publication"] = df["date_publication"].str.replace("Mise en ligne", "").str.strip()
    df["vendeur"] = df["vendeur"].str.split().str.join(" ")
    df["description"] = df["description"].str.replace("\n", " ").str.strip()
    # doublons
    df = df.drop_duplicates(subset=["reference"])
    colonnes = [c for c in df.columns if c not in ["reference", "lien", "date_publication", "nb_photos"]]
    df = df.drop_duplicates(subset=colonnes).reset_index(drop=True)
    # valeurs manquantes
    df["prix_communique"] = df["prix"].notna().map({True: "Oui", False: "Non"})
    df["kilometrage_communique"] = df["kilometrage"].notna().map({True: "Oui", False: "Non"})
    for groupe in [["marque", "modele"], ["marque"]]:
        df["annee"] = df["annee"].fillna(df.groupby(groupe)["annee"].transform("median"))
    df["annee"] = df["annee"].fillna(df["annee"].median()).round().astype(int)
    for groupe in [["marque", "modele"], ["marque", "categorie"], ["categorie"]]:
        df["prix"] = df["prix"].fillna(df.groupby(groupe)["prix"].transform("median"))
    df["prix"] = df["prix"].fillna(df["prix"].median()).astype(int)
    for groupe in [["categorie", "annee"], ["categorie"]]:
        df["kilometrage"] = df["kilometrage"].fillna(df.groupby(groupe)["kilometrage"].transform("median"))
    df["kilometrage"] = df["kilometrage"].fillna(df["kilometrage"].median()).fillna(0).astype(int)
    df["reference"] = df["reference"].astype(int)
    df["nb_photos"] = df["nb_photos"].fillna(0).astype(int)
    df["description"] = df["description"].replace("", None).fillna("Pas de description")
    return _remplir_texte(df)


# ---------------------------------------------------------------------------
MOIS = {"Janvier": 1, "Février": 2, "Mars": 3, "Avril": 4, "Mai": 5, "Juin": 6, "Juillet": 7,
        "Août": 8, "Septembre": 9, "Octobre": 10, "Novembre": 11, "Décembre": 12}
TEMPERATURES = ["tmax_maxmax", "tmax_minmax", "tmin_maxmin", "tmin_minmin"]


def nettoyer_meteo(df4):
    df = df4.copy()
    if df.empty:
        return df
    df["station"] = df["station"].str.strip().replace({
        "Kedougou": "Kédougou", "Linguere": "Linguère", "Ranerou": "Ranérou",
        "Stlouis": "Saint Louis", "Thies": "Thiès", "Tamba": "Tambacounda",
    })
    df["mois"] = df["mois"].str.capitalize()
    df["num_mois"] = df["mois"].map(MOIS)
    df["annee"] = df["annee"].astype(int)
    for col in TEMPERATURES:
        df[col] = pd.to_numeric(df[col].astype(str).str.replace(",", "."), errors="coerce")
    # erreurs de saisie : minmax < minmin est impossible
    df.loc[df["tmax_minmax"] < df["tmin_minmin"], "tmax_minmax"] = None
    df = df.drop_duplicates(subset=["annee", "mois", "station"]).reset_index(drop=True)
    df["donnees_completes"] = df[TEMPERATURES].notna().all(axis=1).map({True: "Oui", False: "Non"})
    for col in TEMPERATURES:
        df[col] = df[col].fillna(df.groupby(["station", "mois"])[col].transform("median"))
        df[col] = df[col].fillna(df.groupby(["annee", "mois"])[col].transform("median"))
    return df.sort_values(["annee", "num_mois", "station"]).reset_index(drop=True)


NETTOYAGE = {
    "books": nettoyer_books,
    "gaaraas": nettoyer_gaaraas,
    "dakar_auto": nettoyer_dakar_auto,
    "meteo": nettoyer_meteo,
}
