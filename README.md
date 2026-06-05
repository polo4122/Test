# Effectifs des 20 plus grandes entreprises d'IA en France

Programme qui consolide les **effectifs (source LinkedIn)** des 20 plus grandes
entreprises d'intelligence artificielle en France, puis produit **un tableau de
valeurs** (terminal, CSV, Markdown) et **un graphe** (diagramme à barres PNG).

## Aperçu du résultat

![Graphe des effectifs](effectifs_ia_france.png)

| Rang | Entreprise | Employés (LinkedIn) | Domaine |
|-----:|------------|--------------------:|---------|
| 1 | Contentsquare | 1 543 | Analytics & expérience numérique |
| 2 | Dataiku | 1 325 | Plateforme data science / MLOps |
| 3 | Mistral AI | 809 | Modèles de langage (LLM) |
| 4 | Hugging Face | 731 | Plateforme open-source ML |
| 5 | Shift Technology | 616 | IA détection de fraude |
| 6 | Photoroom | 510 | IA générative d'images |
| 7 | Owkin | 462 | IA santé / drug discovery |
| 8 | Poolside | 345 | IA pour le code |
| 9 | iAdvize | 230 | IA conversationnelle |
| 10 | Meero | 200 | IA retouche photo |
| … | … | … | *(voir le tableau complet généré)* |

Le tableau complet (20 lignes + total/moyenne) est généré dans
`effectifs_ia_france.md` et `effectifs_ia_france.csv`.

## Installation

```bash
pip install -r requirements.txt
```

## Utilisation

```bash
python3 effectifs_ia_france.py            # tableau + CSV + Markdown + graphe PNG
python3 effectifs_ia_france.py --top 10   # uniquement le top 10
python3 effectifs_ia_france.py --no-graph # tableaux seulement
```

Fichiers produits :

- `effectifs_ia_france.png` — graphe à barres horizontales, trié décroissant
- `effectifs_ia_france.csv` — tableau de valeurs (rang, entreprise, effectif, source…)
- `effectifs_ia_france.md` — même tableau au format Markdown

## Méthodologie et limites

- **Périmètre** : entreprises et startups françaises dont l'IA est le cœur de
  métier. Les effectifs sont l'indicateur de « taille » retenu.
- **Source des effectifs** : compteur d'employés des fiches entreprise
  **LinkedIn**, relevé directement ou via les agrégateurs qui l'exposent
  (Tracxn, LeadIQ, RocketReach, ZoomInfo). Données rassemblées par recherche web.
- **Pourquoi un instantané versionné plutôt qu'un scraping en direct ?**
  LinkedIn bloque l'accès automatisé non authentifié à ses pages entreprise
  (connexion obligatoire, anti-robots). La voie fiable et conforme aux CGU pour
  rafraîchir les chiffres est l'**API LinkedIn officielle** ou une consultation
  manuelle. Les données sont donc stockées, sourcées et datées dans
  [`data/entreprises_ia_france.json`](data/entreprises_ia_france.json), et
  faciles à mettre à jour.
- **Champ `confiance`** : `confirmé` = valeur reportée directement par
  LinkedIn / un agrégateur ; `estimé` = ordre de grandeur reconstitué à partir
  de la tranche LinkedIn et d'autres signaux publics.
- **Précision** : les compteurs LinkedIn sont approximatifs et varient selon la
  source et la date. Date de collecte de cet instantané : **2026-06-05**.

## Mettre à jour les données

Éditer `data/entreprises_ia_france.json` (un objet par entreprise :
`nom`, `employes_linkedin`, `confiance`, `source`, …), mettre à jour
`date_collecte`, puis relancer le programme.
