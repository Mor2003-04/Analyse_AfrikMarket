# Analyse Stratégique AfriMarket

Projet Data Analyst réalisé pour la direction d'AfriMarket, e-commerce panafricain (Électronique, Mode, Beauté, Maison) opérant dans 8 villes d'Afrique francophone. Analyse de 6 mois d'activité commerciale (juillet–décembre 2025) pour éclairer les décisions business.

## Contenu du dépôt

| Fichier | Description |
|---|---|
| `afrimarket_dataset_senior.csv` | Dataset brut source (10 100 commandes) |
| `data_pipeline.py` | Module unique de nettoyage et de feature engineering, partagé par le notebook et le dashboard |
| `Analyse_AfriMarket.ipynb` | Notebook complet : audit, data cleaning, feature engineering, analyses et visualisations |
| `dashboard.py` | Dashboard interactif Streamlit (filtres, KPIs, 5 onglets d'analyse) |
| `Resume_Executif_AfriMarket.docx` / `.pdf` | Résumé exécutif (3 pages) : KPIs, insights clés, recommandations, conclusion |
| `Presentation_AfriMarket.pptx` | Présentation de synthèse (9 diapositives) pour la direction |
| `generer_resume_executif.py` | Script de génération du résumé exécutif Word |
| `generer_presentation.py` | Script de génération de la présentation PowerPoint |
| `outputs/` | Graphiques exportés (PNG/HTML) et dataset nettoyé (`df_clean.csv`) |

## Installation

```bash
pip install -r requirements.txt
```

## Utilisation

**Notebook d'analyse** — ouvrir `Analyse_AfriMarket.ipynb` dans Jupyter et exécuter les cellules dans l'ordre (ou `jupyter nbconvert --to notebook --execute --inplace Analyse_AfriMarket.ipynb`).

**Dashboard interactif** :
```bash
streamlit run dashboard.py
```

**Régénérer les livrables Word / PowerPoint** :
```bash
python generer_resume_executif.py
python generer_presentation.py
```

## Méthodologie

1. **Audit** — structure, types, valeurs manquantes, doublons, incohérences catégorielles, valeurs aberrantes.
2. **Data Cleaning** — déduplication, correction des villes mal orthographiées, reconstruction des catégories corrompues à partir du nom produit, harmonisation des statuts, correction des remises et prix aberrants, suppression des commandes à quantité nulle.
3. **Feature Engineering** — `chiffre_affaires`, `marge_brute` (estimée via des taux de marge sectoriels, en l'absence de coûts d'achat fournis), `profit_net`, `mois`, `indicateur_retour`, `nombre_commandes_par_client`, `valeur_vie_client` (CLV simplifiée).
4. **Analyses** — performance globale, par catégorie, par ville, marketing (ROI, rétention), clients (Pareto 80/20, segmentation).

## Principaux résultats

- **CA total** ≈ 2,50 M€ · **Profit net estimé** ≈ 507 K€ · **Panier moyen** ≈ 271 € · **Taux d'annulation** ≈ 1,9% · **Taux de retour** ≈ 8,1%
- **Électronique** génère 73% du CA mais affiche le taux de retour le plus élevé (≈15%) — catégorie à optimiser en priorité.
- **Kinshasa** est le premier marché (~30% du CA) ; **Douala** présente un taux d'annulation anormal (≈13%) à investiguer.
- **Email** a le meilleur ROI marketing (≈224×, sous-investi) ; **Influenceur** a le ROI et la rétention les plus faibles.
- 74% des clients sont récurrents ; 31,6% des clients génèrent 80% du CA (segment Platine à fidéliser en priorité).

## 5 recommandations stratégiques

1. Réduire le taux de retour en Électronique (audit qualité fournisseur, fiches produit enrichies).
2. Réallouer le budget marketing vers Email et Instagram Ads ; auditer/réduire Influenceur.
3. Investiguer le taux d'annulation anormal à Douala avant d'y investir davantage.
4. Concentrer les investissements de croissance sur Kinshasa et développer Beauté/Maison.
5. Mettre en place un programme de fidélisation segmenté (Bronze / Argent / Or / Platine).

## Hypothèses documentées

Aucune donnée de coût d'achat (COGS) n'étant fournie, la marge brute est estimée via des taux de marge sectoriels usuels du e-commerce (Électronique 20%, Mode 45%, Beauté 50%, Maison 35%), définis et modifiables dans `data_pipeline.py` (`TAUX_MARGE_BRUTE`).
