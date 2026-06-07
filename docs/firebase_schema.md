# Schéma Firebase — PROMA

> Projet : `bahy-efrei`  
> Dernière exploration : 2026-06-07  
> Source : Firestore live + `DATABASE/database.efrei.ts`

Ce document sert de référence pour **F2** (matching NLP), **F4** (disponibilité) et **F5** (interface Streamlit).

---

## Configuration


| Variable               | Description                                             |
| ---------------------- | ------------------------------------------------------- |
| `FIREBASE_PROJECT_ID`  | `bahy-efrei`                                            |
| `FIREBASE_CREDENTIALS` | Chemin vers `serviceAccountKey.json` (compte Admin SDK) |


Copier `.env.example` vers `.env` et placer la clé de service à la racine du projet.

```bash
pip install -r requirements.txt
cp .env.example .env
python scripts/test_collection_access.py   
python scripts/seed_demo_data.py           
```

---

## Inventaire des collections


| Collection                 | Documents | Usage PROMA                                   |
| -------------------------- | --------- | --------------------------------------------- |
| `teachers`                 | ~155      | Profils formateurs (F2, F5)                   |
| `teacherHistories`         | ~199      | Historique agrégé par formateur (F2)          |
| `calendarEvents`           | ~1015     | Interventions planifiées → disponibilité (F4) |
| `schools`                  | 54        | Référentiel écoles                            |
| `professionalDomains`      | 15        | Domaines métiers                              |
| `professionalSubDomains`   | 153       | Sous-domaines                                 |
| `professionalSpecialties`  | 914       | Spécialités                                   |
| `romeCompetencies`         | 2122      | Compétences ROME                              |
| `prestationTypes`          | 7         | Types de prestation (Module de cours, Jury…)  |
| `prestationLevels`         | 8         | Niveaux (B1…MBA) avec `level` numérique 0–7   |
| `diplomas`                 | 381       | Diplômes                                      |
| `activitySectors`          | 26        | Secteurs d'activité                           |
| `activitySectorCategories` | 9         | Catégories de secteurs                        |


---

## Relations entre collections

```mermaid
erDiagram
    teachers ||--o| teacherHistories : "id = teacherId"
    teachers ||--o{ calendarEvents : teacherId
    calendarEvents }o--|| schools : school (nom)
    calendarEvents }o--o{ romeCompetencies : romeCompetenciesIds
    teachers }o--o{ romeCompetencies : romeCompetenciesIds
    teacherHistories }o--o{ prestationTypes : prestationTypes[].id
    teacherHistories }o--o{ prestationLevels : prestationLevels[].id
```



---

## Collections opérationnelles (F2 / F4 / F5)

### `teachers`

Profil d'un formateur. Document ID = identifiant unique (souvent = `authUserId` ou ID custom).


| Champ                     | Type      | Obligatoire | Description                                       |
| ------------------------- | --------- | ----------- | ------------------------------------------------- |
| `firstname`               | string    | oui         | Prénom                                            |
| `lastname`                | string    | oui         | Nom                                               |
| `email`                   | string    | oui         | Email                                             |
| `civility`                | string    | non         | `Monsieur` / `Madame`                             |
| `studyLevel`              | string    | oui         | Niveau d'études (`Bac +5`, `Bac > +5`…)           |
| `experienceLevel`         | string    | oui         | `3-7 ans`, `8-15 ans`, `> 15 ans`                 |
| `cities`                  | string[]  | oui         | Villes d'intervention (`Paris`, `Lyon`…)          |
| `departements`            | string[]  | non         | Codes départements (`75`, `69`…)                  |
| `languages`               | string[]  | oui         | Langues parlées                                   |
| `specialties`             | string[]  | non         | Spécialités métier (libellés)                     |
| `professionalDomains`     | string[]  | non         | Domaines professionnels                           |
| `professionalSpecialties` | string[]  | non         | Spécialités professionnelles                      |
| `romeCompetenciesIds`     | string[]  | non         | IDs des compétences ROME                          |
| `prestationTypes`         | string[]  | non         | Modalités : `Présentiel`, `Distanciel`, `Hybride` |
| `prestationLevels`        | string[]  | non         | IDs Firestore des niveaux (`prestationLevels`)    |
| `activitySectors`         | string[]  | non         | Secteurs d'activité                               |
| `nationality`             | string    | non         | Nationalité                                       |
| `isSeeded`                | boolean   | non         | `true` pour données de test                       |
| `isPromaDemo`             | boolean   | non         | `true` pour les formateurs de démo PROMA          |
| `createdAt`               | timestamp | oui         | Date de création                                  |
| `modifiedAt`              | timestamp | oui         | Dernière modification                             |


