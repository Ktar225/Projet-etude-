import pandas as pd
import pytest

from pipelines.transform import gold, silver


def test_distance_brest_quimper():
    d = gold.distances_km([48.3904], [-4.4861], [47.9960], [-4.1000])
    assert d[0, 0] == pytest.approx(52, abs=2)


def test_rattachement(fichiers_s1, fichier_meteo):
    sites = silver.silver_sites([fichiers_s1["sites"]], [fichiers_s1["caracteristiques"]])
    st_meteo, _ = silver.silver_meteo([fichier_meteo])
    st_hydro = pd.DataFrame({"station_hydro_id": ["J1"], "latitude": [48.0], "longitude": [-4.11]})
    r = gold.rattacher_stations(sites, st_meteo, st_hydro).set_index("site_id")
    assert r.loc["FR029000001", "station_id"] == "29019001"
    assert r.loc["FR029000002", "station_id"] == "29232001"
    # Hydrométrie : eaux douces seulement
    assert pd.isna(r.loc["FR029000001", "station_hydro_id"])
    assert r.loc["FR029000002", "station_hydro_id"] == "J1"


def test_station_trop_loin():
    sites = pd.DataFrame({"site_id": ["A"], "latitude": [48.0], "longitude": [-4.0]})
    stations = pd.DataFrame({"station_id": ["S"], "latitude": [45.0], "longitude": [0.0]})
    r = gold.plus_proche(sites, stations, "station_id", 20)
    assert pd.isna(r.iloc[0]["station_id"])


def test_cumuls_pluie_sans_fuite(fichier_meteo):
    _, mesures = silver.silver_meteo([fichier_meteo])
    v = gold.variables_meteo(mesures).set_index(["station_id", "date"])
    j = v.loc[("29019001", pd.Timestamp("2025-07-11"))]
    # RR : 7→1, 8→2, 9→3, 10→4, 11→0 ; le matin du 11 on connaît jusqu'au 10
    assert j["pluie_24h"] == 4
    assert j["pluie_48h"] == 7
    assert j["pluie_72h"] == 9


def test_cible_rm1():
    prel = pd.DataFrame({"e_coli": [1200, 1200, 100], "enterocoques": [10, 10, 700]})
    types = pd.Series(["Eau côtière", "Rivière", "Lac"])
    # mer : 1200 > 1000 ; douce : 1200 < 1800 ; douce : 700 > 660
    assert gold.cible_non_conforme(prel, types).tolist() == [True, False, True]


def test_historique_sans_fuite():
    df = pd.DataFrame(
        {
            "site_id": ["A"] * 4,
            "saison": [2023, 2023, 2024, 2025],
            "non_conforme": [True, False, False, True],
        }
    )
    h = gold.historique_site(df)
    assert pd.isna(h.iloc[0]) and pd.isna(h.iloc[1])
    assert h.iloc[2] == 0.5
    assert h.iloc[3] == pytest.approx(1 / 3)


def test_table_ml(fichiers_s1, fichier_meteo):
    prel = silver.silver_prelevements([fichiers_s1["resultats"]])
    sites = silver.silver_sites([fichiers_s1["sites"]], [fichiers_s1["caracteristiques"]])
    st_meteo, meteo_jour = silver.silver_meteo([fichier_meteo])
    vide_h = pd.DataFrame(columns=["station_hydro_id", "date", "debit_m3s"]).astype(
        {"date": "datetime64[ns]", "debit_m3s": float}
    )
    st_hydro = pd.DataFrame(columns=["station_hydro_id", "latitude", "longitude"])
    r = gold.rattacher_stations(sites, st_meteo, st_hydro)
    ml = gold.features_prelevement(
        prel, sites, r, gold.variables_meteo(meteo_jour), gold.variables_hydro(vide_h)
    )
    assert len(ml) == len(prel)
    ligne = ml.set_index("prelevement_id").loc["FR029000001_2025-07-11"]
    assert ligne["pluie_72h"] == 9
    # 08/08 : E. coli 1200 en eau côtière ; 11/07 : E. coli 2000 en rivière
    assert ml["non_conforme"].sum() == 2


def test_features_site_jour():
    sites = pd.DataFrame(
        {"site_id": ["A"], "type_eau": ["Lac"], "departement": ["29"],
         "latitude": [48.0], "longitude": [-4.0]}
    )  # fmt: skip
    rattachement = pd.DataFrame(
        {"site_id": ["A"], "station_id": ["S"], "station_hydro_id": [pd.NA]}
    )
    meteo = pd.DataFrame(
        {"station_id": "S", "date": pd.date_range("2025-06-01", "2025-06-05"),
         "pluie_mm": [1.0, 2, 3, 4, 5], "temp_max": 20.0}
    )  # fmt: skip
    hydro = pd.DataFrame(columns=["station_hydro_id", "date", "debit_m3s"]).astype(
        {"date": "datetime64[ns]", "debit_m3s": float}
    )
    hist = pd.DataFrame(
        {"site_id": ["A", "A"], "saison": [2024, 2024], "non_conforme": [True, False]}
    )
    df = gold.features_site_jour(
        sites, rattachement, gold.variables_meteo(meteo), gold.variables_hydro(hydro),
        hist, "2025-05-30", "2025-06-05",
    )  # fmt: skip
    # Mai exclu (hors saison) : 5 jours de juin
    assert len(df) == 5
    j5 = df.set_index("date").loc["2025-06-05"]
    assert j5["pluie_72h"] == 9  # 4 + 3 + 2
    assert (df["taux_nc_saisons_prec"] == 0.5).all()


def test_stations_avec_pluie():
    stations = pd.DataFrame({"station_id": ["A", "B"]})
    meteo = pd.DataFrame(
        {"station_id": ["A"] * 5 + ["B"] * 5, "pluie_mm": [1, 0, 2, 0, 1] + [None] * 4 + [3]}
    )
    assert gold.stations_avec_pluie(stations, meteo)["station_id"].tolist() == ["A"]
