"""Explore Firestore collections and generate schema inventory."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.config import Settings
from scripts.firebase_client import initialize_firestore

COLLECTIONS = [
    "activitySectorCategories",
    "activitySectors",
    "calendarEvents",
    "diplomas",
    "prestationLevels",
    "prestationTypes",
    "professionalDomains",
    "professionalSpecialties",
    "professionalSubDomains",
    "romeCompetencies",
    "schools",
    "teacherHistories",
    "teachers",
]


def _serialize(value):
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: _serialize(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_serialize(v) for v in value]
    return value


def main() -> None:
    settings = Settings.from_env()
    db = initialize_firestore(settings)
    settings.reports_dir.mkdir(parents=True, exist_ok=True)

    inventory: dict = {}
    schema: dict = {}
    samples: dict = {}

    for name in COLLECTIONS:
        print(f"Exploration : {name}")
        ref = db.collection(name)
        try:
            count = ref.count().get()[0][0].value
        except Exception:
            count = len(list(ref.limit(10000).stream()))

        inventory[name] = {"document_count": count}

        fields: dict[str, set[str]] = defaultdict(set)
        sample_docs = []
        for doc in ref.limit(20).stream():
            data = doc.to_dict() or {}
            for key, value in data.items():
                fields[key].add(type(value).__name__)
            if len(sample_docs) < 1:
                sample_docs.append({"id": doc.id, "data": _serialize(data)})

        schema[name] = {field: sorted(types) for field, types in fields.items()}
        samples[name] = sample_docs

    report = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "project_id": settings.firebase_project_id,
        "inventory": inventory,
        "schema": schema,
        "samples": samples,
    }

    out = settings.reports_dir / "firestore_exploration.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nRapport écrit : {out}")


if __name__ == "__main__":
    main()