**Correspondance niveau RNCP ↔ préfiltre F2/F5**


| Niveau numérique (F2/F5) | `prestationLevels.name` | `prestationLevels.level` | `studyLevel` typique |
| ------------------------ | ----------------------- | ------------------------ | -------------------- |
| 6                        | M2                      | 6                        | Bac +5               |
| 7                        | MBA                     | 7                        | Bac > +5             |


**Exemple de document (formateur démo PROMA)**

```json
{
  "id": "proma_demo_martin_dupont",
  "firstname": "Martin",
  "lastname": "DUPONT",
  "email": "proma_demo_martin_dupont@dev.local",
  "civility": "Monsieur",
  "studyLevel": "Bac +5",
  "experienceLevel": "8-15 ans",
  "cities": ["Paris"],
  "departements": ["75", "92", "93"],
  "languages": ["français", "anglais"],
  "specialties": ["Management & Pilotage de projet"],
  "professionalDomains": ["Entrepreneuriat & Innovation"],
  "professionalSpecialties": ["Pilotage de projet", "Gestion de projet agile"],
  "romeCompetenciesIds": ["404364", "120246", "491422"],
  "prestationTypes": ["Présentiel"],
  "prestationLevels": ["AZQVf30Or12HPtFulAbK"],
  "nationality": "France",
  "isSeeded": true,
  "isPromaDemo": true
}
```

---

### `teacherHistories`

Historique agrégé des interventions d'un formateur. **Document ID = `teacherId`**.


| Champ                     | Type      | Description                                        |
| ------------------------- | --------- | -------------------------------------------------- |
| `teacherId`               | string    | Référence vers `teachers`                          |
| `totalHours`              | int       | Heures totales enseignées                          |
| `prestationTypes`         | object[]  | `{ id, label, hours, occurences }`                 |
| `prestationLevels`        | object[]  | `{ id, label, hours, occurences }`                 |
| `professionalDomains`     | object[]  | `{ id, label, hours, occurences }`                 |
| `professionalSubDomains`  | object[]  | idem                                               |
| `professionalSpecialties` | object[]  | idem                                               |
| `romeCompetencies`        | object[]  | `{ id, label, hours, occurences, averageWeight? }` |
| `schools`                 | object[]  | `{ id, label, hours, occurences }`                 |
| `activitySectors`         | object[]  | idem                                               |
| `diplomas`                | object[]  | idem                                               |
| `createdAt`               | timestamp |                                                    |
| `modifiedAt`              | timestamp |                                                    |


**Exemple**

```json
{
  "id": "proma_demo_martin_dupont",
  "teacherId": "proma_demo_martin_dupont",
  "totalHours": 120,
  "prestationTypes": [
    { "id": "xenTyq7aeLiJWioI40Bm", "label": "Module de cours", "hours": 80, "occurences": 10 }
  ],
  "prestationLevels": [
    { "id": "AZQVf30Or12HPtFulAbK", "label": "M2", "hours": 60, "occurences": 6 }
  ],
  "romeCompetencies": [
    { "id": "404364", "label": "Piloter un projet (phases et équipe)", "hours": 60, "occurences": 6, "averageWeight": 0.85 },
    { "id": "120246", "label": "Gestion de projet", "hours": 60, "occurences": 6, "averageWeight": 0.82 }
  ],
  "professionalDomains": [
    { "id": "WARXaVNw24zeR5P87tnT", "label": "Entrepreneuriat & Innovation", "hours": 120, "occurences": 12 }
  ],
  "schools": [],
  "activitySectors": [],
  "professionalSpecialties": [],
  "professionalSubDomains": [],
  "diplomas": []
}
```

