"""Fonctions de nettoyage des ventes du magasin.

Utilisées par les notebooks 01_exploration et 02_nettoyage.
Chaque étape de nettoyage écrit une ligne dans le journal : quoi, pourquoi,
nombre de lignes touchées (diapo 33 du cours).
"""

from pathlib import Path

import numpy as np
import pandas as pd

COLONNES_FRANCAISES = {
    "Transaction ID": "id_transaction",
    "Customer ID": "id_client",
    "Category": "categorie",
    "Item": "article",
    "Price Per Unit": "prix_unitaire",
    "Quantity": "quantite",
    "Total Spent": "total_depense",
    "Payment Method": "moyen_paiement",
    "Location": "canal",
    "Transaction Date": "date_transaction",
    "Discount Applied": "remise",
}

# Types fixés dès la lecture (diapo 23). "Discount Applied" contient True, False
# ou du vide : elle est traitée au nettoyage.
TYPES_A_LA_LECTURE = {
    "Transaction ID": "string",
    "Customer ID": "string",
    "Category": "category",
    "Item": "string",
    "Price Per Unit": "float64",
    "Quantity": "float64",
    "Total Spent": "float64",
    "Payment Method": "category",
    "Location": "category",
}

CATEGORIES_EN_FRANCAIS = {
    "Food": "Alimentation",
    "Patisserie": "Pâtisserie",
    "Milk Products": "Produits laitiers",
    "Butchers": "Boucherie",
    "Beverages": "Boissons",
    "Furniture": "Meubles",
    "Electric household essentials": "Électroménager",
    "Computers and electric accessories": "Informatique et accessoires",
}
CANAUX_EN_FRANCAIS = {"Online": "En ligne", "In-store": "En magasin"}
PAIEMENTS_EN_FRANCAIS = {
    "Cash": "Espèces",
    "Credit Card": "Carte bancaire",
    "Digital Wallet": "Portefeuille numérique",
}
REMISES_EN_FRANCAIS = {"true": "Oui", "false": "Non"}

LIBELLE_INCONNU = "Inconnu"


def charger_ventes_brutes(chemin: Path) -> pd.DataFrame:
    """Lit le CSV d'origine en typant les colonnes dès la lecture."""
    return pd.read_csv(chemin, dtype=TYPES_A_LA_LECTURE, parse_dates=["Transaction Date"])


def resumer_manquants(ventes: pd.DataFrame) -> pd.DataFrame:
    """Nombre et part (en %) de valeurs manquantes par colonne."""
    manquants = ventes.isna().sum()
    return pd.DataFrame(
        {"manquants": manquants, "part_pct": (manquants / len(ventes) * 100).round(1)}
    )


def consigner(journal: list, quoi: str, pourquoi: str, lignes: int) -> None:
    """Ajoute une décision au journal de nettoyage."""
    journal.append({"Quoi": quoi, "Pourquoi": pourquoi, "Lignes": int(lignes)})


def decisions_depuis(journal: list, depuis: int) -> pd.DataFrame:
    """Les décisions ajoutées au journal depuis la position `depuis`."""
    return pd.DataFrame(journal).iloc[depuis:]


def traduire(serie: pd.Series, traductions: dict) -> pd.Series:
    """Nettoie les espaces et traduit les libellés connus, laisse les autres tels quels."""
    texte = serie.astype("string").str.strip()
    return texte.replace(traductions)


def renommer_colonnes(ventes: pd.DataFrame) -> pd.DataFrame:
    return ventes.rename(columns=COLONNES_FRANCAISES)


def supprimer_doublons(ventes: pd.DataFrame, journal: list) -> pd.DataFrame:
    nb_doublons = ventes.duplicated(subset="id_transaction").sum()
    consigner(
        journal,
        "Doublons sur id_transaction supprimés",
        "Un identifiant de transaction est unique : une répétition est une saisie en double",
        nb_doublons,
    )
    return ventes.drop_duplicates(subset="id_transaction")


