"""S4 – Profils de baignade publiés sur baignades.sante.gouv.fr.

Périmètre volontairement réduit (voir action A2 dans la note de cadrage) :
- on ne parcourt pas le site ; on suit seulement les liens « profil de baignade »
  fournis par le fichier S1 « caractéristiques » (données ouvertes) ;
- uniquement pour les sites des départements de démonstration ;
- respect du robots.txt et pause entre deux requêtes ;
- usage limité au projet d'étude (corpus du RAG), sans republication.

Une page de profil peut être un PDF (copié tel quel) ou une page HTML ; dans ce cas
on garde le HTML et les PDF qu'elle référence.
"""

from __future__ import annotations

import logging
import time
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx
import pandas as pd
from bs4 import BeautifulSoup

from pipelines.config import Config, normaliser_departement
from pipelines.ingestion.common import client, get
from pipelines.storage import ecrire_bronze

log = logging.getLogger(__name__)

SOURCE = "profils"
PAUSE_S = 2.0


class Robots:
    """Cache des robots.txt par domaine."""

    def __init__(self, cli: httpx.Client, user_agent: str):
        self.cli, self.ua, self._cache = cli, user_agent, {}

    def autorise(self, url: str) -> bool:
        domaine = "{0.scheme}://{0.netloc}".format(urlparse(url))
        if domaine not in self._cache:
            rp = RobotFileParser()
            try:
                rep = self.cli.get(f"{domaine}/robots.txt")
                rp.parse(rep.text.splitlines() if rep.status_code == 200 else [])
            except httpx.HTTPError:
                rp.parse([])
            self._cache[domaine] = rp
        return self._cache[domaine].can_fetch(self.ua, url)


def liens_pdf(html: str, base: str) -> list[str]:
    soupe = BeautifulSoup(html, "html.parser")
    liens = {urljoin(base, a["href"]) for a in soupe.find_all("a", href=True)}
    return sorted(lien for lien in liens if lien.lower().split("?")[0].endswith(".pdf"))


def ingerer(
    cfg: Config, sites: pd.DataFrame, transport: httpx.BaseTransport | None = None
) -> list[str]:
    """`sites` : table silver.site_baignade (colonnes site_id, departement, url_profil)."""
    cibles = sites.dropna(subset=["url_profil"])
    if cfg.departements:
        deps = set(cfg.departements)
        cibles = cibles[cibles["departement"].map(normaliser_departement).isin(deps)]
    ecrits: list[str] = []
    with client(cfg, transport=transport) as cli:
        robots = Robots(cli, cfg.user_agent)
        for site_id, url in cibles[["site_id", "url_profil"]].itertuples(index=False):
            url = url.replace("http://", "https://", 1)
            if not robots.autorise(url):
                log.warning("robots.txt interdit %s", url)
                continue
            try:
                rep = get(cli, url)
            except httpx.HTTPError as err:
                log.warning("Profil %s inaccessible : %s", site_id, err)
                continue
            type_contenu = rep.headers.get("content-type", "")
            if "pdf" in type_contenu:
                nom = f"{site_id}.pdf"
                ecrire_bronze(cfg, SOURCE, nom, rep.content, {"url": url, "site_id": site_id})
                ecrits.append(nom)
            else:
                nom = f"{site_id}.html"
                ecrire_bronze(cfg, SOURCE, nom, rep.content, {"url": url, "site_id": site_id})
                ecrits.append(nom)
                for i, lien in enumerate(liens_pdf(rep.text, url)):
                    if not robots.autorise(lien):
                        continue
                    time.sleep(PAUSE_S)
                    pdf = get(cli, lien).content
                    nom = f"{site_id}_{i}.pdf"
                    ecrire_bronze(cfg, SOURCE, nom, pdf, {"url": lien, "site_id": site_id})
                    ecrits.append(nom)
            time.sleep(PAUSE_S)
    return ecrits
