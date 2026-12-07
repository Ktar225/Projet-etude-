"""S1 – Données de rapportage de la saison balnéaire (ministère de la Santé, data.gouv.fr).

Trois fichiers CSV par saison (Latin-1, séparateur « ; », décimales « , ») :
- résultats d'analyses : un prélèvement par ligne (variable cible) ;
- liste des sites : nom, commune, type d'eau, coordonnées ;
- caractéristiques : classement, lien vers le profil de baignade.

Le téléchargement passe par l'API data.gouv.fr. Le jeu est désigné par S1_DATASET
(slug ou identifiant) ; s'il est vide, il est retrouvé par recherche plein texte.
Pour travailler sans réseau, déposer les CSV à la main dans data/bronze/sante/<AAAA-MM-JJ>/.
"""

from __future__ import annotations

import logging
import os
import re

import httpx

from pipelines.config import Config
from pipelines.ingestion.common import chercher_dataset, client, get, ressources_datagouv
from pipelines.storage import ecrire_bronze

log = logging.getLogger(__name__)

SOURCE = "sante"
REQUETE = "données de rapportage saison balnéaire"
# Motifs appliqués au titre ou à l'URL des ressources ({s} = saison, dans n'importe quel ordre)
MOTIFS = {
    "resultats": r"(?=.*{s})(?=.*r[ée]sultats)",
    "sites": r"(?=.*{s})(?=.*liste)",
    "caracteristiques": r"(?=.*{s})(?=.*caract[ée]ristiques)",
}


def trouver_dataset(cli: httpx.Client) -> str:
    dataset = os.getenv("S1_DATASET", "").strip()
    if dataset:
        return dataset
    candidats = [d for d in chercher_dataset(cli, REQUETE) if "balnéaire" in d["titre"].lower()]
    if not candidats:
        raise RuntimeError("Jeu S1 introuvable : renseigner S1_DATASET dans .env")
    log.info("Jeu S1 retenu : %s (%s)", candidats[0]["titre"], candidats[0]["slug"])
    return candidats[0]["id"]


def ingerer(cfg: Config, transport: httpx.BaseTransport | None = None) -> list[str]:
    """Télécharge en Bronze les fichiers S1 des saisons configurées. Renvoie les noms écrits."""
    ecrits: list[str] = []
    with client(cfg, transport=transport) as cli:
        dataset = trouver_dataset(cli)
        ressources = ressources_datagouv(cli, dataset)
        for saison in cfg.saisons:
            for type_fichier, motif in MOTIFS.items():
                regex = re.compile(motif.format(s=saison), re.IGNORECASE)
                trouves = [
                    r
                    for r in ressources
                    if (regex.search(r.get("title") or "") or regex.search(r.get("url") or ""))
                    and (r.get("format") or "").lower() in {"csv", "xlsx", "xls"}
                ]
                if not trouves:
                    log.warning("S1 %s : fichier « %s » absent", saison, type_fichier)
                    continue
                res = trouves[0]
                extension = (res.get("format") or "csv").lower()
                nom = f"{type_fichier}_{saison}.{extension}"
                contenu = get(cli, res["url"]).content
                ecrire_bronze(
                    cfg,
                    SOURCE,
                    nom,
                    contenu,
                    {"url": res["url"], "titre": res.get("title"), "dataset": dataset},
                )
                ecrits.append(nom)
    return ecrits
