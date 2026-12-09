# Analyse des ventes d'un magasin

Mini-projet d'analyse de données (HETIC, Data & IA) : nettoyage, agrégations, jointure, analyse temporelle et visualisations sur un jeu de ventes de magasin.

## Questions posées

1. Les achats en ligne et en magasin diffèrent-ils vraiment ?
2. Quelles catégories de produits génèrent le plus de chiffre d'affaires ?
3. Les remises influencent-elles la quantité achetée ou le montant dépensé ?
4. Quels clients dépensent le plus, et quelle part du chiffre d'affaires représentent-ils ?
5. Comment le chiffre d'affaires évolue-t-il au fil des mois, et observe-t-on une saisonnalité ?

## Données

- **Source :** [Retail Store Sales: Dirty for Data Cleaning](https://www.kaggle.com/datasets/ahmedmohamed2003/retail-store-sales-dirty-for-data-cleaning), Ahmed Mohamed, Kaggle.
- **Licence :** CC BY-SA 4.0.
- **Contenu :** environ 12 500 transactions, 11 colonnes, du 01/01/2022 au 18/01/2025. Données **synthétiques** : elles servent à s'entraîner, elles ne décrivent pas un vrai commerce.
- Le fichier d'origine est à placer dans `data/raw/retail_store_sales.csv`. Il n'est jamais modifié.

## Structure

```
projet-analyse/
├── data/
│   ├── raw/                 # données d'origine (retail_store_sales.csv)
│   └── processed/           # données nettoyées (retail_clean.csv, créé par le notebook 02)
├── notebooks/
│   ├── 01_exploration.ipynb # chargement typé et inspection
│   ├── 02_nettoyage.ipynb   # nettoyage justifié, journal Quoi | Pourquoi | Lignes
│   └── 03_analyse.ipynb     # agrégations, jointure, temps, graphiques, conclusions
├── src/
│   ├── nettoyage.py         # fonctions de nettoyage
│   └── analyse.py           # petites fonctions de présentation
├── figures/                 # graphiques exportés par le notebook 03
├── requirements.txt
└── README.md
```

## Reproduire

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows ; sous macOS/Linux : source .venv/bin/activate
pip install -r requirements.txt
```

Puis, dans cet ordre, ouvrir et lancer **Restart & Run All** sur :

1. `notebooks/01_exploration.ipynb`
2. `notebooks/02_nettoyage.ipynb` (crée `data/processed/retail_clean.csv`)
3. `notebooks/03_analyse.ipynb` (crée les images de `figures/`)

Testé avec Python 3.13, pandas 2.3.3, matplotlib 3.10.6, seaborn 0.13.2.

## Principales décisions de nettoyage

Le détail complet (quoi, pourquoi, nombre de lignes touchées) est dans le journal du notebook 02.

- Doublons sur l'identifiant de transaction supprimés.
- Prix, total ou quantité manquants **recalculés** avec `total = prix × quantité` quand les deux autres valeurs sont connues.
- Article manquant retrouvé par **jointure** sur (catégorie, prix unitaire) ; sinon « Inconnu ».
- Remise absente conservée comme modalité « Inconnu » (vide ≠ pas de remise).
- Valeurs ≤ 0 mises à vide ; valeurs au-dessus de Q3 + 1,5 × IQR conservées (plausibles).

## Résultats

Les réponses aux cinq questions sont calculées et affichées en fin de `03_analyse.ipynb` (section 08), avec les graphiques de `figures/` :

| Fichier | Question |
|---|---|
| `01_ca_par_categorie.png` | Q2 |
| `02_canaux.png` | Q1 |
| `03_remises.png` | Q3 |
| `04_clients.png` | Q4 |
| `05_evolution_mensuelle.png` | Q5 |
| `06_saisonnalite.png` | Q5 |
| `07_familles.png` | jointure |

![Chiffre d'affaires par catégorie](figures/01_ca_par_categorie.png)
![Évolution mensuelle](figures/05_evolution_mensuelle.png)

## Limites

Données synthétiques, 25 clients seulement, comparaisons de moyennes sans test statistique (corrélation, pas causalité), part importante de remises inconnues, quelques lignes sans montant retrouvable, saisonnalité mesurée sur peu d'années. Détail dans le notebook 03.

## Utilisation d'outils d'IA

Ce projet a été réalisé avec l'assistance de Claude (Anthropic) : écriture du code, des notebooks et de ce README, à partir du contenu du cours. Voir le notebook pour le détail du raisonnement. *(Vérifier la règle du module sur l'usage de l'IA et adapter cette section si besoin.)*
