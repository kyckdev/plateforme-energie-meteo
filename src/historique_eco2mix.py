"""Charge l'historique éCO2mix d'une année entière pour les 12 régions dans PostgreSQL."""

from collecte_eco2mix import lister_regions
from commun import appeler_api, connexion, sauvegarder_brut

# Le guichet « exports » du dataset consolidé : tout le résultat en une seule demande
URL_EXPORT = (
    "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/"
    "eco2mix-regional-cons-def/exports/json"
)

COLONNES = ["consommation", "eolien", "solaire", "hydraulique", "thermique", "bioenergies"]
# Les façons dont RTE écrit « pas de valeur »
VALEURS_ABSENTES = {None, "", "-"}


def en_entier(valeur) -> int | None:
    """Convertit une valeur en nombre entier, ou renvoie None si elle signale une absence de mesure."""
    if valeur in VALEURS_ABSENTES:
        return None
    return int(float(valeur))


def recuperer_annee(region: str, annee: int) -> list[dict]:
    """Renvoie toutes les mesures d'une région pour une année, avec des nombres bien typés."""
    params = {
        "select": "date_heure," + ",".join(COLONNES),
        "where": (
            f'libelle_region="{region}" '
            f"and date_heure >= date'{annee}-01-01' and date_heure < date'{annee + 1}-01-01'"
        ),
    }
    lignes = appeler_api(URL_EXPORT, params)
    sauvegarder_brut("eco2mix_historique", str(annee), region, lignes)

    return [
        {
            "region": region,
            "date_heure": ligne["date_heure"],
            **{colonne: en_entier(ligne[colonne]) for colonne in COLONNES},
        }
        for ligne in lignes
    ]


def enregistrer(lignes: list[dict]) -> int:
    """Insère ou met à jour les mesures dans historique_eco2mix."""
    requete = """
        INSERT INTO historique_eco2mix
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
    with connexion() as conn:
        with conn.cursor() as cur:
            cur.executemany(requete, lignes)
    return len(lignes)


if __name__ == "__main__":
    annee = 2025
    total = 0
    for region in lister_regions():
        lignes = recuperer_annee(region, annee)
        nombre = enregistrer(lignes)
        print(f"{region} : {nombre} lignes")
        total += nombre

    print(f"Total enregistré pour {annee} : {total}")