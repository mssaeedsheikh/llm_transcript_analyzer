import firebase_admin
from firebase_admin import credentials, firestore
import os

from app.core import settings


def init_firestore():
    try:
        cred = credentials.Certificate(settings.GOOGLE_APPLICATION_CREDENTIALS)
        firebase_admin.initialize_app(cred)
    except Exception as e:
        print(f"Error initializing Firestore: {e}")

def get_firestore_client():
    return firestore.client()

# Firestore collection names
TRANSCRIPTS_COLLECTION = "transcripts"
QUERIES_COLLECTION = "queries"