---

### `calendarEvents`

Intervention planifiée (cours, jury, formation…). Utilisée par **F4** pour calculer les disponibilités.


| Champ                     | Type         | Description                                   |
| ------------------------- | ------------ | --------------------------------------------- |
| `teacherId`               | string       | Formateur assigné                             |
| `title`                   | string       | Intitulé du cours                             |
| `school`                  | string       | Nom de l'école                                |
| `start`                   | string (ISO) | Début (`2026-06-15T09:00:00`)                 |
| `end`                     | string (ISO) | Fin                                           |
| `hours`                   | float/int    | Durée en heures                               |
| `prestationType`          | string       | Libellé (`Module de cours`, `Jury`…)          |
| `prestationLevel`         | string       | Libellé (`M1`, `M2`, `MBA`…)                  |
| `professionalDomain`      | string       | Domaine (libellé)                             |
| `professionalDomainId`    | string       | ID Firestore                                  |
| `professionalSubDomain`   | string       | Sous-domaine (libellé)                        |
| `professionalSubDomainId` | string       | ID Firestore                                  |
| `professionalSpecialty`   | string       | Spécialité (libellé)                          |
| `professionalSpecialtyId` | string       | ID Firestore                                  |
| `romeCompetenciesIds`     | string[]     | Compétences associées                         |
| `romeCompetenciesScores`  | float[]      | Scores sémantiques (0–1), alignés sur les IDs |
| `activitySectors`         | string[]     | Secteurs (libellés)                           |
| `activitySectorIds`       | string[]     | IDs secteurs                                  |
| `diploma`                 | string       | Diplôme concerné                              |
| `diplomaId`               | string       | ID diplôme                                    |
| `hourlyRate`              | float        | Tarif horaire école                           |
| `hourlyRateTeacher`       | int          | Tarif formateur                               |
| `isProcessed`             | boolean      | Traitement batch effectué                     |
| `recategorizedAt`         | timestamp    | Dernière recatégorisation IA                  |
| `createdAt`               | timestamp    |                                               |
| `modifiedAt`              | timestamp    |                                               |


**Exemple**

```json
{
  "id": "06mL7fDv9kKl55gcuMR2",
  "teacherId": "geaeURW380XmDA01EjFY",
  "title": "CP7 Assurer le suivi de ses ventes",
  "school": "ATH FORMATIONS",
  "start": "2026-06-26T09:00:00",
  "end": "2026-06-26T18:00:00",
  "hours": 8,
  "prestationType": "Formation professionnelle",
  "prestationLevel": "NC",
  "professionalDomain": "Commerce, Vente & Développement commerciale",
  "professionalDomainId": "MyWvJO8YU6qQMKqLkM51",
  "romeCompetenciesIds": ["508871", "121747", "495938"],
  "romeCompetenciesScores": [0.771, 0.77, 0.77],
  "activitySectors": ["Commerce & Distribution"]
}
```

---

## Collections référentielles

### `prestationLevels`


| Champ   | Type   | Description                                           |
| ------- | ------ | ----------------------------------------------------- |
| `name`  | string | B1, B2, B3, BTS, M1, M2, MBA, NC                      |
| `level` | int    | Niveau numérique 0–7 (utilisé par le préfiltre F2/F5) |



| name | level |
| ---- | ----- |
| NC   | 0     |
| BTS  | 1     |
| B1   | 2     |
| B2   | 3     |
| B3   | 4     |
| M1   | 5     |
| M2   | 6     |
| MBA  | 7     |


### `prestationTypes`


| Champ  | Type   | Description                                                 |
| ------ | ------ | ----------------------------------------------------------- |
| `name` | string | Module de cours, Jury, Coaching, Formation professionnelle… |


> **Note** : le filtre F2/F5 « Présentiel / Distanciel / Hybride » correspond au champ `teachers.prestationTypes[]`, distinct de la collection référentielle `prestationTypes`.

### `romeCompetencies`


