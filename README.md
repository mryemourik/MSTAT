# MSTAT Clone — Statistiques Descriptives

Application Python (Tkinter) inspirée du module de statistiques descriptives de MSTAT.

## Fonctionnalités livrées

- Import de datasets : CSV, TXT, XLSX, XLS.
- Prévisualisation des données.
- Sélection de variables numériques.
- Calcul d'indicateurs : effectif, valeurs manquantes, moyenne, médiane, écart-type, variance, min, max, skewness, kurtosis, percentiles.
- Matrice de corrélation.
- Visualisation graphique (bar chart des moyennes).
- Export des résultats en CSV / XLSX / JSON.

## UML

Les diagrammes UML sont dans :

- `docs/uml_descriptive_statistics.md` (avec diagrammes visuels SVG + code PlantUML)
- `docs/diagrams/*.svg` (images UML prêtes à lire)

## Lancer en mode développement

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 run_app.py
```

## Générer un exécutable

```bash
./build_executable.sh
```

Le binaire est généré dans le dossier `dist/mstat_clone_app/` (nom exact selon votre OS).

## Arborescence

- `src/mstat_clone/model.py` : modèle de données + options + résultat.
- `src/mstat_clone/service.py` : calcul des statistiques descriptives.
- `src/mstat_clone/controller.py` : orchestration import/calcul/export.
- `src/mstat_clone/view.py` : interface graphique.
- `src/mstat_clone/main.py` : point d'entrée applicatif.
