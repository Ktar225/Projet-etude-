"""S2 – Données climatologiques de base quotidiennes (Météo-France, data.gouv.fr).

Un fichier CSV compressé (.csv.gz, séparateur « ; ») par département et par période,
par exemple « QUOT_departement_29_periode_1950-2024_RR-T-Vent ». Le lot « RR-T-Vent »
contient la pluie quotidienne (RR, mm) et les températures (TN, TX, °C) de toutes les
stations du département. Licence Ouverte 2.0, aucune clé nécessaire.
"""

from __future__ import annotations

import logging
import re

import httpx

from pipelines.config import Config
from pipelines.ingestion.common import client, get, ressources_datagouv
from pipelines.storage import ecrire_bronze

log = logging.getLogger(__name__)

SOURCE = "meteo"
DATASET = "6569b51ae64326786e4e8e1a"  # « Données climatologiques de base - quotidiennes »
PERIODE = re.compile(r"periode_(\d{4})-(\d{4})")


def periode_utile(titre: str, annee_min: int) -> bool:
    """Garde les fichiers dont la période recouvre les saisons étudiées."""
    m = PERIODE.search(titre)
    return bool(m) and int(m.group(2)) >= annee_min


def ingerer(cfg: Config, transport: httpx.BaseTransport | None = None) -> list[str]:
    if not cfg.departements:
        raise ValueError("DEPARTEMENTS est vide : choisir la région de démonstration (A4)")
    annee_min = min(cfg.saisons)
    ecrits: list[str] = []
    with client(cfg, timeout=300, transport=transport) as cli:
        for dep in cfg.departements:
            filtre = rf"QUOT_departement_{dep.zfill(2)}_periode_.*RR-T-Vent"
            ressources = [
                r
                for r in ressources_datagouv(cli, DATASET, filtre)
                if periode_utile(r.get("title") or "", annee_min)
            ]
            if not ressources:
                log.warning("Météo : aucun fichier pour le département %s", dep)
            for res in ressources:
                nom = f"{res['title']}.csv.gz"
                contenu = get(cli, res["url"]).content
                ecrire_bronze(cfg, SOURCE, nom, contenu, {"url": res["url"], "departement": dep})
                ecrits.append(nom)
    return ecrits
