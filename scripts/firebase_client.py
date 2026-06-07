from __future__ import annotations

import firebase_admin
from firebase_admin import credentials, firestore

from scripts.config import Settings


def initialize_firestore(settings: Settings | None = None) -> firestore.Client:
    settings = settings or Settings.from_env()

    if not firebase_admin._apps:
        cred = credentials.Certificate(str(settings.firebase_credentials))
        firebase_admin.initialize_app(
            cred,
            {"projectId": settings.firebase_project_id},
        )

    return firestore.client()
