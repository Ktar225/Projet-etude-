import json
from datetime import date

import httpx

from pipelines.ingestion import hubeau, meteo, sante
from pipelines.ingestion.common import client


def test_pagination_hubeau(cfg):
    def repondre(requete: httpx.Request):
        if "page=2" in str(requete.url):
            return httpx.Response(200, json={"data": [{"n": 3}], "next": None})
        return httpx.Response(
            200, json={"data": [{"n": 1}, {"n": 2}], "next": "https://exemple.test/obs?page=2"}
        )

    with client(cfg, transport=httpx.MockTransport(repondre)) as cli:
        lignes = hubeau.pages(cli, "https://exemple.test/obs", {})
    assert [x["n"] for x in lignes] == [1, 2, 3]


def test_ingestion_hubeau_ecrit_bronze(cfg):
    def repondre(requete: httpx.Request):
        if "referentiel/stations" in requete.url.path:
            return httpx.Response(200, json={"data": [{"code_station": "J1"}], "next": None})
        assert requete.url.params["grandeur_hydro_elab"] == "QmnJ"
        return httpx.Response(
            200,
            json={
                "data": [
                    {"code_station": "J1", "date_obs_elab": "2025-07-01", "resultat_obs_elab": 1000}
                ],
                "next": None,
            },
        )

    noms = hubeau.ingerer(
        cfg, date(2025, 7, 1), date(2025, 7, 2), transport=httpx.MockTransport(repondre)
    )
    assert noms == ["stations_29.json", "debits_29_20250701_20250702.json"]
    dossier = next((cfg.data_dir / "bronze" / "hydro").iterdir())
    assert json.loads((dossier / noms[1]).read_text())[0]["resultat_obs_elab"] == 1000
    assert (dossier / (noms[1] + ".meta.json")).exists()


def test_selection_fichiers_s1(cfg, monkeypatch):
    monkeypatch.setenv("S1_DATASET", "jeu-test")
    ressources = [
        {
            "title": "saison-balneaire-2025-resultats-danalyses.csv",
            "format": "csv",
            "url": "https://f.test/r2025.csv",
        },
        {
            "title": "Saison balnéaire 2025 - liste des sites",
            "format": "csv",
            "url": "https://f.test/s2025.csv",
        },
        {
            "title": "saison-balneaire-2025-caracteristiques-des-sites",
            "format": "csv",
            "url": "https://f.test/c2025.csv",
        },
        {
            "title": "saison-balneaire-2024-resultats-danalyses.csv",
            "format": "csv",
            "url": "https://f.test/r2024.csv",
        },
    ]

    def repondre(requete: httpx.Request):
        if "/datasets/jeu-test/resources" in requete.url.path:
            return httpx.Response(200, json={"data": ressources, "next_page": None})
        return httpx.Response(200, content=requete.url.path.encode())

    noms = sante.ingerer(cfg, transport=httpx.MockTransport(repondre))
    assert noms == ["resultats_2025.csv", "sites_2025.csv", "caracteristiques_2025.csv"]
    dossier = next((cfg.data_dir / "bronze" / "sante").iterdir())
    assert (dossier / "resultats_2025.csv").read_bytes() == b"/r2025.csv"


def test_periode_meteo():
    assert meteo.periode_utile("QUOT_departement_29_periode_1950-2024_RR-T-Vent", 2020)
    assert meteo.periode_utile("QUOT_departement_29_periode_2025-2026_RR-T-Vent", 2020)
    assert not meteo.periode_utile("QUOT_departement_29_periode_1852-1949_RR-T-Vent", 2020)
