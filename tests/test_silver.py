import math

import pandas as pd
import pytest

from pipelines.transform import silver


@pytest.mark.parametrize(
    "brut,attendu",
    [
        ("249", (249.0, False)),
        ("1 200", (1200.0, False)),
        ("<15", (15.0, True)),
        ("5,8", (5.8, False)),
    ],
)
def test_en_nombre(brut, attendu):
    assert silver.en_nombre(brut) == attendu


def test_en_nombre_vide():
    valeur, sous_ld = silver.en_nombre("")
    assert math.isnan(valeur) and not sous_ld


def test_prelevements(fichiers_s1):
    df = silver.silver_prelevements([fichiers_s1["resultats"]])
    # 6 lignes - 1 prélèvement manquant
    assert len(df) == 5
    assert df["prelevement_id"].is_unique
    # T2 : identifiant normalisé (minuscules et espace finale corrigés)
    assert set(df["site_id"]) == {"FR029000001", "FR029000002"}
    # T1 : « <15 » → 7,5 et indicateur
    ld = df[df["date_prelevement"] == "2025-07-25"].iloc[0]
    assert ld["e_coli"] == 7.5 and ld["ec_sous_ld"]
    assert df.loc[df["date_prelevement"] == "2025-08-08", "e_coli"].iloc[0] == 1200
    assert df["est_pre_saison"].sum() == 1


def test_sites(fichiers_s1):
    sites = silver.silver_sites([fichiers_s1["sites"]], [fichiers_s1["caracteristiques"]])
    assert len(sites) == 2
    brest = sites.set_index("site_id").loc["FR029000001"]
    assert brest["type_eau"] == "Eau côtière"
    assert brest["latitude"] == pytest.approx(48.3904)
    assert brest["classement"] == 1
    assert brest["departement"] == "29"
    assert sites.set_index("site_id").loc["FR029000002", "type_eau"] == "Rivière"


def test_meteo(fichier_meteo):
    stations, mesures = silver.silver_meteo([fichier_meteo])
    assert set(stations["station_id"]) == {"29019001", "29232001"}
    assert mesures["pluie_mm"].sum() == pytest.approx(15.0)
    assert not mesures.duplicated(["station_id", "date"]).any()


def test_hydro(tmp_path):
    import json

    (tmp_path / "s.json").write_text(
        json.dumps(
            [
                {
                    "code_station": "J0000001",
                    "libelle_station": "X",
                    "latitude_station": 48.0,
                    "longitude_station": -4.1,
                }
            ]
        )
    )
    (tmp_path / "d.json").write_text(
        json.dumps(
            [{"code_station": "J0000001", "date_obs_elab": "2025-07-10", "resultat_obs_elab": 2500}]
        )
    )
    stations, debits = silver.silver_hydro([tmp_path / "s.json"], [tmp_path / "d.json"])
    assert stations.iloc[0]["station_hydro_id"] == "J0000001"
    assert debits.iloc[0]["debit_m3s"] == 2.5  # l/s → m³/s


def test_correspondance_codes(tmp_path):
    (tmp_path / "sites_2025.csv").write_bytes(
        (
            "Code unique d'identification du site de baignade;Précédent code;Nom du site\n"
            "FRNEW;FROLD;X\nFRAUTRE;;Y\n"
        ).encode("latin-1")
    )
    table = silver.correspondance_codes([tmp_path / "sites_2025.csv"])
    assert table == {"FROLD": "FRNEW"}
    prel = pd.DataFrame(
        {"site_id": ["FROLD", "FRNEW"], "date_prelevement": pd.to_datetime(["2020-07-01"] * 2)}
    )
    res = silver.appliquer_correspondance(prel, table)
    assert res["site_id"].tolist() == ["FRNEW"]


@pytest.mark.parametrize(
    "brut,attendu", [("029", "29"), ("29", "29"), ("29.0", "29"), ("02A", "2A"), ("971", "971")]
)
def test_normaliser_departement(brut, attendu):
    from pipelines.config import normaliser_departement

    assert normaliser_departement(brut) == attendu


def test_departement_sur_3_caracteres(tmp_path):
    (tmp_path / "sites_2025.csv").write_bytes(
        (
            "Département;Code unique d'identification du site de baignade;Nom du site de baignade;"
            "Code INSEE de la commune;Type d'eau\n"
            "029;FR1;A;29019;Lac\n"
            "02A;FR2;B;2A004;Lac\n"
            "029;FR3;C;;Lac\n"
        ).encode("latin-1")
    )
    sites = silver.silver_sites([tmp_path / "sites_2025.csv"], [])
    assert sites.set_index("site_id")["departement"].to_dict() == {
        "FR1": "29", "FR2": "2A", "FR3": "29"
    }  # fmt: skip
