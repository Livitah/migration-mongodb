import pandas as pd
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
import time
from datetime import datetime
import argparse

def wait_for_mongo(uri, timeout=60):
    """Attend que MongoDB soit disponible avant de continuer."""
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    start_time = time.time()
    while True:
        try:
            client.admin.command('ping')
            print("✅ MongoDB est prêt !")
            return
        except ServerSelectionTimeoutError:
            if time.time() - start_time > timeout:
                raise TimeoutError(f"MongoDB n'est pas disponible après {timeout}s")
            print("⏳ En attente de MongoDB...")
            time.sleep(5)

def convert_types(row):
    """Convertit les champs en leurs bons types pour MongoDB."""
    try:
        row["Age"] = int(row["Age"])
    except (ValueError, TypeError):
        row["Age"] = None
    try:
        row["Room Number"] = int(row["Room Number"])
    except (ValueError, TypeError):
        row["Room Number"] = None
    try:
        row["Billing Amount"] = float(row["Billing Amount"])
    except (ValueError, TypeError):
        row["Billing Amount"] = None
    for date_field in ["Date of Admission", "Discharge Date"]:
        try:
            row[date_field] = datetime.fromisoformat(row[date_field])
        except (ValueError, TypeError):
            row[date_field] = None
    return row

def migrate(csv_path, mongo_uri, db_name, collection_name, chunk_size=10000):
    wait_for_mongo(mongo_uri)  # Attendre MongoDB avant l'import

    client = MongoClient(mongo_uri)
    db = client[db_name]
    collection = db[collection_name]

    # Charger et insérer en chunks pour éviter la saturation mémoire
    for chunk in pd.read_csv(csv_path, chunksize=chunk_size):
        records = chunk.apply(convert_types, axis=1).to_dict(orient="records")
        collection.insert_many(records)
        print(f"Inserted {len(records)} documents...")

    print(f"Migration terminée : {collection.count_documents({})} documents importés.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Migration CSV vers MongoDB avec attente intégrée")
    parser.add_argument("--csv", required=True, help="Chemin du fichier CSV")
    parser.add_argument("--mongo-uri", required=True, help="URI MongoDB")
    parser.add_argument("--db", required=True, help="Nom de la base de données")
    parser.add_argument("--collection", required=True, help="Nom de la collection")
    args = parser.parse_args()

    migrate(args.csv, args.mongo_uri, args.db, args.collection)