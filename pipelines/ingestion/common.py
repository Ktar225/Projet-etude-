"""Outils HTTP partagés : client avec nouvelles tentatives et accès à l'API data.gouv.fr."""

from __future__ import annotations

import logging
import re
import time

import httpx

from pipelines.config import Config

log = logging.getLogger(__name__)

DATAGOUV_API = "https://www.data.gouv.fr/api"


def client(cfg: Config, timeout: float = 60.0, transport: httpx.BaseTransport | None = None):
    return httpx.Client(
        headers={"User-Agent": cfg.user_agent},
        timeout=timeout,
        follow_redirects=True,
        transport=transport,
    )


def get(cli: httpx.Client, url: str, essais: int = 4, **kwargs) -> httpx.Response:
    """GET avec nouvelles tentatives (attente exponentielle) sur erreurs réseau, 429 et 5xx."""
    for essai in range(1, essais + 1):
        try:
            rep = cli.get(url, **kwargs)
            if rep.status_code == 429 or rep.status_code >= 500:
                raise httpx.HTTPStatusError(str(rep.status_code), request=rep.request, response=rep)
            rep.raise_for_status()
            return rep
        except (httpx.TransportError, httpx.HTTPStatusError) as err:
            statut = getattr(getattr(err, "response", None), "status_code", None)
            if statut is not None and statut < 500 and statut != 429:
                raise
            if essai == essais:
                raise
            attente = 2**essai
            log.warning("Échec %s (%s), nouvel essai dans %ds", url, err, attente)
            time.sleep(attente)
    raise RuntimeError("inatteignable")


def ressources_datagouv(cli: httpx.Client, dataset: str, filtre: str | None = None) -> list[dict]:
    """Liste les ressources (fichiers) d'un jeu de données data.gouv.fr.

    `dataset` est l'identifiant ou le slug du jeu ; `filtre` une expression régulière
    appliquée au titre ou à l'URL de la ressource (insensible à la casse).
    """
    url = f"{DATAGOUV_API}/2/datasets/{dataset}/resources/"
    params: dict = {"page_size": 100, "page": 1}
    ressources: list[dict] = []
    while True:
        donnees = get(cli, url, params=params).json()
        ressources.extend(donnees.get("data", []))
        if not donnees.get("next_page"):
            break
        params["page"] += 1
    if filtre:
        motif = re.compile(filtre, re.IGNORECASE)
        ressources = [
            r
            for r in ressources
            if motif.search(r.get("title") or "") or motif.search(r.get("url") or "")
        ]
    return ressources


def chercher_dataset(cli: httpx.Client, requete: str) -> list[dict]:
    """Recherche plein texte de jeux de données (identifiant, slug, titre)."""
    rep = get(cli, f"{DATAGOUV_API}/1/datasets/", params={"q": requete, "page_size": 10})
    return [
        {"id": d["id"], "slug": d["slug"], "titre": d["title"]} for d in rep.json().get("data", [])
    ]
