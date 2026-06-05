#!/usr/bin/env python3
"""
Effectifs des 20 plus grandes entreprises d'IA en France.

Le programme :
  1. charge un instantane des donnees collectees sur le web (fiches LinkedIn
     et agregateurs qui exposent le compteur LinkedIn) ;
  2. affiche un tableau de valeurs trie dans le terminal ;
  3. exporte le tableau en CSV et en Markdown ;
  4. genere un graphe (diagramme a barres horizontales) en PNG.

Pourquoi un instantane plutot qu'un scraping en direct ?
  LinkedIn bloque l'acces automatise non authentifie a ses pages entreprise
  (robots, login obligatoire). La voie fiable et conforme pour rafraichir les
  chiffres est l'API LinkedIn officielle ou une consultation manuelle. Les
  donnees de data/entreprises_ia_france.json constituent donc un instantane
  consolide et source, facile a mettre a jour.

Usage :
    python3 effectifs_ia_france.py
    python3 effectifs_ia_france.py --top 10        # ne garder que le top N
    python3 effectifs_ia_france.py --no-graph      # tableaux seulement
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent
FICHIER_DONNEES = RACINE / "data" / "entreprises_ia_france.json"
SORTIE_PNG = RACINE / "effectifs_ia_france.png"
SORTIE_CSV = RACINE / "effectifs_ia_france.csv"
SORTIE_MD = RACINE / "effectifs_ia_france.md"


def charger_donnees(chemin: Path) -> tuple[dict, list[dict]]:
    """Charge le JSON et renvoie (meta, liste d'entreprises triee desc)."""
    with chemin.open(encoding="utf-8") as f:
        brut = json.load(f)
    entreprises = sorted(
        brut["entreprises"],
        key=lambda e: e["employes_linkedin"],
        reverse=True,
    )
    return brut["meta"], entreprises


def afficher_tableau(meta: dict, entreprises: list[dict]) -> None:
    """Affiche un tableau lisible dans le terminal."""
    print()
    print(meta["titre"])
    print(f"Date de collecte : {meta['date_collecte']}")
    print("=" * 78)
    print(f"{'#':>2}  {'Entreprise':<18}{'Employes':>9}  {'Confiance':<10}{'Domaine'}")
    print("-" * 78)
    total = 0
    for i, e in enumerate(entreprises, 1):
        total += e["employes_linkedin"]
        print(
            f"{i:>2}  {e['nom']:<18}{e['employes_linkedin']:>9}  "
            f"{e['confiance']:<10}{e['domaine'][:32]}"
        )
    print("-" * 78)
    print(f"{'':>2}  {'TOTAL':<18}{total:>9}")
    moyenne = total / len(entreprises) if entreprises else 0
    print(f"{'':>2}  {'MOYENNE':<18}{moyenne:>9.0f}")
    print("=" * 78)


def exporter_csv(entreprises: list[dict], chemin: Path) -> None:
    with chemin.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rang", "entreprise", "employes_linkedin", "confiance",
                    "domaine", "ville", "source"])
        for i, e in enumerate(entreprises, 1):
            w.writerow([i, e["nom"], e["employes_linkedin"], e["confiance"],
                        e["domaine"], e["ville"], e["source"]])
    print(f"[OK] Tableau CSV       -> {chemin.name}")


def exporter_markdown(meta: dict, entreprises: list[dict], chemin: Path) -> None:
    lignes = [
        f"# {meta['titre']}",
        "",
        f"*Date de collecte : {meta['date_collecte']}*",
        "",
        "| Rang | Entreprise | Employes (LinkedIn) | Confiance | Domaine | Ville |",
        "|-----:|------------|--------------------:|-----------|---------|-------|",
    ]
    for i, e in enumerate(entreprises, 1):
        lignes.append(
            f"| {i} | {e['nom']} | {e['employes_linkedin']} | "
            f"{e['confiance']} | {e['domaine']} | {e['ville']} |"
        )
    total = sum(e["employes_linkedin"] for e in entreprises)
    lignes += [
        f"| | **Total** | **{total}** | | | |",
        "",
        "> " + meta["note"].replace("\n", " "),
    ]
    chemin.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"[OK] Tableau Markdown  -> {chemin.name}")


def generer_graphe(meta: dict, entreprises: list[dict], chemin: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")  # backend sans interface graphique
    import matplotlib.pyplot as plt
    from matplotlib import cm

    noms = [e["nom"] for e in entreprises]
    valeurs = [e["employes_linkedin"] for e in entreprises]

    # Du plus grand (en haut) au plus petit (en bas)
    noms = noms[::-1]
    valeurs = valeurs[::-1]

    couleurs = cm.viridis([v / max(valeurs) for v in valeurs])

    fig, ax = plt.subplots(figsize=(11, 9))
    barres = ax.barh(noms, valeurs, color=couleurs, edgecolor="white")

    ax.set_xlabel("Nombre d'employes (source LinkedIn)")
    ax.set_title(meta["titre"], fontsize=13, fontweight="bold", pad=14)
    ax.set_xlim(0, max(valeurs) * 1.12)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)

    for barre, v in zip(barres, valeurs):
        ax.text(barre.get_width() + max(valeurs) * 0.01,
                barre.get_y() + barre.get_height() / 2,
                f"{v:,}".replace(",", " "),
                va="center", ha="left", fontsize=9)

    fig.text(0.01, 0.01,
             f"Date de collecte : {meta['date_collecte']} - "
             "chiffres LinkedIn approximatifs (instantane consolide)",
             fontsize=7, color="gray")

    fig.tight_layout()
    fig.savefig(chemin, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] Graphe PNG        -> {chemin.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--top", type=int, default=None,
                        help="Limiter au top N entreprises")
    parser.add_argument("--no-graph", action="store_true",
                        help="Ne pas generer le graphe PNG")
    args = parser.parse_args()

    meta, entreprises = charger_donnees(FICHIER_DONNEES)
    if args.top:
        entreprises = entreprises[: args.top]

    afficher_tableau(meta, entreprises)
    exporter_csv(entreprises, SORTIE_CSV)
    exporter_markdown(meta, entreprises, SORTIE_MD)
    if not args.no_graph:
        generer_graphe(meta, entreprises, SORTIE_PNG)
    print()


if __name__ == "__main__":
    main()
