from pymongo import MongoClient, ASCENDING

def create_indexes(mongo_uri, db_name, collection_name):
    # Connexion MongoDB
    client = MongoClient(mongo_uri)
    db = client[db_name]
    collection = db[collection_name]

    print(f"Création des index pour {db_name}.{collection_name}...")

    # Définition des index : liste de listes de tuples
    indexes = [
        [("Date of Admission", ASCENDING)],
        [("Discharge Date", ASCENDING)],
        [("Medical Condition", ASCENDING)],
        [("Hospital", ASCENDING), ("Doctor", ASCENDING)]
    ]

    for idx in indexes:
        collection.create_index(idx)
        print(f"Index créé sur : {[field for field, _ in idx]}")

    print("Tous les index ont été créés avec succès.")

if __name__ == "__main__":
    # Paramètres
    MONGO_URI = "mongodb://localhost:27017"
    DB_NAME = "medical"
    COLLECTION_NAME = "patients"

    create_indexes(MONGO_URI, DB_NAME, COLLECTION_NAME)