| Champ               | Type   | Description                                                |
| ------------------- | ------ | ---------------------------------------------------------- |
| `codeCompetence`    | string | Code ROME                                                  |
| `libelleCompetence` | string | Libellé (ex. « Gestion de projet », « Piloter un projet ») |
| `typeCompetence`    | string | SAVOIR, COMPETENCE-DETAILLEE…                              |


Compétences clés pour les démos RNCP11543 / RNCP11652 :


| ID       | Libellé                              |
| -------- | ------------------------------------ |
| `404364` | Piloter un projet (phases et équipe) |
| `120246` | Gestion de projet                    |


---

## Accès par module


| Module               | Responsable | Collections lues                                 | Pattern d'accès                                 |
| -------------------- | ----------- | ------------------------------------------------ | ----------------------------------------------- |
| **F2** NLP matching  | Nail        | `teachers`, `teacherHistories`, `calendarEvents` | Lecture bulk pour construire les profils texte  |
| **F4** Disponibilité | Stéphane    | `calendarEvents`, `teachers`, `teacherHistories` | Requête par plage de dates sur `start`          |
| **F5** Streamlit     | Wilfriede   | `teachers`, `calendarEvents`, `teacherHistories` | Filtre `isSeeded == true` + affichage scores F2 |


**Test d'accès** (exécuté le 2026-06-07) :

```
Module               Collection           Status   Docs
F2_NLP               teachers             OK       5
F2_NLP               calendarEvents       OK       5
F2_NLP               teacherHistories     OK       5
F4_availability      calendarEvents       OK       10
F5_streamlit         teachers             OK       10
```

Rapport complet : `reports/access_test_report.json`

---

## Données de démo PROMA

8 formateurs insérés avec le préfixe `proma_demo_` :


| ID                           | Nom             | Ville        | Niveau RNCP | Domaine                      |
| ---------------------------- | --------------- | ------------ | ----------- | ---------------------------- |
| `proma_demo_martin_dupont`   | Martin DUPONT   | Paris        | 6 (M2)      | Entrepreneuriat & Innovation |
| `proma_demo_sophie_leroy`    | Sophie LEROY    | Paris        | 7 (MBA)     | Data & IA                    |
| `proma_demo_karim_benali`    | Karim BENALI    | Lyon         | 6 (M2)      | Marketing                    |
| `proma_demo_claire_moreau`   | Claire MOREAU   | Lyon         | 7 (MBA)     | Finance                      |
| `proma_demo_thomas_bernard`  | Thomas BERNARD  | Paris        | 6 (M2)      | Droit                        |
| `proma_demo_amelie_petit`    | Amélie PETIT    | Lyon         | 7 (MBA)     | RH                           |
| `proma_demo_julien_roux`     | Julien ROUX     | Paris + Lyon | 6/7         | Commerce                     |
| `proma_demo_nadia_el_amrani` | Nadia EL AMRANI | Paris        | 7 (MBA)     | Supply chain                 |


Tous ont `prestationTypes: ["Présentiel"]`, des `romeCompetenciesIds` réels et un historique + événements calendrier associés.

Source : `data/seed/demo_data.json`  
Commande : `python scripts/seed_demo_data.py`

---

## Scripts disponibles


| Script                              | Rôle                                                                  |
| ----------------------------------- | --------------------------------------------------------------------- |
| `scripts/explore_schema.py`         | Inventaire live + échantillons → `reports/firestore_exploration.json` |
| `scripts/test_collection_access.py` | Vérifie les accès F2/F4/F5                                            |
| `scripts/seed_demo_data.py`         | Insère les données de démo (`--dry-run` pour simuler)                 |


---

## Bonnes pratiques

1. **Ne jamais committer** `serviceAccountKey.json` (déjà dans `.gitignore`).
2. Utiliser `isPromaDemo: true` pour identifier et supprimer facilement les données de test.
3. Les IDs `romeCompetenciesIds` doivent exister dans `romeCompetencies` pour un scoring cohérent.
4. `teacherHistories` doit avoir le même ID que le `teacherId` correspondant.
5. Les dates `start`/`end` de `calendarEvents` sont en ISO 8601 (souvent sans fuseau explicite).

