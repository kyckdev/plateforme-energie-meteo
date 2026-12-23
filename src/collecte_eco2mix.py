"""Collecte une journée de données éCO2mix pour une région et l'enregistre dans PostgreSQL."""

import os

import psycopg
import requests
from dotenv import load_dotenv

# Lit le fichier .env et place ses réglages dans les variables d'environnement
load_dotenv()

# Adresse de l'API : le dataset éCO2mix régional en temps réel
URL = "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/eco2mix-regional-tr/records"


def recuperer_journee(region: str, jour: str, lendemain: str) -> list[dict]:
    """Renvoie les mesures d'une région entre minuit du jour et minuit du lendemain (UTC)."""
    params = {
        "select": "date_heure,consommation,eolien,solaire,hydraulique,thermique,bioenergies",
        "where": (
            f'libelle_region="{region}" '
            f"and date_heure >= date'{jour}' and date_heure < date'{lendemain}' "
            "and consommation is not null"
        ),
        "order_by": "date_heure",
        "limit": 100,
    }
    reponse = requests.get(URL, params=params, timeout=30)
    reponse.raise_for_status()
    return reponse.json()["results"]


def connexion() -> psycopg.Connection:
    """Ouvre une connexion à la base PostgreSQL du projet."""
    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


def enregistrer(region: str, lignes: list[dict]) -> int:
    """Insère les mesures dans la table mesures_eco2mix et renvoie le nombre de lignes envoyées."""
    requete = """
        INSERT INTO mesures_eco2mix
            (region, date_heure, consommation, eolien, solaire, hydraulique, thermique, bioenergies)
        VALUES
            (%(region)s, %(date_heure)s, %(consommation)s, %(eolien)s,
             %(solaire)s, %(hydraulique)s, %(thermique)s, %(bioenergies)s)
        ON CONFLICT (region, date_heure) DO UPDATE SET
            consommation = EXCLUDED.consommation,
            eolien       = EXCLUDED.eolien,
            solaire      = EXCLUDED.solaire,
            hydraulique  = EXCLUDED.hydraulique,
            thermique    = EXCLUDED.thermique,
            bioenergies  = EXCLUDED.bioenergies,
            collecte_le  = now()
    """
    donnees = [{**ligne, "region": region} for ligne in lignes]
    with connexion() as conn:
        with conn.cursor() as cur:
            cur.executemany(requete, donnees)
    return len(donnees)


if __name__ == "__main__":
    lignes = recuperer_journee("Bretagne", "2026-12-22", "2026-12-23")
    print(f"Nombre de lignes reçues : {len(lignes)}")
    nombre = enregistrer("Bretagne", lignes)
    print(f"Nombre de lignes enregistrées : {nombre}")