import gzip

import pytest

from pipelines.config import Config

# Extrait synthétique au format des fichiers S1 (en-têtes du fichier 2025, Latin-1, « ; »)
RESULTATS_2025 = (
    "Saison;Région;Département;Code unique d'identification du site de baignade;"
    'Date du prélèvement;Résultat "entérocoques intestinaux";Résultat "Escherichia coli";'
    "Statut du résultat EI;Statut du résultat EC;Statut du prélèvement;Remarques\n"
    "2025;BRETAGNE;29;FR029000001;11/07/2025;46;249;Valeur confirmée;Valeur confirmée;;\n"
    "2025;BRETAGNE;29;FR029000001;25/07/2025;<15;<15;Limite de détection;Limite de détection;;\n"
    "2025;BRETAGNE;29;FR029000001;08/08/2025;420;1 200;Valeur confirmée;Valeur confirmée;;\n"
    "2025;BRETAGNE;29;FR029000002;11/07/2025;10;2 000;Valeur confirmée;Valeur confirmée;;\n"
    "2025;BRETAGNE;29;FR029000002;12/07/2025;;;Valeur manquante;Valeur manquante;"
    "Prélèvement manquant;\n"
    "2025;BRETAGNE;29;fr029000002 ;01/06/2025;30;45;Valeur confirmée;Valeur confirmée;"
    "Prélèvement de pré-saison;\n"
)

SITES_2025 = (
    "Code unique d'identification du site de baignade;Nom du site de baignade;"
    "Code INSEE de la commune;Nom de la commune;Type d'eau;Longitude (ETRS 89);Latitude (ETRS 89)\n"
    "FR029000001;PLAGE DU TEST;29019;BREST;Eau côtière;-4,4861;48,3904\n"
    "FR029000002;RIVIÈRE TEST;29232;QUIMPER;Rivière;-4,1000;47,9960\n"
)

CARACT_2025 = (
    "Code unique d'identification du site de baignade;Classement;"
    "Lien URL vers le profil de baignade\n"
    "FR029000001;1;http://baignades.sante.gouv.fr/profil/1\n"
    "FR029000002;3;\n"
)

METEO = (
    "NUM_POSTE;NOM_USUEL;LAT;LON;ALTI;AAAAMMJJ;RR;QRR;TN;QTN;TX;QTX\n"
    + "".join(
        f"29019001;BREST;48.40;-4.48;94;202507{j:02d};{rr};1;12.0;1;20.0;1\n"
        for j, rr in zip(range(1, 12), [0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 0], strict=True)
    )
    + "29232001;QUIMPER;47.99;-4.10;80;20250710;5.0;1;12;1;22;1\n"
)


@pytest.fixture
def cfg(tmp_path):
    return Config(data_dir=tmp_path / "data", postgres_url="", departements=["29"], saisons=[2025])


@pytest.fixture
def fichiers_s1(tmp_path):
    d = tmp_path / "bronze"
    d.mkdir()
    chemins = {}
    for nom, contenu in (
        ("resultats_2025.csv", RESULTATS_2025),
        ("sites_2025.csv", SITES_2025),
        ("caracteristiques_2025.csv", CARACT_2025),
    ):
        (d / nom).write_bytes(contenu.encode("latin-1"))
        chemins[nom.split("_")[0]] = d / nom
    return chemins


@pytest.fixture
def fichier_meteo(tmp_path):
    chemin = tmp_path / "Q_29.csv.gz"
    with gzip.open(chemin, "wt", encoding="utf-8") as f:
        f.write(METEO)
    return chemin
