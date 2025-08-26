import os
import sys
from dotenv import load_dotenv

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.database import init_firestore, get_firestore_client


def test_firebase_connection():
    print("Testing Firebase connection...")

    # Load environment variables
    load_dotenv()

    try:
        # Initialize Firebase
        init_firestore()

        # Get Firestore client
        db = get_firestore_client()

        # Test connection by trying to list collections
        collections = db.collections()
        print("✅ Firebase connection successful!")
        print(f"Found {len(list(collections))} collections")

        return True
    except Exception as e:
        print(f"❌ Firebase connection failed: {e}")
        return False


if __name__ == "__main__":
    test_firebase_connection()