#!/bin/bash
# Exécuté une seule fois par Postgres, à la création du volume de données.
set -e

psql -v ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v bi_pwd="$BI_READER_PASSWORD" <<'EOSQL'
CREATE EXTENSION IF NOT EXISTS vector;
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;
CREATE SCHEMA IF NOT EXISTS rag;

-- Utilisateur en lecture seule pour la BI : accès au schéma gold uniquement.
SELECT 'CREATE ROLE bi_reader LOGIN' WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'bi_reader')
\gexec
ALTER ROLE bi_reader PASSWORD :'bi_pwd';
GRANT USAGE ON SCHEMA gold TO bi_reader;
ALTER DEFAULT PRIVILEGES IN SCHEMA gold GRANT SELECT ON TABLES TO bi_reader;
EOSQL