def corriger_types(ventes: pd.DataFrame, journal: list) -> pd.DataFrame:
    """Dates, libellés en français, remise en Oui / Non / Inconnu."""
    ventes = ventes.copy()

    ventes["date_transaction"] = pd.to_datetime(ventes["date_transaction"], errors="coerce")
    consigner(
        journal,
        "Dates absentes ou invalides laissées vides",
        "Sans vraie date, aucun calcul par période n'est possible : on garde la ligne mais "
        "elle sera exclue de l'analyse temporelle",
        ventes["date_transaction"].isna().sum(),
    )

    ventes["categorie"] = traduire(ventes["categorie"], CATEGORIES_EN_FRANCAIS)
    ventes["canal"] = traduire(ventes["canal"], CANAUX_EN_FRANCAIS)
    ventes["moyen_paiement"] = traduire(ventes["moyen_paiement"], PAIEMENTS_EN_FRANCAIS)
    ventes["article"] = ventes["article"].str.strip()

    remise_texte = ventes["remise"].astype("string").str.strip().str.lower()
    ventes["remise"] = remise_texte.replace(REMISES_EN_FRANCAIS).fillna(LIBELLE_INCONNU)
    consigner(
        journal,
        "Remise absente notée « Inconnu »",
        "Une case vide ne veut pas dire « pas de remise » : l'absence d'information est "
        "conservée comme une modalité à part",
        (ventes["remise"] == LIBELLE_INCONNU).sum(),
    )
    return ventes


def reconstituer_montants(ventes: pd.DataFrame, journal: list) -> pd.DataFrame:
    """Retrouve un prix, un total ou une quantité manquants grâce à total = prix × quantité."""
    ventes = ventes.copy()

    prix_retrouvable = (
        ventes["prix_unitaire"].isna() & ventes["total_depense"].notna() & ventes["quantite"].gt(0)
    )
    ventes.loc[prix_retrouvable, "prix_unitaire"] = (
        ventes["total_depense"] / ventes["quantite"]
    ).round(2)
    consigner(
        journal,
        "prix_unitaire manquant recalculé (total ÷ quantité)",
        "Le total et la quantité sont connus : le prix s'en déduit sans hypothèse",
        prix_retrouvable.sum(),
    )

    total_retrouvable = (
        ventes["total_depense"].isna() & ventes["prix_unitaire"].notna() & ventes["quantite"].notna()
    )
    ventes.loc[total_retrouvable, "total_depense"] = (
        ventes["prix_unitaire"] * ventes["quantite"]
    ).round(2)
    consigner(
        journal,
        "total_depense manquant recalculé (prix × quantité)",
        "Le prix et la quantité sont connus : le total s'en déduit sans hypothèse",
        total_retrouvable.sum(),
    )

    quantite_retrouvable = (
        ventes["quantite"].isna() & ventes["total_depense"].notna() & ventes["prix_unitaire"].gt(0)
    )
    ventes.loc[quantite_retrouvable, "quantite"] = (
        ventes["total_depense"] / ventes["prix_unitaire"]
    ).round()
    consigner(
        journal,
        "quantite manquante recalculée (total ÷ prix)",
        "Le total et le prix sont connus : la quantité s'en déduit sans hypothèse",
        quantite_retrouvable.sum(),
    )

    consigner(
        journal,
        "Lignes sans total_depense conservées",
        "Impossible de le retrouver (quantité et total manquent ensemble) : la ligne reste utile "
        "pour les comptages, mais elle est exclue des calculs de chiffre d'affaires",
        ventes["total_depense"].isna().sum(),
    )
    return ventes


def construire_table_articles(ventes: pd.DataFrame) -> pd.DataFrame:
    """Table de référence (catégorie, prix unitaire) → article, sans ambiguïté."""
    table = ventes.loc[
        ventes["article"].notna() & ventes["prix_unitaire"].notna(),
        ["categorie", "prix_unitaire", "article"],
    ].copy()
    table["prix_unitaire"] = table["prix_unitaire"].round(2)
    table = table.drop_duplicates()
    return table.drop_duplicates(subset=["categorie", "prix_unitaire"], keep=False)


