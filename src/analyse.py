"""Petites fonctions d'analyse et de présentation, utilisées par le notebook 03_analyse."""

from pathlib import Path

import matplotlib.figure

NOMS_MOIS = [
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
]

# En dessous de cet écart (en %), on parle de différence négligeable.
# C'est une règle de lecture simple, pas un test statistique.
SEUIL_ECART_NEGLIGEABLE = 5.0


def ecart_relatif(valeur: float, reference: float) -> float:
    """Écart de `valeur` par rapport à `reference`, en %."""
    return (valeur - reference) / reference * 100


def qualifier_ecart(ecart_pct: float) -> str:
    if abs(ecart_pct) < SEUIL_ECART_NEGLIGEABLE:
        return "quasi identique"
    return "plus élevé" if ecart_pct > 0 else "plus faible"


def comparer(ecart_pct: float, terme: str) -> str:
    """Phrase de comparaison : « quasi identique à celui du magasin », « plus élevé que … »."""
    jugement = qualifier_ecart(ecart_pct)
    return f"{jugement} à {terme}" if jugement == "quasi identique" else f"{jugement} que {terme}"


def formater_euros(montant: float) -> str:
    return f"{montant:,.0f}".replace(",", "\u202f") + " €"


def nom_mois(numero_mois: int) -> str:
    return NOMS_MOIS[numero_mois - 1]


def enregistrer_figure(figure: matplotlib.figure.Figure, nom_fichier: str, dossier: Path) -> None:
    """Enregistre l'image dans figures/ pour le README (diapo 41)."""
    dossier.mkdir(parents=True, exist_ok=True)
    figure.savefig(dossier / nom_fichier, dpi=150, bbox_inches="tight")
