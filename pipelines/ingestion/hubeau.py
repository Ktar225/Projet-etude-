"""S3 – Hub'Eau, API Hydrométrie (https://hubeau.eaufrance.fr/page/api-hydrometrie).

- référentiel des stations d'un département (code, libellé, coordonnées) ;
- observations élaborées : débit moyen journalier (grandeur QmnJ, en l/s).

L'API est paginée : chaque réponse JSON contient `data` et l'URL de la page suivante
dans `next`. Les réponses brutes sont conservées telles quelles en Bronze (JSON).
"""

from __future__ import annotations

import json
import logging
import os
from datetime import date

import httpx

from pipelines.config import Config
from pipelines.ingestion.common import client, get
from pipelines.storage import ecrire_bronze

log = logging.getLogger(__name__)

SOURCE = "hydro"
BASE = os.getenv("HUBEAU_HYDRO_URL", "https://hubeau.eaufrance.fr/api/v2/hydrometrie")
TAILLE_PAGE = 5000


def pages(cli: httpx.Client, url: str, params: dict) -> list[dict]:
    """Parcourt toutes les pages d'un endpoint Hub'Eau et renvoie les enregistrements."""
    lignes: list[dict] = []
    rep = get(cli, url, params=params).json()
    lignes.extend(rep.get("data", []))
    while rep.get("next"):
        rep = get(cli, rep["next"]).json()
        lignes.extend(rep.get("data", []))
    return lignes


def stations(cli: httpx.Client, departement: str) -> list[dict]:
    return pages(
        cli,
        f"{BASE}/referentiel/stations",
        {"code_departement": departement.zfill(2), "en_service": "true", "size": TAILLE_PAGE},
    )


def debits_journaliers(
    cli: httpx.Client, codes_stations: list[str], debut: date, fin: date
) -> list[dict]:
    lignes: list[dict] = []
    # L'API accepte une liste de codes séparés par des virgules ; on procède par lots.
    for i in range(0, len(codes_stations), 20):
        lot = codes_stations[i : i + 20]
        lignes += pages(
            cli,
            f"{BASE}/obs_elab",
            {
                "code_entite": ",".join(lot),
                "grandeur_hydro_elab": "QmnJ",
                "date_debut_obs_elab": debut.isoformat(),
                "date_fin_obs_elab": fin.isoformat(),
                "size": TAILLE_PAGE,
            },
        )
    return lignes


def ingerer(
    cfg: Config,
    debut: date | None = None,
    fin: date | None = None,
    transport: httpx.BaseTransport | None = None,
) -> list[str]:
    if not cfg.departements:
        raise ValueError("DEPARTEMENTS est vide : choisir la région de démonstration (A4)")
    debut = debut or date(min(cfg.saisons), 1, 1)
    fin = fin or date.today()
    ecrits: list[str] = []
    with client(cfg, transport=transport) as cli:
        for dep in cfg.departements:
            liste = stations(cli, dep)
            nom = f"stations_{dep}.json"
            ecrire_bronze(cfg, SOURCE, nom, json.dumps(liste).encode(), {"departement": dep})
            ecrits.append(nom)

            codes = [s["code_station"] for s in liste if s.get("code_station")]
            obs = debits_journaliers(cli, codes, debut, fin)
            nom = f"debits_{dep}_{debut:%Y%m%d}_{fin:%Y%m%d}.json"
            meta = {"departement": dep, "debut": debut.isoformat(), "fin": fin.isoformat()}
            ecrire_bronze(cfg, SOURCE, nom, json.dumps(obs).encode(), meta)
            ecrits.append(nom)
            log.info("Hub'Eau %s : %d stations, %d débits", dep, len(liste), len(obs))
    return ecrits
