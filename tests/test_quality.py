import pandas as pd
import pytest

from pipelines.quality import checks


def test_doublons_bloquants(tmp_path):
    df = pd.DataFrame({"prelevement_id": ["a", "a"]})
    res = [checks.doublons(df, "prelevement", ["prelevement_id"])]
    with pytest.raises(checks.QualiteBloquante):
        checks.rapport(res, tmp_path)


def test_hors_plage_non_bloquant(tmp_path):
    df = pd.DataFrame({"pluie_mm": [0, 5, -1]})
    r = checks.hors_plage(df, "meteo_jour", "pluie_mm", mini=0)
    assert r.valeur == 1 and not r.ok
    assert checks.rapport([r], tmp_path).exists()


def test_gold_vide_bloquant(tmp_path):
    res = checks.controler_gold(pd.DataFrame(columns=["site_id", "station_id"]), pd.DataFrame())
    with pytest.raises(checks.QualiteBloquante):
        checks.rapport(res, tmp_path)