def reconstituer_articles(ventes: pd.DataFrame, journal: list) -> pd.DataFrame:
    """Retrouve l'article manquant par jointure sur (catégorie, prix unitaire)."""
    ventes = ventes.copy()
    table_articles = construire_table_articles(ventes)

    nb_lignes_avant = len(ventes)
    cles = ventes[["categorie", "prix_unitaire"]].copy()
    cles["prix_unitaire"] = cles["prix_unitaire"].round(2)
    articles_trouves = cles.merge(
        table_articles, on=["categorie", "prix_unitaire"], how="left", validate="many_to_one"
    )["article"]
    assert len(articles_trouves) == nb_lignes_avant, "la jointure a modifié le nombre de lignes"
    articles_trouves.index = ventes.index

    article_retrouvable = ventes["article"].isna() & articles_trouves.notna()
    ventes.loc[article_retrouvable, "article"] = articles_trouves[article_retrouvable]
    consigner(
        journal,
        "article manquant retrouvé par jointure (catégorie + prix unitaire)",
        "Chaque article d'une catégorie a un prix fixe : le couple catégorie et prix identifie "
        "l'article",
        article_retrouvable.sum(),
    )

    consigner(
        journal,
        "article resté manquant noté « Inconnu »",
        "Le prix est lui aussi inconnu : impossible de deviner l'article, la ligne est gardée",
        ventes["article"].isna().sum(),
    )
    ventes["article"] = ventes["article"].fillna(LIBELLE_INCONNU)
    return ventes


def controler_coherence(ventes: pd.DataFrame, journal: list) -> pd.DataFrame:
    """Vérifie total = prix × quantité sur les lignes complètes (aucune modification)."""
    complets = ventes.dropna(subset=["prix_unitaire", "quantite", "total_depense"])
    ecart = (complets["prix_unitaire"] * complets["quantite"] - complets["total_depense"]).abs()
    consigner(
        journal,
        "Contrôle : lignes où total ≠ prix × quantité",
        "Vérification seulement, rien n'est modifié : 0 signifie que les trois colonnes sont "
        "cohérentes entre elles",
        (ecart > 0.01).sum(),
    )
    return ventes


def calculer_borne_haute(serie: pd.Series) -> float:
    """Règle du cours (diapo 32) : Q3 + 1,5 × écart interquartile."""
    q1 = serie.quantile(0.25)
    q3 = serie.quantile(0.75)
    return q3 + 1.5 * (q3 - q1)


def traiter_valeurs_aberrantes(ventes: pd.DataFrame, journal: list) -> pd.DataFrame:
    ventes = ventes.copy()
    for colonne in ["prix_unitaire", "quantite", "total_depense"]:
        non_positifs = ventes[colonne].le(0)
        ventes.loc[non_positifs, colonne] = np.nan
        consigner(
            journal,
            f"{colonne} négatif ou nul mis à vide",
            "Un prix, une quantité ou un montant ne peut pas être ≤ 0 : valeur invalide",
            non_positifs.sum(),
        )

        borne_haute = calculer_borne_haute(ventes[colonne])
        nb_hors_bornes = ventes[colonne].gt(borne_haute).sum()
        consigner(
            journal,
            f"{colonne} au-dessus de {borne_haute:.1f} conservé",
            "Au-dessus de Q3 + 1,5 × écart interquartile, mais rare ne veut pas dire faux : "
            "valeurs plausibles, donc gardées",
            nb_hors_bornes,
        )
    return ventes


def finaliser_types(ventes: pd.DataFrame) -> pd.DataFrame:
    """Types définitifs avant l'enregistrement."""
    ventes = ventes.copy()
    ventes["quantite"] = ventes["quantite"].round().astype("Int64")
    for colonne in ["categorie", "canal", "moyen_paiement", "remise"]:
        ventes[colonne] = ventes[colonne].astype("category")
    return ventes


def enregistrer_ventes_propres(ventes: pd.DataFrame, chemin: Path) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    ventes.to_csv(chemin, index=False)
