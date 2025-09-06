# DataSoluTech – Migration Healthcare Dataset vers MongoDB

[![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker)](https://www.docker.com/)

## Table des matières

1. [Prérequis](#1-prérequis)  
2. [Installation](#2-installation)  
3. [Contexte de la mission](#3-contexte-de-la-mission)  
4. [Objectifs techniques](#4-objectifs-techniques)  
5. [Arborescence du projet](#5-arborescence-du-projet)  
6. [Conteneurs et volumes Docker](#6-conteneurs-et-volumes-docker)  
7. [Authentification et rôles MongoDB](#7-authentification-et-rôles-mongodb)  
8. [Migration CSV → MongoDB](#8-migration-csv--mongodb)  
9. [Indexation](#9-indexation)  
10. [Vérification de l’intégrité des données](#10-vérification-de-lintégrité-des-données)  
11. [Docker Compose](#11-docker-compose)  
12. [Schéma JSON de la collection `patients`](#12-schéma-json-de-la-collection-patients)  
13. [Notes importantes](#13-notes-importantes)  

---

## 1. Prérequis

- **Python ≥ 3.13**  
- **MongoDB ≥ 6.0** (en local ou via Docker)  
- Outils recommandés :  
  - `pip` à jour :  
    ```bash
    python -m pip install --upgrade pip setuptools wheel
    ```  
  - Un environnement virtuel :  
    ```bash
    python -m venv venv
    .\venv\Scripts\activate   # Windows
    ```

---

## 2. Installation

1. Cloner ce dépôt :  
    ```bash
    git clone https://github.com/ton-organisation/migration-mongodb.git
    cd migration-mongodb
    ```

2. Installer les dépendances :  
    ```bash
    pip install -r requirements.txt
    ```

3. Vérifier que MongoDB fonctionne :  
    ```bash
    mongod --version
    ```

---

## 3. Contexte de la mission

Vous êtes stagiaire Data Engineer chez **DataSoluTech**. L’objectif est de migrer un dataset médical (`healthcare_dataset.csv`) vers une base **MongoDB scalable**, conteneurisée via Docker, et prête pour un futur déploiement cloud.

Le dataset contient **555 000 patients** avec des informations telles que nom, âge, sexe, date d’admission, médecin, etc.

---

## 4. Objectifs techniques

1. Migrer le dataset CSV vers MongoDB.
2. Conteneuriser MongoDB et le script de migration avec Docker Compose.
3. Créer les index pertinents pour les requêtes les plus fréquentes.
4. Mettre en place un système d’**authentification MongoDB** avec rôles.
5. Vérifier l’intégrité des données (doublons, valeurs manquantes, typage).
6. Préparer l’environnement pour un futur déploiement cloud (AWS).

---

## 5. Arborescence du projet

.
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── README.md
├── data/
│   └── healthcare_dataset.csv
└── scripts/
    ├── migrate_csv_to_mongo.py
    ├── create_indexes.py
    └── check_data_integrity.py
	
---

## 6. Conteneurs et volumes Docker

- **mongodb** : base de données MongoDB avec persistance (`mongodb_data`).  
- **mongo-express** : interface web pour visualiser la base (port 8081).  
- **python_migration** : exécute la migration et la création des index.

### Volumes

- `mongodb_data` → persiste les données MongoDB.  
- `./data` → contient le CSV.

---

## 7. Authentification et rôles MongoDB

MongoDB est configuré avec **authentification** :

- **Utilisateur admin** :  
  - `username: admin`  
  - `password: adminpassword`  
  - Rôle : `root` (administration complète)
  
- La connexion au script Python se fait via URI avec **authSource=admin** :
mongodb://admin:adminpassword@mongodb:27017/medical?authSource=admin

> Les rôles supplémentaires peuvent être ajoutés selon les besoins :  
> - `read` : lecture seule  
> - `readWrite` : lecture/écriture  
> - `dbAdmin` : administration de la base

---

## 8. Migration CSV → MongoDB

1. Le script `migrate_csv_to_mongo.py` :  
   - Lit le CSV en chunks pour éviter les problèmes mémoire.  
   - Convertit les types :  
     - `Age`, `Room Number` → int  
     - `Billing Amount` → float  
     - `Date of Admission`, `Discharge Date` → ISODate  
   - Attends MongoDB avant d’insérer (`wait_for_mongo`).  
   - Insère les documents dans la collection `patients`.

2. Exemple de commande d’exécution manuelle :
```bash
python scripts/migrate_csv_to_mongo.py \
  --csv data/healthcare_dataset.csv \
  --mongo-uri mongodb://admin:adminpassword@mongodb:27017/medical?authSource=admin \
  --db medical \
  --collection patients
  ```

---

## 9. Indexation

Script create_indexes.py : crée des index pour optimiser les requêtes fréquentes.
Index suggérés (exemple) :
	- Date of Admission
	- Discharge Date
	- Doctor et Hospital
	- Medical Condition

Les index améliorent la performance des recherches mais peuvent ralentir les insertions massives.

---

## 10. Vérification de l’intégrité des données
Script check_data_integrity.py :
	- Vérifie les doublons.
	- Vérifie les valeurs manquantes.
	- Vérifie le typage des champs.

---

## 11. Docker Compose
Commande pour lancer l’environnement complet :
```bash
docker compose up --build
```

- MongoDB : port 27017
- Mongo Express : port 8081
- Python migration s’exécute automatiquement et crée les index après la migration.

Vérification post-migration :
```bash
docker exec -it mongodb mongosh -u admin -p adminpassword --authenticationDatabase admin
```
```javascript
use medical
show collections
db.patients.countDocuments()
db.patients.findOne()
```

---

## 12. Schéma JSON de la collection patients
```json
{
  "Name": "Bobby JacksOn",
  "Age": 30,
  "Gender": "Male",
  "Blood Type": "B-",
  "Medical Condition": "Cancer",
  "Date of Admission": "2024-01-31T00:00:00.000Z",
  "Doctor": "Matthew Smith",
  "Hospital": "Sons and Miller",
  "Insurance Provider": "Blue Cross",
  "Billing Amount": 18856.28,
  "Room Number": 328,
  "Admission Type": "Urgent",
  "Discharge Date": "2024-02-02T00:00:00.000Z",
  "Medication": "Paracetamol",
  "Test Results": "Normal",
  "_ingested_at": "2025-09-05T19:13:31Z",
  "_source_file": "healthcare_dataset.csv"
}
```

---

## 13. Notes importantes
- Les logs ServerSelectionTimeoutError sont normaux lors du premier démarrage et n’affectent pas la migration, car le script attend que MongoDB soit prêt.
- Mongo Express est optionnel, utile uniquement pour visualiser les données rapidement.
- Le volume mongodb_data assure la persistance des données même après arrêt des conteneurs.