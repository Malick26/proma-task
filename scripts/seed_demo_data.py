"""Insère les données de démo PROMA dans Firestore."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from google.cloud.firestore_v1 import SERVER_TIMESTAMP

from scripts.config import Settings
from scripts.firebase_client import initialize_firestore

DEMO_PREFIX = "proma_demo_"


def _now_fields() -> dict:
    return {"createdAt": SERVER_TIMESTAMP, "modifiedAt": SERVER_TIMESTAMP}


def _teacher_payload(raw: dict) -> dict:
    payload = {
        "firstname": raw["firstname"],
        "lastname": raw["lastname"],
        "email": raw["email"],
        "civility": raw["civility"],
        "studyLevel": raw["studyLevel"],
        "experienceLevel": raw["experienceLevel"],
        "cities": raw["cities"],
        "departements": raw.get("departements", []),
        "languages": raw["languages"],
        "specialties": raw["specialties"],
        "professionalDomains": raw["professionalDomains"],
        "professionalSpecialties": raw["professionalSpecialties"],
        "romeCompetenciesIds": raw["romeCompetenciesIds"],
        "prestationTypes": raw.get("prestationTypes", ["Présentiel"]),
        "prestationLevels": raw.get("prestationLevels", []),
        "nationality": raw.get("nationality", "France"),
        "isSeeded": True,
        "isPromaDemo": True,
        "birthCity": "",
        "birthCountry": "",
        "birthDate": "",
        "ssn": "",
        "address": "",
        "postalCode": "",
        "phoneNumber": "",
        "siret": "",
        "iban": "",
        "bic": "",
        "tva": "",
        **_now_fields(),
    }
    return payload


def _history_payload(raw: dict) -> dict:
    return {
        "teacherId": raw["teacherId"],
        "totalHours": raw["totalHours"],
        "prestationTypes": raw["prestationTypes"],
        "prestationLevels": raw["prestationLevels"],
        "professionalDomains": raw["professionalDomains"],
        "romeCompetencies": raw["romeCompetencies"],
        "schools": raw.get("schools", []),
        "activitySectors": raw.get("activitySectors", []),
        "professionalSpecialties": raw.get("professionalSpecialties", []),
        "professionalSubDomains": raw.get("professionalSubDomains", []),
        "diplomas": raw.get("diplomas", []),
        **_now_fields(),
    }


def _event_payload(raw: dict) -> dict:
    return {
        "teacherId": raw["teacherId"],
        "title": raw["title"],
        "school": raw["school"],
        "start": raw["start"],
        "end": raw["end"],
        "hours": raw["hours"],
        "prestationType": raw["prestationType"],
        "prestationLevel": raw["prestationLevel"],
        "professionalDomain": raw["professionalDomain"],
        "professionalDomainId": raw["professionalDomainId"],
        "professionalSubDomain": raw.get("professionalSubDomain", ""),
        "professionalSubDomainId": raw.get("professionalSubDomainId", ""),
        "romeCompetenciesIds": raw["romeCompetenciesIds"],
        "romeCompetenciesScores": raw["romeCompetenciesScores"],
        "activitySectors": raw.get("activitySectors", []),
        "activitySectorIds": raw.get("activitySectorIds", []),
        "isPromaDemo": True,
        **_now_fields(),
    }


def seed(dry_run: bool = False) -> dict:
    settings = Settings.from_env()
    seed_file = settings.seed_data_dir / "demo_data.json"
    data = json.loads(seed_file.read_text(encoding="utf-8"))

    db = initialize_firestore(settings)
    stats = {"teachers": 0, "teacherHistories": 0, "calendarEvents": 0}

    for teacher in data["teachers"]:
        doc_id = teacher["id"]
        payload = _teacher_payload(teacher)
        if dry_run:
            print(f"[DRY-RUN] teachers/{doc_id}")
        else:
            db.collection("teachers").document(doc_id).set(payload, merge=True)
        stats["teachers"] += 1

    for history in data["teacherHistories"]:
        doc_id = history["teacherId"]
        payload = _history_payload(history)
        if dry_run:
            print(f"[DRY-RUN] teacherHistories/{doc_id}")
        else:
            db.collection("teacherHistories").document(doc_id).set(payload, merge=True)
        stats["teacherHistories"] += 1

    for event in data["calendarEvents"]:
        doc_id = event["id"]
        payload = _event_payload(event)
        if dry_run:
            print(f"[DRY-RUN] calendarEvents/{doc_id}")
        else:
            db.collection("calendarEvents").document(doc_id).set(payload, merge=True)
        stats["calendarEvents"] += 1

    return stats


def main() -> None:
    dry_run = "--dry-run" in sys.argv
    stats = seed(dry_run=dry_run)
    mode = "simulation" if dry_run else "insertion"
    print(f"\n{mode.capitalize()} terminée : {stats}")


if __name__ == "__main__":
    main()
