# UML — Fonctionnalité « Statistiques descriptives » (inspirée de MSTAT)

Ce document propose 4 diagrammes UML sous deux formes :
1. **Visuelle (SVG)** prête à lire directement.
2. **Code PlantUML** pour modification/génération.

## Diagrammes visuels (non-code)

### 1) Cas d'utilisation

![Diagramme de cas d'utilisation](./diagrams/use_case_descriptive_stats.svg)

### 2) Séquence

![Diagramme de séquence](./diagrams/sequence_descriptive_stats.svg)

### 3) État

![Diagramme d'état](./diagrams/state_descriptive_stats.svg)

### 4) Classes

![Diagramme de classes](./diagrams/class_descriptive_stats.svg)

---

## 1) Diagramme de cas d'utilisation — PlantUML

```plantuml
@startuml
left to right direction
skinparam packageStyle rectangle

actor Utilisateur

rectangle "Module Statistiques Descriptives" {
  usecase "Importer base\nde données" as UC1
  usecase "Prévisualiser\nles données" as UC2
  usecase "Sélectionner\nvariables" as UC3
  usecase "Configurer\noptions de calcul" as UC4
  usecase "Calculer statistiques\ndescriptives" as UC5
  usecase "Afficher résultats\n(tabulaire + graphiques)" as UC6
  usecase "Exporter résultats\n(CSV/XLSX/JSON)" as UC7
  usecase "Sauvegarder rapport" as UC8
}

Utilisateur --> UC1
Utilisateur --> UC2
Utilisateur --> UC3
Utilisateur --> UC4
Utilisateur --> UC5
Utilisateur --> UC6
Utilisateur --> UC7
Utilisateur --> UC8

UC5 .> UC3 : <<include>>
UC5 .> UC4 : <<include>>
UC6 .> UC5 : <<include>>
UC7 .> UC5 : <<include>>
UC8 .> UC6 : <<include>>
@enduml
```

## 2) Diagramme de séquence — PlantUML

```plantuml
@startuml
actor Utilisateur
boundary "UI (Tkinter)" as UI
control "StatsController" as Controller
entity "DataRepository" as Repo
entity "DescriptiveStatsService" as Service
entity "ResultsExporter" as Exporter

Utilisateur -> UI: Cliquer « Importer »
UI -> Controller: import_dataset(path)
Controller -> Repo: load(path)
Repo --> Controller: dataset
Controller --> UI: afficher aperçu

Utilisateur -> UI: Sélectionner variables + options
Utilisateur -> UI: Cliquer « Calculer »
UI -> Controller: compute_stats(variables, options)
Controller -> Repo: get_selected_columns(variables)
Repo --> Controller: dataframe
Controller -> Service: compute(dataframe, options)
Service --> Controller: stats_result
Controller --> UI: afficher tableau + graphiques

Utilisateur -> UI: Cliquer « Exporter »
UI -> Controller: export_results(format, destination)
Controller -> Exporter: export(stats_result, format, destination)
Exporter --> Controller: succès/erreur
Controller --> UI: notifier statut
@enduml
```

## 3) Diagramme d'état — PlantUML

```plantuml
@startuml
[*] --> Idle
Idle --> DataLoaded : importer fichier valide
Idle --> Error : fichier invalide

DataLoaded --> VariablesSelected : sélectionner >=1 variable
DataLoaded --> Error : aucune variable valide

VariablesSelected --> Computing : lancer calcul
Computing --> ResultsReady : calcul réussi
Computing --> Error : erreur de calcul

ResultsReady --> Exporting : demander export
Exporting --> ResultsReady : export réussi
Exporting --> Error : export échoué

Error --> Idle : réinitialiser
ResultsReady --> Idle : nouveau projet
@enduml
```

## 4) Diagramme de classes — PlantUML

```plantuml
@startuml
class DatasetModel {
  -dataframe: DataFrame
  +load(path: str): None
  +preview(rows: int): DataFrame
  +get_numeric_columns(): list[str]
  +select_columns(cols: list[str]): DataFrame
}

class StatsOptions {
  +include_missing: bool
  +round_digits: int
  +percentiles: list[float]
}

class StatsResult {
  +summary_table: DataFrame
  +correlation_matrix: DataFrame
  +metadata: dict
}

class DescriptiveStatsService {
  +compute(df: DataFrame, options: StatsOptions): StatsResult
  -compute_summary(df: DataFrame): DataFrame
  -compute_correlation(df: DataFrame): DataFrame
}

class ResultsExporter {
  +to_csv(result: StatsResult, path: str): str
  +to_xlsx(result: StatsResult, path: str): str
  +to_json(result: StatsResult, path: str): str
}

class StatsController {
  -dataset_model: DatasetModel
  -stats_service: DescriptiveStatsService
  -exporter: ResultsExporter
  -latest_result: StatsResult
  +import_dataset(path: str): None
  +compute_stats(columns: list[str], options: StatsOptions): StatsResult
  +export_results(format: str, path: str): str
}

class MainWindow {
  -controller: StatsController
  +bind_events(): None
  +show_preview(df: DataFrame): None
  +show_result(result: StatsResult): None
  +show_message(msg: str): None
}

StatsController --> DatasetModel
StatsController --> DescriptiveStatsService
StatsController --> ResultsExporter
StatsController --> StatsResult
MainWindow --> StatsController
DescriptiveStatsService --> StatsOptions
DescriptiveStatsService --> StatsResult
@enduml
```
