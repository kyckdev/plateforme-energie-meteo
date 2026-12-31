# Plateforme de données électricité et météo en France

Pipeline de data engineering qui collecte les données électriques et météo des 12 régions de France métropolitaine (hors Corse), les nettoie, les contrôle et les rend prêtes pour l'analyse.

> **État du projet : en cours.** Projet personnel démarré en décembre 2026. Les étapes terminées sont cochées dans [Avancement](#avancement).

## Le problème

La production d'électricité doit suivre la consommation à chaque instant. Or la consommation dépend du froid, et une partie de la production dépend du vent et du soleil.

Ce projet réunit ces données pour répondre à quatre questions :

1. Quelles régions produisent plus qu'elles ne consomment, et à quels moments ?
2. De combien la consommation d'une région augmente-t-elle quand la température baisse ?
3. Quel est le lien entre le vent mesuré et la production éolienne ?
4. À quelle heure la consommation est-elle la plus forte, et cela change-t-il le week-end ?

## Architecture cible

```mermaid
flowchart TD
    A[API éCO2mix - RTE] --> C[Collecte en Python]
    B[API Open-Meteo] --> C
    C --> D[Couche brute<br/>fichiers tels que reçus]
    D --> E[Couche propre<br/>PySpark, Parquet]
    E --> F[Tables métier<br/>PostgreSQL, dbt]
    D --> G[Kafka<br/>historique rejoué]
    G --> H[Programme Python<br/>calcul au fil de l'eau]
    H --> F
    F --> I[Tableau de bord<br/>Streamlit]
    O[Airflow] -.lance.-> C
    O -.lance.-> E
    O -.lance.-> F
```

## Données

| Source | Contenu | Pas de temps |
| --- | --- | --- |
| [éCO2mix régional temps réel](https://www.data.gouv.fr/datasets/donnees-eco2mix-regionales-temps-reel-1) | Consommation, production par filière, échanges | 15 minutes |
| [éCO2mix régional consolidé et définitif](https://www.data.gouv.fr/datasets/donnees-eco2mix-regionales-consolidees-et-definitives) | Mêmes mesures, corrigées, depuis 2012 | 30 minutes |
| [Open-Meteo](https://open-meteo.com/) | Température, vent, rayonnement solaire | 1 heure |

## Technologies

| Rôle | Outil |
| --- | --- |
| Environnement | Docker Compose, uv |
| Collecte | Python |
| Entrepôt de données | PostgreSQL |
| Transformation et tests | SQL, dbt |
| Orchestration | Apache Airflow |
| Traitement de l'historique | PySpark, Parquet |
| Flux de données | Apache Kafka |
| Tableau de bord | Streamlit |
| Tests automatiques | GitHub Actions |

## Choix techniques

- **Garder les données brutes.** Elles sont conservées telles que reçues, pour pouvoir tout recalculer en cas d'erreur.
- **Pouvoir relancer sans risque.** Exécuter deux fois la même collecte ne doit créer aucun doublon.
- **Spark à but d'apprentissage.** L'historique compte environ 3 millions de lignes, un volume que DuckDB peut traiter seul. Le projet compare les deux outils.
- **Flux simulé.** RTE publie ses données une fois par heure. L'historique est donc rejoué en accéléré dans Kafka pour pratiquer le traitement en continu.

## Avancement

- [x] Collecte d'une journée pour une région
- [x] Collecte des 12 régions, sans doublon
- [x] Ajout de la météo et de la couche brute
- [ ] Modèle en étoile dans PostgreSQL
- [ ] Transformations et tests avec dbt
- [ ] Orchestration avec Airflow, reprise après panne
- [ ] Traitement de l'historique avec PySpark
- [ ] Flux simulé avec Kafka
- [ ] Tests automatiques avec GitHub Actions
- [ ] Tableau de bord Streamlit

## Lancer le projet

Les instructions d'installation seront ajoutées à la fin de la première étape.

## Résultats

Les réponses aux quatre questions seront ajoutées ici, avec les chiffres mesurés et des captures du tableau de bord.

## Limites connues

- **Météo** : la météo d'une région est celle de sa capitale, prise comme point représentatif.
- **Changements d'heure** : l'historique consolidé de RTE compte 48 demi-heures pour chaque jour du calendrier français, y compris les jours de 23 h et de 25 h. En 2025, cela crée 2 doublons le 30 mars (écrasés au chargement) et 2 demi-heures absentes le 26 octobre, pour chaque région. Ces trous ne sont pas comblés artificiellement.

## Licences des données

- Données éCO2mix : RTE, via Open Data Réseaux Énergies, Licence Ouverte 2.0.
- Données météo : [Open-Meteo.com](https://open-meteo.com/), CC BY 4.0.

## Auteur

Youan Cedric Koffi Kadja, élève ingénieur à IMT Atlantique · [LinkedIn](https://www.linkedin.com/in/youan-cedric-koffi-kadja-b9720b329/)
