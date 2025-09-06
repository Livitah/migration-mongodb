import pandas as pd
from pymongo import MongoClient
from datetime import datetime

# Schéma attendu pour les types
EXPECTED_TYPES = {
    "Name": str,
    "Age": int,
    "Gender": str,
    "Blood Type": str,
    "Medical Condition": str,
    "Date of Admission": datetime,
    "Doctor": str,
    "Hospital": str,
    "Insurance Provider": str,
    "Billing Amount": float,
    "Room Number": int,
    "Admission Type": str,
    "Discharge Date": datetime,
    "Medication": str,
    "Test Results": str
}

def check_csv_integrity(csv_file: str):
    """Vérifie l'intégrité des données dans le CSV avant migration"""
    df = pd.read_csv(csv_file)

    print("\n=== Vérification du CSV ===")
    print(f"Nombre de lignes : {len(df)}")
    print(f"Nombre de colonnes : {len(df.columns)}")

    # Valeurs manquantes
    missing = df.isna().sum()
    print("\nValeurs manquantes par colonne :")
    print(missing[missing > 0])

    # Doublons
    duplicates = df.duplicated().sum()
    print(f"\nNombre de lignes dupliquées : {duplicates}")

def check_mongo_integrity(mongo_uri: str, db_name: str, collection_name: str):
    """Vérifie l'intégrité des données dans MongoDB après migration"""
    client = MongoClient(mongo_uri)
    collection = client[db_name][collection_name]

    print("\n=== Vérification MongoDB ===")
    count = collection.count_documents({})
    print(f"Nombre de documents : {count}")

    # Vérification des doublons via _id (il ne devrait pas y en avoir)
    unique_ids = collection.distinct("_id")
    if len(unique_ids) < count:
        print(f"⚠️ Doublons détectés : {count - len(unique_ids)} documents dupliqués.")
    else:
        print("Aucun doublon détecté.")

    # Vérification des types incohérents
    print("\nVérification des types de champs (échantillon de 1000 documents)...")
    sample_docs = collection.find().limit(1000)
    type_issues = {}

    for doc in sample_docs:
        for field, expected_type in EXPECTED_TYPES.items():
            if field in doc and doc[field] is not None:
                if not isinstance(doc[field], expected_type):
                    type_issues.setdefault(field, 0)
                    type_issues[field] += 1

    if type_issues:
        print("Champs avec types incohérents :")
        for field, count in type_issues.items():
            print(f"- {field}: {count} incohérences")
    else:
        print("Aucune incohérence de type détectée.")

if __name__ == "__main__":
    CSV_FILE = "data/healthcare_dataset.csv"  # <-- Chemin corrigé
    MONGO_URI = "mongodb://localhost:27017"
    DB_NAME = "medical"
    COLLECTION_NAME = "patients"

    check_csv_integrity(CSV_FILE)
    check_mongo_integrity(MONGO_URI, DB_NAME, COLLECTION_NAME)