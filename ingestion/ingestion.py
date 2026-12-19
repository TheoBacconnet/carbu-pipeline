import os

import psycopg
import requests
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

URL = (
    "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/"
    "prix-des-carburants-en-france-flux-instantane-v2/exports/json"
)


def extract():
    try:
        response = requests.get(URL, timeout=180)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de l'appel à l'API : {e}")
        raise
    return response.json()


def connect():
    conn = psycopg.connect(
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.environ["POSTGRES_HOST"],
        port=os.environ["POSTGRES_PORT"],
    )
    return conn


def create_table(conn):
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE SCHEMA IF NOT EXISTS raw;
            CREATE TABLE IF NOT EXISTS raw.fuel_prices (
                id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                ingested_at timestamptz NOT NULL DEFAULT now(),
                payload JSONB NOT NULL
            )
            """
        )


def load(conn, data):
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO raw.fuel_prices (payload) VALUES (%s)",
            [(Jsonb(station),) for station in data],
        )


if __name__ == "__main__":
    load_dotenv()
    connection = connect()
    with connection:
        data = extract()
        create_table(connection)
        load(connection, data)
