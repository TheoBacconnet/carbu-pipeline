import os

import psycopg
import requests
from dotenv import load_dotenv
from psycopg.types.json import Jsonb
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

URL = (
    "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/"
    "prix-des-carburants-en-france-flux-instantane-v2/exports/json"
)


def extract():
    policy = Retry(
        total=3, backoff_factor=2, status_forcelist={429, 500, 502, 503, 504}
    )
    try:
        with requests.Session() as client:
            client.mount("https://", HTTPAdapter(max_retries=policy))
            response = client.get(URL, timeout=(2, 8))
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
    data = extract()
    load_dotenv()
    connection = connect()
    with connection:
        create_table(connection)
        load(connection, data)
