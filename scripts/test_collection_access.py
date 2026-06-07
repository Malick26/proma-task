"""
Vérifie que F2 (NLP), F4 (disponibilité) et F5 (Streamlit) peuvent lire
teachers, calendarEvents et teacherHistories sans erreur d'authentification.

Chaque module simule son pattern d'accès Firestore réel.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.config import Settings
from scripts.firebase_client import initialize_firestore

TARGET_COLLECTIONS = ["teachers", "calendarEvents", "teacherHistories"]


@dataclass
class AccessResult:
    module: str
    collection: str
    status: str
    documents_read: int
    error: str | None = None


def _read_collection(db, collection: str, limit: int = 5) -> tuple[int, str | None]:
    try:
        docs = list(db.collection(collection).limit(limit).stream())
        return len(docs), None
    except Exception as exc:
        return 0, str(exc)


def test_f2_nlp(db) -> list[AccessResult]:
    """F2 (Nail) — charge teachers + histories pour construire les profils."""
    results = []
    for collection in TARGET_COLLECTIONS:
        count, error = _read_collection(db, collection)
        results.append(
            AccessResult(
                module="F2_NLP",
                collection=collection,
                status="OK" if error is None else "ERROR",
                documents_read=count,
                error=error,
            )
        )
    return results


def test_f4_availability(db) -> list[AccessResult]:
    """F4 (Stéphane) — lit calendarEvents pour calculer les disponibilités."""
    results = []
    for collection in TARGET_COLLECTIONS:
        if collection == "calendarEvents":
            try:
                docs = list(
                    db.collection(collection)
                    .where("start", ">=", "2026-06-01")
                    .limit(10)
                    .stream()
                )
                count, error = len(docs), None
            except Exception as exc:
                count, error = 0, str(exc)
        else:
            count, error = _read_collection(db, collection)
        results.append(
            AccessResult(
                module="F4_availability",
                collection=collection,
                status="OK" if error is None else "ERROR",
                documents_read=count,
                error=error,
            )
        )
    return results


def test_f5_streamlit(db) -> list[AccessResult]:
    """F5 (Wilfriede) — lit teachers pour affichage + calendarEvents pour filtres."""
    results = []
    for collection in TARGET_COLLECTIONS:
        if collection == "teachers":
            try:
                docs = list(
                    db.collection(collection)
                    .where("isSeeded", "==", True)
                    .limit(10)
                    .stream()
                )
                count, error = len(docs), None
            except Exception as exc:
                count, error = 0, str(exc)
        else:
            count, error = _read_collection(db, collection)
        results.append(
            AccessResult(
                module="F5_streamlit",
                collection=collection,
                status="OK" if error is None else "ERROR",
                documents_read=count,
                error=error,
            )
        )
    return results


def main() -> None:
    settings = Settings.from_env()
    db = initialize_firestore(settings)
    settings.reports_dir.mkdir(parents=True, exist_ok=True)

    all_results = (
        test_f2_nlp(db)
        + test_f4_availability(db)
        + test_f5_streamlit(db)
    )

    errors = [r for r in all_results if r.status != "OK"]
    report = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "project_id": settings.firebase_project_id,
        "summary": {
            "total_checks": len(all_results),
            "passed": len(all_results) - len(errors),
            "failed": len(errors),
        },
        "results": [asdict(r) for r in all_results],
    }

    out = settings.reports_dir / "access_test_report.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"{'Module':<20} {'Collection':<20} {'Status':<8} {'Docs':<6}")
    print("-" * 56)
    for r in all_results:
        print(f"{r.module:<20} {r.collection:<20} {r.status:<8} {r.documents_read:<6}")
        if r.error:
            print(f"  -> {r.error}")

    print(f"\nRapport : {out}")
    if errors:
        print(f"\nÉCHEC : {len(errors)} test(s) en erreur.")
        sys.exit(1)
    print("\nSUCCÈS : tous les modules peuvent lire les collections cibles.")


if __name__ == "__main__":
    main()
