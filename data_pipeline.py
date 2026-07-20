# -*- coding: utf-8 -*-
"""
Pipeline de nettoyage et de feature engineering - Projet AfriMarket
Module partagé entre le notebook d'analyse et le dashboard Streamlit,
afin de garantir que les deux s'appuient exactement sur la même logique.
"""

import numpy as np
import pandas as pd

RAW_FILE = "afrimarket_dataset_senior.csv"

# Hypothèses métier documentées (aucune donnée de coût d'achat n'étant fournie,
# on estime la marge brute via des taux de marge sectoriels usuels du e-commerce).
TAUX_MARGE_BRUTE = {
    "Électronique": 0.20,   # forte concurrence, tickets élevés, marge faible
    "Mode": 0.45,
    "Beauté": 0.50,
    "Maison": 0.35,
}


def load_raw(path: str = RAW_FILE) -> pd.DataFrame:
    return pd.read_csv(path)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Applique toutes les règles de nettoyage identifiées lors de l'audit."""
    df = df.copy()

    # 1. Nettoyage basique des chaînes de caractères
    text_cols = ["ville", "categorie", "methode_paiement", "canal_marketing",
                 "statut_commande", "nom_produit", "id_client", "id_commande"]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()

    # 2. Suppression des doublons stricts (même id_commande, lignes identiques)
    df = df.drop_duplicates(subset=["id_commande"], keep="first")

    # 3. Villes mal orthographiées
    df["ville"] = df["ville"].replace({"Kinshassa": "Kinshasa"})

    # 4. Catégories : "electronique" (minuscule, sans accent) est une valeur
    # corrompue qui ne correspond pas au vrai produit vendu. On restaure la
    # catégorie réelle à partir du nom du produit.
    prod_cat = df["nom_produit"].str.extract(r"Produit_([^_]+)_")[0]
    mask_corrompu = df["categorie"] == "electronique"
    df.loc[mask_corrompu, "categorie"] = prod_cat[mask_corrompu]

    # 5. Statuts de commande : harmonisation de la casse
    df["statut_commande"] = df["statut_commande"].str.capitalize()

    # 6. Dates
    df["date_commande"] = pd.to_datetime(df["date_commande"], errors="coerce")
    df = df.dropna(subset=["date_commande"])

    # 7. Remises négatives : erreur de signe (toutes valent -0.10) -> valeur absolue
    df["remise"] = df["remise"].abs()
    # Sécurité : borne la remise à une fourchette réaliste [0, 0.5]
    df["remise"] = df["remise"].clip(lower=0, upper=0.5)

    # 8. Prix aberrants :
    #    - exactement -50.00 : valeur sentinelle d'erreur -> imputée par la
    #      médiane de la catégorie (calculée sur les prix valides)
    #    - autres valeurs négatives : erreur de signe -> valeur absolue
    mediane_prix_categorie = (
        df.loc[df["prix_unitaire"] > 0].groupby("categorie")["prix_unitaire"].median()
    )

    def _fix_prix(row):
        p = row["prix_unitaire"]
        if p == -50.0:
            return mediane_prix_categorie.get(row["categorie"], np.nan)
        if p < 0:
            return abs(p)
        return p

    df["prix_unitaire"] = df.apply(_fix_prix, axis=1)
    df = df.dropna(subset=["prix_unitaire"])

    # 9. Quantités nulles : une commande "livrée" ou "annulée" avec 0 article
    # n'a pas de sens business -> on supprime ces lignes (erreurs de saisie).
    df = df[df["quantite"] > 0]

    df = df.reset_index(drop=True)
    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les indicateurs métier demandés par la direction."""
    df = df.copy()

    montant_brut = df["prix_unitaire"] * df["quantite"]
    df["montant_brut"] = montant_brut
    df["chiffre_affaires"] = np.where(
        df["statut_commande"] == "Annulée",
        0.0,
        montant_brut * (1 - df["remise"]),
    )

    df["taux_marge"] = df["categorie"].map(TAUX_MARGE_BRUTE).fillna(0.35)
    df["marge_brute"] = df["chiffre_affaires"] * df["taux_marge"]

    cout_livraison_reel = np.where(df["statut_commande"] == "Annulée", 0.0, df["cout_livraison"])
    df["profit_net"] = df["marge_brute"] - cout_livraison_reel - df["cout_marketing"]

    df["mois"] = df["date_commande"].dt.to_period("M").astype(str)
    df["mois_nom"] = df["date_commande"].dt.strftime("%Y-%m")

    df["indicateur_retour"] = (df["statut_commande"] == "Retournée").astype(int)
    df["indicateur_annulation"] = (df["statut_commande"] == "Annulée").astype(int)

    commandes_par_client = df.groupby("id_client")["id_commande"].transform("count")
    df["nombre_commandes_par_client"] = commandes_par_client

    clv = df.groupby("id_client")["chiffre_affaires"].transform("sum")
    df["valeur_vie_client"] = clv

    return df


def load_clean_dataset(path: str = RAW_FILE) -> pd.DataFrame:
    """Point d'entrée unique : charge, nettoie et enrichit le dataset."""
    raw = load_raw(path)
    clean = clean_data(raw)
    enriched = engineer_features(clean)
    return enriched


if __name__ == "__main__":
    df_clean = load_clean_dataset()
    df_clean.to_csv("outputs/df_clean.csv", index=False, encoding="utf-8-sig")
    print("df_clean shape:", df_clean.shape)
    print(df_clean.dtypes)
