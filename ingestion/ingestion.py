import os

import psycopg
import requests

URL = (
    "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/"
    "prix-des-carburants-en-france-flux-instantane-v2/exports/json"
)


def extract():
    try:
        response = requests.get(URL, timeout=180)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Erreur de lors de l'appel à l'API : {e}")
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


if __name__ == "__main__":
    print(len(extract()))
