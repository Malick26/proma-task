# PROMA — F1 Firebase (Data Engineering)

Tâche F1 : documentation du schéma Firebase, vérification des accès inter-modules, données de démo.

## Setup rapide

```bash
pip install -r requirements.txt
cp .env.example .env
```

## Commandes

```bash
python scripts/explore_schema.py

python scripts/test_collection_access.py


python scripts/seed_demo_data.py
python scripts/seed_demo_data.py --dry-run  
```

## Livrables F1

| Fichier | Description |
|---------|-------------|
| `docs/firebase_schema.md` | Schéma complet pour Wilfriede (F5) et Stéphane (F4) |
| `.env.example` | Variables d'environnement partagées |
| `data/seed/demo_data.json` | 8 formateurs de démo (Paris/Lyon, niveaux 6/7, Présentiel) |
| `scripts/test_collection_access.py` | Tests d'accès authentifiés |
| `reports/access_test_report.json` | Résultat des tests |

## Formateurs de démo

Filtrer dans Firestore : `teachers` où `isPromaDemo == true`.
